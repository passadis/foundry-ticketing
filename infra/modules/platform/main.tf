data "azurerm_client_config" "current" {}

# Short, DNS-safe fragments used to keep generated names inside Azure's tight
# length limits for globally-unique resources (Key Vault: 24, Storage: 24).
locals {
  name_prefix = substr(var.prefix, 0, 6)
  name_env    = substr(var.environment, 0, 3)
}

resource "random_string" "suffix" {
  length  = 6
  lower   = true
  upper   = false
  numeric = true
  special = false
}

resource "azurerm_resource_group" "this" {
  name     = "${var.prefix}-${var.environment}-rg"
  location = var.location
  tags     = var.tags
}

# --- Container Registry ------------------------------------------------

resource "azurerm_container_registry" "this" {
  name                = "${local.name_prefix}${local.name_env}acr${random_string.suffix.result}"
  resource_group_name = azurerm_resource_group.this.name
  location            = azurerm_resource_group.this.location
  sku                 = "Basic"
  admin_enabled       = false # pulls are via managed identity + AcrPull only, no admin credentials
  tags                = var.tags
}

# --- Key Vault -----------------------------------------------------------

resource "azurerm_key_vault" "this" {
  name                       = "${local.name_prefix}-${local.name_env}-kv-${random_string.suffix.result}"
  location                   = azurerm_resource_group.this.location
  resource_group_name        = azurerm_resource_group.this.name
  tenant_id                  = data.azurerm_client_config.current.tenant_id
  sku_name                   = "standard"
  rbac_authorization_enabled = true
  soft_delete_retention_days = 7
  purge_protection_enabled   = false # keeps `terraform destroy` clean for a demo environment
  tags                       = var.tags
}

# The identity running Terraform needs write access to seed the one secret
# this stack keeps in Key Vault (the third-party webhook signing secret).
resource "azurerm_role_assignment" "kv_secrets_officer_runner" {
  scope                = azurerm_key_vault.this.id
  role_definition_name = "Key Vault Secrets Officer"
  principal_id         = data.azurerm_client_config.current.object_id
}

resource "azurerm_role_assignment" "kv_secrets_user_deployer" {
  count                = var.deployer_principal_id != null ? 1 : 0
  scope                = azurerm_key_vault.this.id
  role_definition_name = "Key Vault Secrets User"
  principal_id         = var.deployer_principal_id
}

# Dev-convenience grants: let the deployer run api/worker code locally
# (outside ACA, so the UAMIs aren't available) against the real Service Bus
# topic and ticket table while iterating before the ACA module exists.
# Scoped to "the same access the api+worker UAMIs get, combined" — not
# broader — so this doesn't need re-thinking once local dev moves to UAMIs.
resource "azurerm_role_assignment" "sbus_sender_deployer" {
  count                = var.deployer_principal_id != null ? 1 : 0
  scope                = azurerm_servicebus_namespace.this.id
  role_definition_name = "Azure Service Bus Data Sender"
  principal_id         = var.deployer_principal_id
}

resource "azurerm_role_assignment" "sbus_receiver_deployer" {
  count                = var.deployer_principal_id != null ? 1 : 0
  scope                = azurerm_servicebus_namespace.this.id
  role_definition_name = "Azure Service Bus Data Receiver"
  principal_id         = var.deployer_principal_id
}

resource "azurerm_role_assignment" "table_contributor_deployer" {
  count                = var.deployer_principal_id != null ? 1 : 0
  scope                = azurerm_storage_account.this.id
  role_definition_name = "Storage Table Data Contributor"
  principal_id         = var.deployer_principal_id
}

# The one unavoidable secret in this stack: the Teams Workflows webhook URL
# the ticket-worker posts Adaptive Card notifications to. There's no way to
# authenticate an outbound webhook POST with a managed identity — it's a
# bearer URL by design — so it lives in Key Vault rather than as a plain
# env var. Left as a placeholder until you set var.teams_webhook_url (see
# docs/architecture.md for how to create the Teams Workflow and get a URL);
# the worker logs a warning and skips notification when it sees the
# placeholder, so an unset webhook never crashes ticket creation.
resource "azurerm_key_vault_secret" "teams_webhook_url" {
  name         = "teams-webhook-url"
  value        = coalesce(var.teams_webhook_url, "UNSET")
  key_vault_id = azurerm_key_vault.this.id

  depends_on = [azurerm_role_assignment.kv_secrets_officer_runner]
}

# --- Service Bus (Dapr pub/sub broker for ticket-events) -----------------

