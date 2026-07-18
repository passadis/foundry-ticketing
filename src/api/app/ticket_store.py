import hashlib
from datetime import datetime, timezone
from functools import lru_cache

from azure.core.exceptions import ResourceNotFoundError
from azure.data.tables import TableServiceClient
from azure.identity import DefaultAzureCredential

from app.config import Settings, get_settings
from app.models import Ticket, TicketStatus, TicketUrgency


def compute_ticket_id(conversation_id: str, subject: str) -> str:
    """Deterministic ticket ID from (conversation, subject) so a repeated
    create_ticket tool call for the same issue in the same conversation
    collapses to the same ID instead of creating a duplicate.
    """
    key = f"{conversation_id}:{subject.strip().lower()}"
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]


@lru_cache
def _table_service_client() -> TableServiceClient | None:
    settings = get_settings()
    if not settings.storage_account_name:
        return None
    credential = DefaultAzureCredential(managed_identity_client_id=settings.azure_client_id)
    endpoint = f"https://{settings.storage_account_name}.table.core.windows.net"
    return TableServiceClient(endpoint=endpoint, credential=credential)


def _entity_to_ticket(entity: dict) -> Ticket:
    return Ticket(
        ticket_id=entity["RowKey"],
        conversation_id=entity["PartitionKey"],
        subject=entity["subject"],
        description=entity["description"],
        category=entity["category"],
        urgency=TicketUrgency(entity["urgency"]),
        requester_email=entity.get("requester_email"),
        status=TicketStatus(entity["status"]),
        created_at=datetime.fromisoformat(entity["created_at"]),
        updated_at=datetime.fromisoformat(entity["updated_at"]),
    )


class TicketStore:
    """Read-only view over the tickets table. Writes are owned by the
    ticket-worker service, which upserts rows as it consumes ticket-events —
    see docs/architecture.md 'Read path split'. A ticket may not exist yet
    immediately after create_ticket publishes its event; that's expected
    eventual consistency, not a bug.
    """

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()

    def _table_client(self):
        client = _table_service_client()
        if client is None:
            return None
        return client.get_table_client(self._settings.storage_table_name)

    def get(self, ticket_id: str, conversation_id: str) -> Ticket | None:
        table = self._table_client()
        if table is None:
            return None
        try:
            entity = table.get_entity(partition_key=conversation_id, row_key=ticket_id)
        except ResourceNotFoundError:
            return None
        return _entity_to_ticket(entity)

    def get_by_id(self, ticket_id: str) -> Ticket | None:
        """Point lookup without knowing the conversation partition key up
        front (used by GET /tickets/{id}). Table Storage has no cross-partition
        point query, so this does a filtered scan on RowKey — fine at this
        scale, would need a secondary index if ticket volume grew large.
        """
        table = self._table_client()
        if table is None:
            return None
        results = table.query_entities(query_filter=f"RowKey eq '{ticket_id}'")
        entity = next(iter(results), None)
        return _entity_to_ticket(entity) if entity else None

    def list_for_conversation(self, conversation_id: str) -> list[Ticket]:
        table = self._table_client()
        if table is None:
            return []
        entities = table.query_entities(query_filter=f"PartitionKey eq '{conversation_id}'")
        return [_entity_to_ticket(e) for e in entities]


@lru_cache
def get_ticket_store() -> TicketStore:
    return TicketStore()


def now_iso() -> str:
    return datetime.now(tz=timezone.utc).isoformat()
