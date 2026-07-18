from functools import lru_cache

from azure.data.tables import TableServiceClient, UpdateMode
from azure.identity import DefaultAzureCredential

from app.config import get_settings


@lru_cache
def _table_client():
    settings = get_settings()
    if not settings.storage_account_name:
        return None
    credential = DefaultAzureCredential(managed_identity_client_id=settings.azure_client_id)
    endpoint = f"https://{settings.storage_account_name}.table.core.windows.net"
    service_client = TableServiceClient(endpoint=endpoint, credential=credential)
    return service_client.get_table_client(settings.storage_table_name)


def upsert_ticket(event: dict) -> None:
    """Writes/updates the ticket row for a ticket.created (or future
    status-change) event. PartitionKey/RowKey match the read side exactly
    (src/api/app/ticket_store.py) — see docs/architecture.md 'Read path
    split': this is the only writer, the api only ever reads.

    Upsert (not insert) is what makes create_ticket idempotent end-to-end:
    a duplicate event for the same (conversation_id, subject) — and
    therefore the same deterministic ticket_id — just re-writes the same
    row instead of erroring or duplicating.
    """
    table = _table_client()
    if table is None:
        raise RuntimeError("STORAGE_ACCOUNT_NAME is not configured; cannot write ticket")

    entity = {
        "PartitionKey": event["conversation_id"],
        "RowKey": event["ticket_id"],
        "subject": event["subject"],
        "description": event["description"],
        "category": event["category"],
        "urgency": event["urgency"],
        "requester_email": event.get("requester_email"),
        "status": event["status"],
        "created_at": event["created_at"],
        "updated_at": event["updated_at"],
    }
    table.upsert_entity(entity, mode=UpdateMode.MERGE)
