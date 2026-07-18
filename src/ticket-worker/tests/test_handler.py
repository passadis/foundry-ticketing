from unittest.mock import MagicMock

import pytest

from app import handler


def test_process_ticket_event_writes_then_notifies(monkeypatch, sample_event):
    upsert_mock = MagicMock()
    notify_mock = MagicMock()
    monkeypatch.setattr(handler, "upsert_ticket", upsert_mock)
    monkeypatch.setattr(handler, "send_notification", notify_mock)

    handler.process_ticket_event(sample_event)

    upsert_mock.assert_called_once_with(sample_event)
    notify_mock.assert_called_once_with(sample_event)


def test_process_ticket_event_propagates_write_failures(monkeypatch, sample_event):
    monkeypatch.setattr(handler, "upsert_ticket", MagicMock(side_effect=RuntimeError("boom")))
    notify_mock = MagicMock()
    monkeypatch.setattr(handler, "send_notification", notify_mock)

    with pytest.raises(RuntimeError):
        handler.process_ticket_event(sample_event)

    notify_mock.assert_not_called()
