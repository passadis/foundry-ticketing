from unittest.mock import MagicMock

import httpx

from app import notifier


def test_build_payload_sends_flat_ticket_fields(sample_event):
    payload = notifier.build_payload(sample_event)

    assert payload == {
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


def test_build_payload_handles_missing_requester(sample_event):
    sample_event["requester_email"] = None
    payload = notifier.build_payload(sample_event)
    assert payload["requester_email"] is None


def test_send_notification_skips_when_webhook_not_configured(monkeypatch, sample_event):
    monkeypatch.setattr(notifier, "get_configured_secret", lambda name: None)
    post_mock = MagicMock()
    monkeypatch.setattr(httpx, "post", post_mock)

    notifier.send_notification(sample_event)

    post_mock.assert_not_called()


def test_send_notification_posts_flat_payload(monkeypatch, sample_event):
    monkeypatch.setattr(notifier, "get_configured_secret", lambda name: "https://example.com/webhook")
    post_mock = MagicMock(return_value=MagicMock(raise_for_status=MagicMock()))
    monkeypatch.setattr(httpx, "post", post_mock)

    notifier.send_notification(sample_event)

    post_mock.assert_called_once()
    (url,), kwargs = post_mock.call_args
    assert url == "https://example.com/webhook"
    assert kwargs["json"] == notifier.build_payload(sample_event)


def test_send_notification_does_not_raise_on_http_error(monkeypatch, sample_event):
    monkeypatch.setattr(notifier, "get_configured_secret", lambda name: "https://example.com/webhook")

    def raise_error(*args, **kwargs):
        raise httpx.ConnectError("boom")

    monkeypatch.setattr(httpx, "post", raise_error)

    notifier.send_notification(sample_event)  # should not raise
