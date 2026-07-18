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
  description = "Azure region for the Foundry account. Must have quota/availability for the chosen model deployment."
}

variable "resource_group_name" {
  type        = string
  description = "Name of the resource group to deploy the Foundry account into."
}

variable "random_suffix" {
  type        = string
  description = "Random suffix (shared with the platform module) used to keep the Foundry account's globally-unique custom subdomain name collision-free."
}

variable "tags" {
  type        = map(string)
  default     = {}
  description = "Common tags applied to every resource."
}

variable "api_uami_principal_id" {
  type        = string
  description = "Principal (object) ID of the api service's user-assigned managed identity. Granted the least-privilege Foundry Agent Consumer role on the project so it can call agent endpoints but not create or manage agents."
}

variable "deployer_principal_id" {
  type        = string
  default     = null
  description = "Optional Entra object ID of a human deployer, granted Foundry Project Manager on the project so they can author Prompt Agents and seed the knowledge base after `terraform apply` (via az login). Leave null to skip and grant manually later."
}

variable "model_name" {
  type        = string
  description = "Model name to deploy (e.g. gpt-4o-mini)."
}

variable "model_version" {
  type        = string
  description = "Model version to deploy."
}

variable "model_sku_name" {
  type        = string
  description = "Deployment SKU (e.g. GlobalStandard)."
}

variable "model_capacity" {
  type        = number
  description = "Deployment capacity in units of 1,000 tokens-per-minute."
}
