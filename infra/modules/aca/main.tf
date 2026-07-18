locals {
  api_image      = "${var.container_registry_login_server}/api:${var.image_tag}"
  worker_image   = "${var.container_registry_login_server}/ticket-worker:${var.image_tag}"
  frontend_image = "${var.container_registry_login_server}/frontend:${var.image_tag}"
}

resource "azurerm_container_app_environment" "this" {
  name                       = "${var.prefix}-${var.environment}-cae"
  location                   = var.location
  resource_group_name        = var.resource_group_name
  log_analytics_workspace_id = var.log_analytics_workspace_id

  workload_profile {
    name                  = "Consumption"
    workload_profile_type = "Consumption"
  }

  tags = var.tags
}

resource "azurerm_monitor_diagnostic_setting" "aca_environment" {
  name                       = "${var.prefix}-${var.environment}-cae-diag"
  target_resource_id         = azurerm_container_app_environment.this.id
  log_analytics_workspace_id = var.log_analytics_workspace_id

  enabled_log {
    category_group = "allLogs"
  }

  enabled_metric {
    category = "AllMetrics"
  }
}

# --- Shared Dapr pub/sub identity -------------------------------------------
# api publishes and ticket-worker subscribes through the SAME named Dapr
# component ("ticket-pubsub"), which needs one Azure identity to resolve
# credentials for both sides. Rather than widen either service's own
# least-privilege identity (api: Sender-only, worker: Receiver-only — see
# infra/modules/platform), this identity is scoped narrowly to exactly that
# one job and attached to both container apps *in addition to* their own
# identities. Data Owner (not just Sender+Receiver) because the KEDA
# azure-servicebus scale rule below also needs to read subscription metrics
# to make scaling decisions, using this same identity.
resource "azurerm_user_assigned_identity" "dapr_pubsub" {
  name                = "${var.prefix}-${var.environment}-uami-dapr-pubsub"
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
}

resource "azurerm_role_assignment" "dapr_pubsub_owner" {
  scope                = var.servicebus_namespace_id
  role_definition_name = "Azure Service Bus Data Owner"
  principal_id         = azurerm_user_assigned_identity.dapr_pubsub.principal_id
}

resource "azurerm_container_app_environment_dapr_component" "ticket_pubsub" {
  name                         = "ticket-pubsub"
  container_app_environment_id = azurerm_container_app_environment.this.id
  component_type               = "pubsub.azure.servicebus.topics"
  version                      = "v1"

  metadata {
    name  = "namespaceName"
    value = var.servicebus_namespace_fqdn
  }

  metadata {
    name  = "azureClientId"
    value = azurerm_user_assigned_identity.dapr_pubsub.client_id
  }

  # The topic + "ticket-worker" subscription already exist (created by the
  # platform module) with Data Sender/Receiver-only roles — Dapr's default
  # behavior of trying to create/manage entities itself would need a
  # broader role than we grant on purpose, so disable it.
  metadata {
    name  = "disableEntityManagement"
    value = "true"
  }

  scopes = ["api", "ticket-worker"]

  depends_on = [azurerm_role_assignment.dapr_pubsub_owner]
}

# --- api: FastAPI backend, internal ingress only ----------------------------

resource "azurerm_container_app" "api" {
  name                         = "${var.prefix}-${var.environment}-api"
  container_app_environment_id = azurerm_container_app_environment.this.id
  resource_group_name          = var.resource_group_name
  revision_mode                = "Single"
  workload_profile_name        = "Consumption"

  identity {
    type         = "UserAssigned"
    identity_ids = [var.uami_api.id, azurerm_user_assigned_identity.dapr_pubsub.id]
  }

  registry {
    server   = var.container_registry_login_server
    identity = var.uami_api.id
  }

  dapr {
    app_id       = "api"
    app_port     = 8000
    app_protocol = "http"
  }

  ingress {
    external_enabled = false
    target_port      = 8000
    # Plain HTTP between apps within the environment — still only reachable
    # inside the ACA environment (internal ingress), never externally.
    # Chosen after live debugging showed the HTTPS path (ACA's default)
    # requires nginx to send exactly the right SNI to ACA's shared internal
    # routing point, via the non-obvious `proxy_ssl_name` directive (distinct
    # from `proxy_ssl_server_name on`, which sends the wrong value when
    # proxying through a named `upstream` block) — simpler to remove that
    # whole class of failure than get the SNI plumbing exactly right for a
    # same-environment call that gains no real confidentiality from TLS
    # anyway (traffic never leaves the platform's network).
    allow_insecure_connections = true
    traffic_weight {
      percentage      = 100
      latest_revision = true
    }
  }

  template {
    min_replicas = 0
    max_replicas = 3

    container {
      name   = "api"
      image  = local.api_image
      cpu    = 0.5
      memory = "1Gi"

      env {
        name  = "PROJECT_ENDPOINT"
        value = var.foundry_project_endpoint
      }
      env {
        name  = "AGENT_NAME"
        value = var.foundry_agent_name
      }
      env {
        name  = "MODEL_DEPLOYMENT_NAME"
        value = var.foundry_model_deployment_name
      }
      env {
        name  = "AZURE_CLIENT_ID"
        value = var.uami_api.client_id
      }
      env {
        name  = "PUBSUB_COMPONENT_NAME"
        value = "ticket-pubsub"
      }
      env {
        name  = "SERVICEBUS_TOPIC_NAME"
        value = var.servicebus_topic_name
      }
      env {
        name  = "SERVICEBUS_NAMESPACE_FQDN"
        value = var.servicebus_namespace_fqdn
      }
      env {
        name  = "STORAGE_ACCOUNT_NAME"
        value = var.storage_account_name
      }
      env {
        name  = "APPLICATIONINSIGHTS_CONNECTION_STRING"
        value = var.application_insights_connection_string
      }
      env {
        name  = "ALLOWED_ORIGINS"
        value = "*"
      }
      env {
        name  = "LOG_LEVEL"
        value = "INFO"
      }
      env {
        name  = "ENVIRONMENT"
        value = var.environment
      }

      liveness_probe {
        transport = "HTTP"
        path      = "/healthz"
        port      = 8000
      }
      readiness_probe {
        transport = "HTTP"
        path      = "/healthz"
        port      = 8000
      }
    }
  }

  tags = var.tags
}

