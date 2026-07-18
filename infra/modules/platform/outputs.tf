output "resource_group_name" {
  value       = azurerm_resource_group.this.name
  description = "Name of the resource group all resources are deployed into."
}

output "resource_group_id" {
  value       = azurerm_resource_group.this.id
  description = "Resource ID of the resource group."
}

output "location" {
  value       = azurerm_resource_group.this.location
  description = "Azure region used for deployment."
}

output "random_suffix" {
  value       = random_string.suffix.result
  description = "Random suffix reused by other modules for consistent globally-unique naming."
}

output "container_registry_id" {
  value       = azurerm_container_registry.this.id
  description = "Resource ID of the Azure Container Registry."
}

output "container_registry_login_server" {
  value       = azurerm_container_registry.this.login_server
  description = "Login server hostname of the ACR, used as the image prefix for `az acr build`/deploy."
}

output "key_vault_id" {
  value       = azurerm_key_vault.this.id
  description = "Resource ID of the Key Vault."
}

output "key_vault_uri" {
  value       = azurerm_key_vault.this.vault_uri
  description = "URI of the Key Vault, used to build Key Vault secret references for Container Apps."
}

output "key_vault_name" {
  value       = azurerm_key_vault.this.name
  description = "Name of the Key Vault."
}

output "teams_webhook_url_secret_name" {
  value       = azurerm_key_vault_secret.teams_webhook_url.name
  description = "Name of the Teams webhook URL secret in Key Vault, used by the ticket-worker."
}

output "servicebus_namespace_id" {
  value       = azurerm_servicebus_namespace.this.id
  description = "Resource ID of the Service Bus namespace used as the Dapr pub/sub broker."
}

output "servicebus_namespace_name" {
  value       = azurerm_servicebus_namespace.this.name
  description = "Name of the Service Bus namespace."
}

output "servicebus_namespace_fqdn" {
  value       = "${azurerm_servicebus_namespace.this.name}.servicebus.windows.net"
  description = "Fully-qualified domain name of the Service Bus namespace, used by the Dapr pub/sub component metadata."
}

output "servicebus_topic_name" {
  value       = azurerm_servicebus_topic.ticket_events.name
  description = "Name of the ticket-events topic."
}

output "servicebus_subscription_name" {
  value       = azurerm_servicebus_subscription.ticket_worker.name
  description = "Name of the ticket-worker subscription on the ticket-events topic."
}

output "storage_account_id" {
  value       = azurerm_storage_account.this.id
  description = "Resource ID of the storage account."
}

output "storage_account_name" {
  value       = azurerm_storage_account.this.name
  description = "Name of the storage account backing the ticket table."
}

output "storage_table_name" {
  value       = azurerm_storage_table.tickets.name
  description = "Name of the tickets table."
}

output "uami_api" {
  description = "Identity details for the api service's user-assigned managed identity."
  value = {
    id           = azurerm_user_assigned_identity.api.id
    client_id    = azurerm_user_assigned_identity.api.client_id
    principal_id = azurerm_user_assigned_identity.api.principal_id
  }
}

output "uami_worker" {
  description = "Identity details for the ticket-worker service's user-assigned managed identity."
  value = {
    id           = azurerm_user_assigned_identity.worker.id
    client_id    = azurerm_user_assigned_identity.worker.client_id
    principal_id = azurerm_user_assigned_identity.worker.principal_id
  }
}

output "uami_frontend" {
  description = "Identity details for the frontend service's user-assigned managed identity."
  value = {
    id           = azurerm_user_assigned_identity.frontend.id
    client_id    = azurerm_user_assigned_identity.frontend.client_id
    principal_id = azurerm_user_assigned_identity.frontend.principal_id
  }
}
