output "environment_id" {
  value       = azurerm_container_app_environment.this.id
  description = "Resource ID of the Container Apps environment."
}

output "environment_default_domain" {
  value       = azurerm_container_app_environment.this.default_domain
  description = "Default DNS suffix of the environment (for reference/debugging; apps call each other by name, not this)."
}

output "api_fqdn" {
  value       = azurerm_container_app.api.name
  description = "api container app name (internal ingress only — no public FQDN)."
}

output "ticket_worker_name" {
  value       = azurerm_container_app.ticket_worker.name
  description = "ticket-worker container app name (no ingress)."
}

output "frontend_url" {
  value       = "https://${azurerm_container_app.frontend.ingress[0].fqdn}"
  description = "Public URL of the deployed frontend — the demo entry point."
}
