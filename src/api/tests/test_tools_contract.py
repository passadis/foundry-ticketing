from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest

from app import tools
from app.models import Ticket, TicketStatus, TicketUrgency


def test_create_ticket_is_deterministic(monkeypatch):
    monkeypatch.setattr(tools, "publish_ticket_event", MagicMock())

    first = tools.create_ticket(
        conversation_id="conv-1",
        subject="VPN drops every hour",
        description="Happens on home Wi-Fi only.",
        category="vpn",
        urgency="medium",
    )
    second = tools.create_ticket(
        conversation_id="conv-1",
        subject="VPN drops every hour",
        description="Different wording this time but same issue.",
        category="vpn",
        urgency="high",
    )

    assert first["ticket_id"] == second["ticket_id"]
    assert first["status"] == TicketStatus.NEW.value


def test_create_ticket_differs_across_conversations(monkeypatch):
    monkeypatch.setattr(tools, "publish_ticket_event", MagicMock())

    a = tools.create_ticket(
        conversation_id="conv-1", subject="VPN issue", description="x", category="vpn", urgency="low"
    )
    b = tools.create_ticket(
        conversation_id="conv-2", subject="VPN issue", description="x", category="vpn", urgency="low"
    )

    assert a["ticket_id"] != b["ticket_id"]


def test_create_ticket_publishes_expected_event_shape(monkeypatch):
    publish_mock = MagicMock()
    monkeypatch.setattr(tools, "publish_ticket_event", publish_mock)

    tools.create_ticket(
        conversation_id="conv-1",
        subject="Lost laptop",
        description="Left it on the train.",
        category="hardware",
        urgency="high",
        requester_email="jane.doe@contoso.com",
    )

    assert publish_mock.call_count == 1
    (event,), _ = publish_mock.call_args
    assert event["type"] == "ticket.created"
    assert event["conversation_id"] == "conv-1"
    assert event["subject"] == "Lost laptop"
    assert event["category"] == "hardware"
    assert event["urgency"] == "high"
    assert event["requester_email"] == "jane.doe@contoso.com"
    assert event["status"] == TicketStatus.NEW.value
    assert "ticket_id" in event and "created_at" in event and "updated_at" in event


@pytest.mark.parametrize(
    "kwargs",
    [
        {"subject": "", "description": "x", "category": "vpn", "urgency": "low"},
        {"subject": "x", "description": "  ", "category": "vpn", "urgency": "low"},
        {"subject": "x", "description": "x", "category": "not-a-real-category", "urgency": "low"},
        {"subject": "x", "description": "x", "category": "vpn", "urgency": "not-a-real-urgency"},
    ],
)
def test_create_ticket_rejects_invalid_input(monkeypatch, kwargs):
    monkeypatch.setattr(tools, "publish_ticket_event", MagicMock())
    with pytest.raises(ValueError):
        tools.create_ticket(conversation_id="conv-1", **kwargs)


def test_get_ticket_status_not_found(monkeypatch):
    fake_store = MagicMock()
    fake_store.get.return_value = None
    monkeypatch.setattr(tools, "TicketStore", lambda: fake_store)

    result = tools.get_ticket_status(conversation_id="conv-1", ticket_id="abc123")

    assert result["found"] is False


def test_get_ticket_status_found(monkeypatch):
    now = datetime.now(tz=timezone.utc)
    ticket = Ticket(
        ticket_id="abc123",
        conversation_id="conv-1",
        subject="VPN issue",
        description="x",
        category="vpn",
        urgency=TicketUrgency.MEDIUM,
        status=TicketStatus.IN_PROGRESS,
        created_at=now,
        updated_at=now,
    )
    fake_store = MagicMock()
    fake_store.get.return_value = ticket
    monkeypatch.setattr(tools, "TicketStore", lambda: fake_store)

    result = tools.get_ticket_status(conversation_id="conv-1", ticket_id="abc123")

    assert result == {
        "found": True,
        "ticket_id": "abc123",
        "status": TicketStatus.IN_PROGRESS.value,
        "updated_at": now.isoformat(),
    }


def test_build_function_tools_matches_schemas():
    built = tools.build_function_tools()
    names = {t.name for t in built}
    assert names == {"create_ticket", "get_ticket_status"}
    by_name = {t.name: t for t in built}
    assert by_name["create_ticket"].parameters == tools.CREATE_TICKET_SCHEMA
    assert by_name["get_ticket_status"].parameters == tools.GET_TICKET_STATUS_SCHEMA


@pytest.mark.parametrize("schema", [tools.CREATE_TICKET_SCHEMA, tools.GET_TICKET_STATUS_SCHEMA])
def test_schema_is_valid_for_strict_mode(schema):
    # OpenAI strict-mode function schemas reject any property that isn't
    # listed in "required" — optional-in-spirit fields must be nullable
    # instead of omitted. This caught a real 400 from the live Foundry API
    # during manual verification (requester_email was omitted from
    # required); keep this test so that regression can't come back silently.
    assert set(schema["required"]) == set(schema["properties"].keys())
