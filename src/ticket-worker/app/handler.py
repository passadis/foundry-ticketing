import logging

from app.notifier import send_notification
from app.ticket_writer import upsert_ticket

logger = logging.getLogger(__name__)


def process_ticket_event(event: dict) -> None:
    """Writes the ticket row, then attempts a Teams notification.

    Table write failures propagate (so Dapr/the local consumer redelivers —
    safe, since upsert is idempotent). Notification failures are handled
    inside send_notification and never raise, so a Teams outage can't block
    acknowledging the event.
    """
    upsert_ticket(event)
    logger.info("Ticket persisted", extra={"extra_fields": {"ticket_id": event.get("ticket_id")}})
    send_notification(event)
