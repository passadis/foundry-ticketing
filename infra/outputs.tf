output "resource_group_name" {
  value       = module.platform.resource_group_name
  description = "Resource group containing every resource in this stack."
}

output "container_registry_login_server" {
  value       = module.platform.container_registry_login_server
  description = "ACR login server — used as the image prefix for `az acr build` / deploy commands."
}

output "key_vault_uri" {
  value       = module.platform.key_vault_uri
  description = "Key Vault URI, for building Key Vault secret references in the ACA module."
}

output "teams_webhook_url_secret_name" {
  value       = module.platform.teams_webhook_url_secret_name
  description = "Name of the Teams webhook URL secret in Key Vault, used by the ticket-worker."
}

output "servicebus_subscription_name" {
  value       = module.platform.servicebus_subscription_name
  description = "ticket-worker's subscription name on the ticket-events topic."
}

output "servicebus_namespace_fqdn" {
  value       = module.platform.servicebus_namespace_fqdn
  description = "Service Bus namespace FQDN, used by the Dapr pub/sub component metadata in the ACA module."
}

output "servicebus_topic_name" {
  value       = module.platform.servicebus_topic_name
  description = "ticket-events topic name."
}

output "storage_account_name" {
  value       = module.platform.storage_account_name
  description = "Storage account backing the ticket table."
}

output "foundry_project_endpoint" {
  value       = module.foundry.project_endpoint
  description = "Foundry project endpoint — set as PROJECT_ENDPOINT for the api service."
}

output "foundry_model_deployment_name" {
  value       = module.foundry.model_deployment_name
  description = "Deployed model name — set as MODEL_DEPLOYMENT_NAME for the api service."
}

output "uami_api_client_id" {
  value       = module.platform.uami_api.client_id
  description = "Client ID of the api service's user-assigned managed identity, for DefaultAzureCredential(managed_identity_client_id=...) and the ACA identity block."
}

output "uami_worker_client_id" {
  value       = module.platform.uami_worker.client_id
  description = "Client ID of the ticket-worker service's user-assigned managed identity."
}

output "uami_frontend_client_id" {
  value       = module.platform.uami_frontend.client_id
  description = "Client ID of the frontend service's user-assigned managed identity."
}

output "frontend_url" {
  value       = module.aca.frontend_url
  description = "Public URL of the deployed frontend — the demo entry point."
}

output "aca_environment_id" {
  value       = module.aca.environment_id
  description = "Resource ID of the Container Apps environment."
}
