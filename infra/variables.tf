variable "prefix" {
  type        = string
  description = "Short name prefix used to build resource names (e.g. \"helpdesk\"). Keep this to 8 characters or fewer: it's combined with the environment name and a random suffix inside globally-unique names such as the Key Vault and Storage Account, which have tight length limits (24 characters)."

  validation {
    condition     = can(regex("^[a-z][a-z0-9]{1,7}$", var.prefix))
    error_message = "prefix must be 2-8 lowercase alphanumeric characters, starting with a letter."
  }
}

variable "environment" {
  type        = string
  default     = "dev"
  description = "Deployment environment name (e.g. dev, staging, prod). Kept short for the same length-limit reasons as prefix."

  validation {
    condition     = can(regex("^[a-z][a-z0-9]{1,9}$", var.environment))
    error_message = "environment must be 2-10 lowercase alphanumeric characters, starting with a letter."
  }
}

variable "location" {
  type        = string
  default     = "swedencentral"
  description = "Azure region for all resources. Must be a region where the Foundry model deployment chosen via foundry_model_name/foundry_model_version is actually available with quota — verify with `az cognitiveservices model list --location <region> --query \"[?model.name=='<model>']\"` before the first apply, since model availability shifts over time and this default is not guaranteed to stay valid."
}

variable "tags" {
  type        = map(string)
  default     = {}
  description = "Common tags applied to every resource."
}

variable "deployer_principal_id" {
  type        = string
  default     = null
  description = "Entra object ID of the human (or service principal) who will seed the knowledge base and author Prompt Agents after `terraform apply` (via `az login` + the Foundry SDK/portal). Granted the Foundry Project Manager role on the project. Get it with `az ad signed-in-user show --query id -o tsv`. Leave null to skip (you can grant it manually later)."
}

variable "teams_webhook_url" {
  type        = string
  default     = null
  sensitive   = true
  description = "Teams Workflows webhook URL the ticket-worker posts Adaptive Card notifications to. Leave null to store a placeholder — the worker logs a warning and skips notification rather than failing. See docs/architecture.md for how to create the Teams Workflow."
}

variable "foundry_model_name" {
  type        = string
  default     = "gpt-4o-mini"
  description = "Model name to deploy in the Foundry account. Kept to a mini-class model by default to stay cheap to run for a demo."
}

variable "foundry_model_version" {
  type        = string
  default     = "2024-07-18"
  description = "Model version for foundry_model_name. Check current availability in your chosen location before applying."
}

variable "foundry_model_sku_name" {
  type        = string
  default     = "GlobalStandard"
  description = "Deployment SKU for the model (e.g. GlobalStandard, Standard, DataZoneStandard)."
}

variable "foundry_model_capacity" {
  type        = number
  default     = 30
  description = "Deployment capacity in units of 1,000 tokens-per-minute. GlobalStandard bills per-token (not per-provisioned-capacity), so this only raises the throttling ceiling with no idle-cost impact — confirmed live that 8 throttled a single tool-calling conversation."
}

variable "image_tag" {
  type        = string
  default     = "latest"
  description = "Tag to deploy for all three service images (api, ticket-worker, frontend). Build/push with `az acr build --registry <acr-name> --image <service>:<tag> ./src/<service>` before applying with a new tag."
}
