# Terraform HCL
# modules/sns/main.tf

variable "topic_name" {
  description = "Унікальне ім'я для SNS топіка"
  type        = string
}

resource "aws_sns_topic" "main" {
  name = var.topic_name
}

output "topic_arn" {
  value = aws_sns_topic.main.arn
}

output "topic_name" {
  value = aws_sns_topic.main.name
}