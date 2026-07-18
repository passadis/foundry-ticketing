variable "prefix" {
  type        = string
  description = "Short name prefix (2-8 lowercase alphanumeric chars), validated by the caller."
}

variable "environment" {
  type        = string
  description = "Environment name (2-10 lowercase alphanumeric chars), validated by the caller."
}

variable "location" {
  type        = string
  description = "Azure region."
}

variable "resource_group_name" {
  type        = string
  description = "Resource group to deploy into."
}

variable "tags" {
  type        = map(string)
  default     = {}
  description = "Common tags applied to every resource."
}

variable "log_analytics_workspace_id" {
  type        = string
  description = "Log Analytics workspace ID (from the observability module), required by the ACA environment."
}

variable "application_insights_connection_string" {
  type        = string
  sensitive   = true
  description = "App Insights connection string, passed to the api service for OpenTelemetry export."
}

variable "image_tag" {
  type        = string
  default     = "latest"
  description = "Tag to deploy for all three service images. Set to a specific build (e.g. a git SHA) once CI/CD exists; `latest` is fine for manual az acr build iterations."
}

# --- Platform module outputs, threaded through ------------------------------

variable "container_registry_login_server" {
  type        = string
  description = "ACR login server, used to build each service's image reference."
}

variable "key_vault_uri" {
  type        = string
  description = "Key Vault URI, passed to the ticket-worker for the Teams webhook secret lookup."
}

variable "storage_account_name" {
  type        = string
  description = "Storage account backing the ticket table."
}

variable "servicebus_namespace_id" {
  type        = string
  description = "Resource ID of the Service Bus namespace, for the shared Dapr pub/sub identity's role assignment."
}

variable "servicebus_namespace_fqdn" {
  type        = string
  description = "Service Bus namespace FQDN, used by the Dapr pub/sub component metadata and the KEDA scale rule."
}

variable "servicebus_topic_name" {
  type        = string
  description = "ticket-events topic name."
}

variable "servicebus_subscription_name" {
  type        = string
  description = "ticket-worker's subscription name on the topic — must match the Dapr app_id used below."
}

variable "uami_api" {
  description = "api service's user-assigned managed identity (id, client_id, principal_id) from the platform module."
  type = object({
    id           = string
    client_id    = string
    principal_id = string
  })
}

variable "uami_worker" {
  description = "ticket-worker service's user-assigned managed identity (id, client_id, principal_id) from the platform module."
  type = object({
    id           = string
    client_id    = string
    principal_id = string
  })
}

variable "uami_frontend" {
  description = "frontend service's user-assigned managed identity (id, client_id, principal_id) from the platform module."
  type = object({
    id           = string
    client_id    = string
    principal_id = string
  })
}

# --- Foundry module outputs, threaded through -------------------------------

variable "foundry_project_endpoint" {
  type        = string
  description = "Foundry project endpoint, set as PROJECT_ENDPOINT for the api service."
}

variable "foundry_model_deployment_name" {
  type        = string
  description = "Deployed model name, set as MODEL_DEPLOYMENT_NAME for the api service."
}

variable "foundry_agent_name" {
  type        = string
  default     = "helpdesk-agent"
  description = "Name of the seeded Prompt Agent, set as AGENT_NAME for the api service."
}
