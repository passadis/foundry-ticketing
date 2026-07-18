from unittest.mock import MagicMock

from app import main as main_module


def test_healthz(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_dapr_subscribe_shape(client):
    response = client.get("/dapr/subscribe")
    assert response.status_code == 200
    subscriptions = response.json()
    assert len(subscriptions) == 1
    assert subscriptions[0]["topic"] == "ticket-events"
    assert subscriptions[0]["route"] == "/events/ticket-created"


def test_handle_ticket_created_unwraps_cloudevents_envelope(client, monkeypatch, sample_event):
    process_mock = MagicMock()
    monkeypatch.setattr(main_module, "process_ticket_event", process_mock)

    envelope = {"specversion": "1.0", "type": "com.dapr.event.sent", "data": sample_event}
    response = client.post("/events/ticket-created", json=envelope)

    assert response.status_code == 200
    assert response.json() == {"status": "SUCCESS"}
    process_mock.assert_called_once_with(sample_event)


def test_handle_ticket_created_returns_retry_on_failure(client, monkeypatch, sample_event):
    monkeypatch.setattr(main_module, "process_ticket_event", MagicMock(side_effect=RuntimeError("boom")))

    response = client.post("/events/ticket-created", json={"data": sample_event})

    assert response.status_code == 200
    assert response.json() == {"status": "RETRY"}
