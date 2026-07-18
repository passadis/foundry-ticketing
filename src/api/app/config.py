from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    environment: str = "local"
    log_level: str = "INFO"

    # Foundry
    project_endpoint: str
    agent_name: str = "helpdesk-agent"
    model_deployment_name: str = "gpt-4o-mini"

    # Managed identity: set to the api UAMI's client ID in ACA. Left unset
    # for local dev, where DefaultAzureCredential falls back to az login.
    azure_client_id: str | None = None

    # Ticket events (Dapr pub/sub in ACA; direct Service Bus SDK fallback locally)
    dapr_http_port: int = 3500
    pubsub_component_name: str = "ticket-pubsub"
    servicebus_namespace_fqdn: str | None = None
    servicebus_topic_name: str = "ticket-events"

    # Ticket read path (direct Table Storage query)
    storage_account_name: str | None = None
    storage_table_name: str = "tickets"

    # Observability
    applicationinsights_connection_string: str | None = None

    # CORS
    allowed_origins: str = "*"

    @property
    def allowed_origins_list(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
