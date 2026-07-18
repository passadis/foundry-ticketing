from unittest.mock import MagicMock

import pytest

from app import ticket_writer


def test_upsert_ticket_writes_expected_entity_shape(monkeypatch, sample_event):
    fake_table = MagicMock()
    monkeypatch.setattr(ticket_writer, "_table_client", lambda: fake_table)

    ticket_writer.upsert_ticket(sample_event)

    fake_table.upsert_entity.assert_called_once()
    (entity,), kwargs = fake_table.upsert_entity.call_args
    assert entity["PartitionKey"] == "conv-1"
    assert entity["RowKey"] == "abc123"
    assert entity["subject"] == sample_event["subject"]
    assert entity["status"] == "New"
    assert kwargs["mode"] == ticket_writer.UpdateMode.MERGE


def test_upsert_ticket_raises_when_storage_not_configured(monkeypatch, sample_event):
    monkeypatch.setattr(ticket_writer, "_table_client", lambda: None)

    with pytest.raises(RuntimeError):
        ticket_writer.upsert_ticket(sample_event)