resource "azurerm_servicebus_namespace" "this" {
  name                = "${var.prefix}-${var.environment}-sbus-${random_string.suffix.result}"
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  sku                 = "Standard" # topics require Standard or above
  tags                = var.tags
}

resource "azurerm_servicebus_topic" "ticket_events" {
  name         = "ticket-events"
  namespace_id = azurerm_servicebus_namespace.this.id
}

resource "azurerm_servicebus_subscription" "ticket_worker" {
  name                = "ticket-worker"
  topic_id            = azurerm_servicebus_topic.ticket_events.id
  max_delivery_count  = 10
  default_message_ttl = "P14D"
}

# --- Storage (ticket table) ----------------------------------------------

resource "azurerm_storage_account" "this" {
  name                     = "${local.name_prefix}${local.name_env}st${random_string.suffix.result}"
  resource_group_name      = azurerm_resource_group.this.name
  location                 = azurerm_resource_group.this.location
  account_tier             = "Standard"
  account_replication_type = "LRS"
  min_tls_version          = "TLS1_2"
  tags                     = var.tags
}

resource "azurerm_storage_table" "tickets" {
  name               = "tickets"
  storage_account_id = azurerm_storage_account.this.id
}

# --- User-assigned managed identities (one per ACA app) ------------------

resource "azurerm_user_assigned_identity" "api" {
  name                = "${var.prefix}-${var.environment}-uami-api"
  resource_group_name = azurerm_resource_group.this.name
  location            = azurerm_resource_group.this.location
  tags                = var.tags
}

resource "azurerm_user_assigned_identity" "worker" {
  name                = "${var.prefix}-${var.environment}-uami-worker"
  resource_group_name = azurerm_resource_group.this.name
  location            = azurerm_resource_group.this.location
  tags                = var.tags
}

resource "azurerm_user_assigned_identity" "frontend" {
  name                = "${var.prefix}-${var.environment}-uami-frontend"
  resource_group_name = azurerm_resource_group.this.name
  location            = azurerm_resource_group.this.location
  tags                = var.tags
}

# --- Role assignments: ACR pull for every service that runs a container --

resource "azurerm_role_assignment" "acr_pull_api" {
  scope                = azurerm_container_registry.this.id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_user_assigned_identity.api.principal_id
}

resource "azurerm_role_assignment" "acr_pull_worker" {
  scope                = azurerm_container_registry.this.id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_user_assigned_identity.worker.principal_id
}

resource "azurerm_role_assignment" "acr_pull_frontend" {
  scope                = azurerm_container_registry.this.id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_user_assigned_identity.frontend.principal_id
}

# --- Role assignments: Key Vault Secrets User for services that need it --

resource "azurerm_role_assignment" "kv_secrets_user_api" {
  scope                = azurerm_key_vault.this.id
  role_definition_name = "Key Vault Secrets User"
  principal_id         = azurerm_user_assigned_identity.api.principal_id
}

resource "azurerm_role_assignment" "kv_secrets_user_worker" {
  scope                = azurerm_key_vault.this.id
  role_definition_name = "Key Vault Secrets User"
  principal_id         = azurerm_user_assigned_identity.worker.principal_id
}

# --- Role assignments: Service Bus data-plane, split sender/receiver -----
# api publishes ticket-events via Dapr pub/sub; worker consumes them.

resource "azurerm_role_assignment" "sbus_sender_api" {
  scope                = azurerm_servicebus_namespace.this.id
  role_definition_name = "Azure Service Bus Data Sender"
  principal_id         = azurerm_user_assigned_identity.api.principal_id
}

resource "azurerm_role_assignment" "sbus_receiver_worker" {
  scope                = azurerm_servicebus_namespace.this.id
  role_definition_name = "Azure Service Bus Data Receiver"
  principal_id         = azurerm_user_assigned_identity.worker.principal_id
}

# --- Role assignments: Storage Table data-plane ---------------------------
# worker owns writes (consumes ticket-events, upserts rows, progresses status).
# api is read-only: GET /tickets, GET /tickets/{id}, and the agent's
# get_ticket_status function tool all query the table directly.

resource "azurerm_role_assignment" "table_contributor_worker" {
  scope                = azurerm_storage_account.this.id
  role_definition_name = "Storage Table Data Contributor"
  principal_id         = azurerm_user_assigned_identity.worker.principal_id
}

resource "azurerm_role_assignment" "table_reader_api" {
  scope                = azurerm_storage_account.this.id
  role_definition_name = "Storage Table Data Reader"
  principal_id         = azurerm_user_assigned_identity.api.principal_id
}
