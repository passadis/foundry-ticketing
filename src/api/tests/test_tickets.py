from datetime import datetime, timezone
from unittest.mock import MagicMock

from app.main import app
from app.models import Ticket, TicketStatus, TicketUrgency
from app.ticket_store import get_ticket_store


def _make_ticket(ticket_id: str, conversation_id: str) -> Ticket:
    now = datetime.now(tz=timezone.utc)
    return Ticket(
        ticket_id=ticket_id,
        conversation_id=conversation_id,
        subject="VPN issue",
        description="Drops every hour",
        category="vpn",
        urgency=TicketUrgency.MEDIUM,
        status=TicketStatus.NEW,
        created_at=now,
        updated_at=now,
    )


def test_list_tickets_for_conversation(client):
    fake_store = MagicMock()
    fake_store.list_for_conversation.return_value = [_make_ticket("t1", "conv-1")]
    app.dependency_overrides[get_ticket_store] = lambda: fake_store

    try:
        response = client.get("/tickets", params={"conversation_id": "conv-1"})
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["ticket_id"] == "t1"
    fake_store.list_for_conversation.assert_called_once_with("conv-1")


def test_get_ticket_found(client):
    fake_store = MagicMock()
    fake_store.get_by_id.return_value = _make_ticket("t1", "conv-1")
    app.dependency_overrides[get_ticket_store] = lambda: fake_store

    try:
        response = client.get("/tickets/t1")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["ticket_id"] == "t1"


def test_get_ticket_not_found(client):
    fake_store = MagicMock()
    fake_store.get_by_id.return_value = None
    app.dependency_overrides[get_ticket_store] = lambda: fake_store

    try:
        response = client.get("/tickets/does-not-exist")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 404
