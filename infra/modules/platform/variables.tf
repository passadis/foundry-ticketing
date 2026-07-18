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
  description = "Azure region for all platform resources."
}

variable "tags" {
  type        = map(string)
  default     = {}
  description = "Common tags applied to every resource."
}

variable "deployer_principal_id" {
  type        = string
  default     = null
  description = "Optional Entra object ID of a human deployer to grant Key Vault Secrets User (read-only) so they can inspect seeded secrets locally. The identity actually running `terraform apply` is granted Key Vault Secrets Officer automatically so it can write the webhook secret."
}

variable "teams_webhook_url" {
  type        = string
  default     = null
  sensitive   = true
  description = "Teams Workflows webhook URL the ticket-worker posts Adaptive Card notifications to. Leave null to store a placeholder — the worker logs a warning and skips notification rather than failing. See docs/architecture.md for how to create the Teams Workflow."
}
