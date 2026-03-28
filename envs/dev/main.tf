# Terraform HCL
# envs/dev/main.tf
provider "aws" {
  region = "eu-central-1"
}

locals {
  prefix = "surzhykyvych-vitalii-18"
}

variable "news_api_key" {
  description = "Ключ для NewsAPI"
  type        = string
  sensitive   = true
}

# Виклик модуля SNS
module "sns_topic" {
  source     = "../../modules/sns"
  topic_name = "${local.prefix}-news-topic"
}

# Виклик модуля обчислень з передачею ARN топіка
module "backend" {
  source        = "../../modules/lambda"
  function_name = "${local.prefix}-api-handler"
  source_file   = "${path.root}/../../src/app.py"

  sns_topic_arn = module.sns_topic.topic_arn
  
  news_api_key  = var.news_api_key 
}

# Виклик модуля шлюзу API (залишається без змін)
module "api" {
  source               = "../../modules/api_gateway"
  api_name             = "${local.prefix}-http-api"
  lambda_invoke_arn    = module.backend.invoke_arn
  lambda_function_name = module.backend.function_name
}

# Вивід URL розгорнутого API
output "api_url" {
  value = module.api.api_endpoint
}