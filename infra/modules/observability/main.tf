# Kept intentionally minimal (Log Analytics + workspace-based App Insights)
# — this is the ACA environment's required log destination first, and the
# tracing/token-metrics story from CLAUDE.md's Phase 4 second. 30-day
# retention and PerGB2018 keep this cheap for a demo.

resource "azurerm_log_analytics_workspace" "this" {
  name                = "${var.prefix}-${var.environment}-law"
  location            = var.location
  resource_group_name = var.resource_group_name
  sku                 = "PerGB2018"
  retention_in_days   = 30
  tags                = var.tags
}

resource "azurerm_application_insights" "this" {
  name                = "${var.prefix}-${var.environment}-appi"
  location            = var.location
  resource_group_name = var.resource_group_name
  workspace_id        = azurerm_log_analytics_workspace.this.id
  application_type    = "web"
  tags                = var.tags
}
