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