# --- ticket-worker: Dapr subscriber, no ingress at all ----------------------
# Nothing outside the environment calls this app directly — Dapr delivers
# pub/sub messages to it sidecar-to-app over localhost regardless of ACA
# ingress, and KEDA's azure-servicebus scaler wakes it from zero by polling
# the subscription directly, independent of ingress/HTTP traffic.

resource "azurerm_container_app" "ticket_worker" {
  name                         = "${var.prefix}-${var.environment}-worker"
  container_app_environment_id = azurerm_container_app_environment.this.id
  resource_group_name          = var.resource_group_name
  revision_mode                = "Single"
  workload_profile_name        = "Consumption"

  identity {
    type         = "UserAssigned"
    identity_ids = [var.uami_worker.id, azurerm_user_assigned_identity.dapr_pubsub.id]
  }

  registry {
    server   = var.container_registry_login_server
    identity = var.uami_worker.id
  }

  dapr {
    app_id       = "ticket-worker" # must match the subscription name below
    app_port     = 8000
    app_protocol = "http"
  }

  template {
    min_replicas = 0
    max_replicas = 5

    container {
      name   = "ticket-worker"
      image  = local.worker_image
      cpu    = 0.5
      memory = "1Gi"

      env {
        name  = "AZURE_CLIENT_ID"
        value = var.uami_worker.client_id
      }
      env {
        name  = "STORAGE_ACCOUNT_NAME"
        value = var.storage_account_name
      }
      env {
        name  = "PUBSUB_COMPONENT_NAME"
        value = "ticket-pubsub"
      }
      env {
        name  = "SERVICEBUS_TOPIC_NAME"
        value = var.servicebus_topic_name
      }
      env {
        name  = "KEY_VAULT_URI"
        value = var.key_vault_uri
      }
      env {
        name  = "TEAMS_WEBHOOK_SECRET_NAME"
        value = "teams-webhook-url"
      }
      env {
        name  = "LOG_LEVEL"
        value = "INFO"
      }
      env {
        name  = "ENVIRONMENT"
        value = var.environment
      }

      liveness_probe {
        transport = "HTTP"
        path      = "/healthz"
        port      = 8000
      }
    }

    custom_scale_rule {
      name             = "servicebus-ticket-events"
      custom_rule_type = "azure-servicebus"
      metadata = {
        topicName        = var.servicebus_topic_name
        subscriptionName = var.servicebus_subscription_name
        namespace        = var.servicebus_namespace_fqdn
        messageCount     = "5"
      }
      identity_id = azurerm_user_assigned_identity.dapr_pubsub.id
    }
  }

  tags = var.tags
}

# --- frontend: nginx serving the built React app, external ingress ---------

resource "azurerm_container_app" "frontend" {
  name                         = "${var.prefix}-${var.environment}-frontend"
  container_app_environment_id = azurerm_container_app_environment.this.id
  resource_group_name          = var.resource_group_name
  revision_mode                = "Single"
  workload_profile_name        = "Consumption"

  identity {
    type         = "UserAssigned"
    identity_ids = [var.uami_frontend.id]
  }

  registry {
    server   = var.container_registry_login_server
    identity = var.uami_frontend.id
  }

  # Enabled so nginx can reach the api app through the sidecar's local
  # service-invocation API (localhost:3500/v1.0/invoke/api/method/...)
  # instead of ACA's internal-ingress FQDN — see nginx.conf.template for why.
  dapr {
    app_id       = "frontend"
    app_port     = 8080
    app_protocol = "http"
  }

  ingress {
    external_enabled = true
    target_port      = 8080
    traffic_weight {
      percentage      = 100
      latest_revision = true
    }
  }

  template {
    min_replicas = 0
    max_replicas = 3

    container {
      name   = "frontend"
      image  = local.frontend_image
      cpu    = 0.25
      memory = "0.5Gi"

      liveness_probe {
        transport = "HTTP"
        path      = "/"
        port      = 8080
      }
    }
  }

  tags = var.tags
}
