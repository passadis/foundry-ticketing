output "log_analytics_workspace_id" {
  value       = azurerm_log_analytics_workspace.this.id
  description = "Resource ID, required by azurerm_container_app_environment."
}

output "log_analytics_workspace_name" {
  value       = azurerm_log_analytics_workspace.this.name
  description = "Name of the Log Analytics workspace, used for diagnostic settings."
}

output "application_insights_connection_string" {
  value       = azurerm_application_insights.this.connection_string
  description = "App Insights connection string, set as APPLICATIONINSIGHTS_CONNECTION_STRING for the api service."
  sensitive   = true
}
