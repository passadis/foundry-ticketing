from functools import lru_cache

from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

from app.config import get_settings

_PLACEHOLDER_VALUES = {"", "UNSET"}


@lru_cache
def _secret_client() -> SecretClient | None:
    settings = get_settings()
    if not settings.key_vault_uri:
        return None
    credential = DefaultAzureCredential(managed_identity_client_id=settings.azure_client_id)
    return SecretClient(vault_url=settings.key_vault_uri, credential=credential)


def get_configured_secret(name: str) -> str | None:
    """Returns the secret value, or None if Key Vault isn't configured, the
    secret doesn't exist, or it's still the Terraform-seeded placeholder.
    """
    client = _secret_client()
    if client is None:
        return None
    try:
        value = client.get_secret(name).value
    except Exception:
        return None
    if not value or value in _PLACEHOLDER_VALUES:
        return None
    return value
