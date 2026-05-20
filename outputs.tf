output "api_endpoint" {
  description = "Endpoint del API Gateway del Módulo 2 (redirección)"
  value       = aws_apigatewayv2_api.api.api_endpoint
}

output "redirect_url_example" {
  description = "Ejemplo de uso: GET /{shortCode}"
  value       = "${aws_apigatewayv2_api.api.api_endpoint}/{shortCode}"
}

output "lambda_function_name" {
  description = "Nombre de la Lambda de redirección"
  value       = aws_lambda_function.redireccion.function_name
}

output "lambda_function_arn" {
  description = "ARN de la Lambda de redirección"
  value       = aws_lambda_function.redireccion.arn
}

output "dynamodb_table_used" {
  description = "Tabla DynamoDB referenciada (no creada aquí)"
  value       = data.aws_dynamodb_table.urls_table.name
}
