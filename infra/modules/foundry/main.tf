# NOTE: azurerm_ai_foundry / azurerm_ai_foundry_project (added in azurerm 4.19.0)
# are the *hub-based, classic* Foundry resources and are not what the GA,
# project-based Foundry Agent Service uses. This module follows the current
# official guidance (see docs/architecture.md §4) and provisions the
# project-based model directly on azurerm_cognitive_account, which is fully
# covered by azurerm — no azapi resources are needed here.

resource "azurerm_cognitive_account" "this" {
  name                = "${var.prefix}-${var.environment}-foundry-${var.random_suffix}"
  resource_group_name = var.resource_group_name
  location            = var.location
  kind                = "AIServices"
  sku_name            = "S0"

  # Required for the account to work as a Foundry resource (agents, projects)
  # rather than a plain Cognitive Services / Azure OpenAI account.
  custom_subdomain_name      = "${var.prefix}-${var.environment}-foundry-${var.random_suffix}"
  project_management_enabled = true

  # Enforces the "no API keys anywhere" constraint at the account level:
  # only Entra ID (managed identity / user) auth is accepted, key-based
  # auth is rejected outright even if a caller has a key.
  local_auth_enabled = false

  identity {
    type = "SystemAssigned"
  }

  tags = var.tags
}

resource "azurerm_cognitive_account_project" "this" {
  name                 = "${var.prefix}-${var.environment}-project"
  cognitive_account_id = azurerm_cognitive_account.this.id
  location             = azurerm_cognitive_account.this.location

  identity {
    type = "SystemAssigned"
  }

  tags = var.tags
}

resource "azurerm_cognitive_deployment" "model" {
  name                 = var.model_name
  cognitive_account_id = azurerm_cognitive_account.this.id

  sku {
    name     = var.model_sku_name
    capacity = var.model_capacity
  }

  model {
    format  = "OpenAI"
    name    = var.model_name
    version = var.model_version
  }
}

# Built-in "Foundry Agent Consumer" only grants endpoints/interact/action.
# That's enough to call the Responses API against an *existing* thread, but
# the openai-python conversations.create() call the api service makes on
# every new chat (see src/api/app/agent_service.py) creates a thread under
# the hood, which needs the agents/write data action too (confirmed live —
# Foundry Agent Consumer alone produced a 403 PermissionDenied on
# conversations.create()). Foundry User grants agents/write but also
# Microsoft.CognitiveServices/* wholesale (including accounts/listkeys/action)
# — far broader than a chat runtime needs — so this custom role grants just
# the three data actions actually exercised: interact, agents read, agents
# write. No agents/delete: the api never deletes conversations.
resource "azurerm_role_definition" "agent_runtime" {
  name        = "${var.prefix}-${var.environment}-foundry-agent-runtime"
  scope       = azurerm_cognitive_account.this.id
  description = "Interact with Foundry agent endpoints and create/read conversations (threads/messages), without broader project or key-read access."

  permissions {
    data_actions = [
      "Microsoft.CognitiveServices/accounts/AIServices/endpoints/interact/action",
      "Microsoft.CognitiveServices/accounts/AIServices/agents/read",
      "Microsoft.CognitiveServices/accounts/AIServices/agents/write",
    ]
  }

  assignable_scopes = [
    azurerm_cognitive_account.this.id,
  ]
}

resource "azurerm_role_assignment" "agent_consumer_api" {
  scope              = azurerm_cognitive_account_project.this.id
  role_definition_id = azurerm_role_definition.agent_runtime.role_definition_resource_id
  principal_id       = var.api_uami_principal_id
}

# The human/service principal that authors Prompt Agents and seeds the
# knowledge base needs enough control-plane + data-plane access to do both,
# plus the ability to assign Foundry User/Agent Consumer to an agent's
# identity after it's created (role assignments against an agent identity
# can only happen once the agent exists).
resource "azurerm_role_assignment" "project_manager_deployer" {
  count                = var.deployer_principal_id != null ? 1 : 0
  scope                = azurerm_cognitive_account_project.this.id
  role_definition_name = "Foundry Project Manager"
  principal_id         = var.deployer_principal_id
}
