from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    environment: str = "local"
    log_level: str = "INFO"

    # Managed identity: set to the worker UAMI's client ID in ACA. Left
    # unset for local dev, where DefaultAzureCredential falls back to az login.
    azure_client_id: str | None = None

    # Ticket table (writer side — see src/api/app/ticket_store.py for the
    # read side; schemas must match).
    storage_account_name: str | None = None
    storage_table_name: str = "tickets"

    # Dapr subscription (used only when running under Dapr, in ACA)
    pubsub_component_name: str = "ticket-pubsub"

    # Direct Service Bus access (local dev consumer, bypassing Dapr — see
    # app/local_consumer.py)
    servicebus_namespace_fqdn: str | None = None
    servicebus_topic_name: str = "ticket-events"
    servicebus_subscription_name: str = "ticket-worker"

    # Teams notification
    key_vault_uri: str | None = None
    teams_webhook_secret_name: str = "teams-webhook-url"


@lru_cache
def get_settings() -> Settings:
    return Settings()
