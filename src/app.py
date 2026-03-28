import json
import boto3
import os
import urllib.request

SNS_TOPIC_ARN = os.environ.get("SNS_TOPIC_ARN")
NEWS_API_KEY = os.environ.get("NEWS_API_KEY") 

sns = boto3.client("sns")

def get_full_news(user_text):
    """Отримує повноцінну новину з NewsAPI та формує текст листа"""
    if not NEWS_API_KEY:
        return "Термінова новина: Оновлення", f"Новина недоступна (немає ключа).\n\nТвій текст: {user_text}"

    url = f"https://newsapi.org/v2/top-headlines?category=technology&apiKey={NEWS_API_KEY}"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as response:
            data = json.loads(response.read().decode())
            
            if data.get("status") == "ok" and data.get("articles"):
                article = data["articles"][0]
                
                # Витягуємо дані з API (з фоллбеками, якщо поля порожні)
                title = article.get("title", "Новина технологій")
                description = article.get("description", "Опис відсутній.")
                news_url = article.get("url", "Посилання відсутнє")
                
                body = (
                    f"Привіт!\n\n"
                    f"Свіжа новина зі світу технологій:\n"
                    f"{description}\n\n"
                    f"Читати повністю: {news_url}\n\n"
                    f"-----------------------------------\n"
                    f"Коментар відправника: {user_text}"
                )
                
                return title, body
    except Exception as e:
        print(f"Помилка NewsAPI: {e}")

    return "Нові сповіщення від системи", f"Не вдалося завантажити новину.\n\nТвій текст: {user_text}"


def handler(event, context):
    try:
        request_context = event.get("requestContext", {})
        http_context = request_context.get("http", {})
        http_method = http_context.get("method") or event.get("httpMethod")
        path = event.get("rawPath") or event.get("path")

        body = json.loads(event.get("body") or "{}")

        # Маршрут 1: Реєстрація email у SNS
        if http_method == "POST" and path == "/subscriptions":
            email = body.get("email")
            if not email:
                return {"statusCode": 400, "body": json.dumps({"message": "Email is required"})}

            sns.subscribe(
                TopicArn=SNS_TOPIC_ARN,
                Protocol='email',
                Endpoint=email
            )
            return {
                "statusCode": 201,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"message": f"Subscribed {email}. Check inbox to confirm."})
            }

        # Маршрут 2: Публікація новини
        elif http_method == "POST" and path == "/news":
            user_text = body.get("text", "Текст відсутній")
            
            # Отримуємо і заголовок, і сформований текст новини
            subject, message_body = get_full_news(user_text)

            sns.publish(
                TopicArn=SNS_TOPIC_ARN,
                Subject=subject[:100], # SNS лімітує тему до 100 символів
                Message=message_body
            )

            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"published": True, "headline": subject})
            }

        return {"statusCode": 404, "body": json.dumps({"message": "Not Found"})}

    except Exception as e:
        print(f"Error: {str(e)}")
        return {"statusCode": 500, "body": json.dumps({"message": "Internal Server Error"})}