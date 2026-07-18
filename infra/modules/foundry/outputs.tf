output "account_id" {
  value       = azurerm_cognitive_account.this.id
  description = "Resource ID of the Foundry account (Cognitive Services, kind AIServices)."
}

output "account_name" {
  value       = azurerm_cognitive_account.this.name
  description = "Name of the Foundry account."
}

output "account_endpoint" {
  value       = "https://${azurerm_cognitive_account.this.name}.services.ai.azure.com"
  description = "Account-level Foundry endpoint."
}

output "project_id" {
  value       = azurerm_cognitive_account_project.this.id
  description = "Resource ID of the Foundry project."
}

output "project_name" {
  value       = azurerm_cognitive_account_project.this.name
  description = "Name of the Foundry project."
}

output "project_endpoint" {
  value       = "https://${azurerm_cognitive_account.this.name}.services.ai.azure.com/api/projects/${azurerm_cognitive_account_project.this.name}"
  description = "Project endpoint used by the azure-ai-projects SDK (PROJECT_ENDPOINT env var for the api service)."
}

output "model_deployment_name" {
  value       = azurerm_cognitive_deployment.model.name
  description = "Name of the deployed model, used as the MODEL_DEPLOYMENT_NAME env var for the api service."
}
