import os

os.environ.setdefault("ENVIRONMENT", "test")

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def sample_event() -> dict:
    return {
        "type": "ticket.created",
        "ticket_id": "abc123",
        "conversation_id": "conv-1",
        "subject": "VPN drops every hour",
        "description": "Happens on home Wi-Fi only.",
        "category": "vpn",
        "urgency": "medium",
        "requester_email": "jane.doe@contoso.com",
        "status": "New",
        "created_at": "2026-07-17T12:00:00+00:00",
        "updated_at": "2026-07-17T12:00:00+00:00",
    }
