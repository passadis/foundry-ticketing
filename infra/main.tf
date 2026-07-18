module "platform" {
  source = "./modules/platform"

  prefix                = var.prefix
  environment           = var.environment
  location              = var.location
  tags                  = var.tags
  deployer_principal_id = var.deployer_principal_id
  teams_webhook_url     = var.teams_webhook_url
}

module "foundry" {
  source = "./modules/foundry"

  prefix              = var.prefix
  environment         = var.environment
  location            = var.location
  resource_group_name = module.platform.resource_group_name
  random_suffix       = module.platform.random_suffix
  tags                = var.tags

  api_uami_principal_id = module.platform.uami_api.principal_id
  deployer_principal_id = var.deployer_principal_id

  model_name     = var.foundry_model_name
  model_version  = var.foundry_model_version
  model_sku_name = var.foundry_model_sku_name
  model_capacity = var.foundry_model_capacity
}

module "observability" {
  source = "./modules/observability"

  prefix              = var.prefix
  environment         = var.environment
  location            = var.location
  resource_group_name = module.platform.resource_group_name
  tags                = var.tags
}

module "aca" {
  source = "./modules/aca"

  prefix              = var.prefix
  environment         = var.environment
  location            = var.location
  resource_group_name = module.platform.resource_group_name
  tags                = var.tags
  image_tag           = var.image_tag

  log_analytics_workspace_id             = module.observability.log_analytics_workspace_id
  application_insights_connection_string = module.observability.application_insights_connection_string

  container_registry_login_server = module.platform.container_registry_login_server
  key_vault_uri                   = module.platform.key_vault_uri
  storage_account_name            = module.platform.storage_account_name

  servicebus_namespace_id      = module.platform.servicebus_namespace_id
  servicebus_namespace_fqdn    = module.platform.servicebus_namespace_fqdn
  servicebus_topic_name        = module.platform.servicebus_topic_name
  servicebus_subscription_name = module.platform.servicebus_subscription_name

  uami_api      = module.platform.uami_api
  uami_worker   = module.platform.uami_worker
  uami_frontend = module.platform.uami_frontend

  foundry_project_endpoint      = module.foundry.project_endpoint
  foundry_model_deployment_name = module.foundry.model_deployment_name
}
