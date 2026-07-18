"""Posts a ticket-created notification to a Power Automate "When an HTTP
request is received" trigger.

No ITSM simulation here by design (see docs/architecture.md) — a ticket's
only "life" in this demo is a real notification landing in a real Teams
channel, not a fake status timer.

Deliberately sends flat ticket fields, not a pre-built Adaptive Card JSON
blob: card presentation lives entirely in the Power Automate flow (an
"Initialize variable" step per field, or direct `triggerBody()?['field']`
expressions in a "Post adaptive card in a channel" action), so restyling
the card never requires a Python change. See docs/architecture.md for the
exact flow schema and a ready-to-paste card template.
"""

import logging

import httpx

from app.config import get_settings
from app.secrets import get_configured_secret

logger = logging.getLogger(__name__)

_POST_TIMEOUT_SECONDS = 5.0

# Exactly the ticket-events payload, unchanged — one shape from
# create_ticket's publish (src/api/app/tools.py) through to this webhook
# POST, so there's a single contract to document instead of three.
_FIELDS = (
    "ticket_id",
    "conversation_id",
    "subject",
    "description",
    "category",
    "urgency",
    "requester_email",
    "status",
    "created_at",
    "updated_at",
)


def build_payload(event: dict) -> dict:
    return {field: event.get(field) for field in _FIELDS}


def send_notification(event: dict) -> None:
    settings = get_settings()
    webhook_url = get_configured_secret(settings.teams_webhook_secret_name)

    if webhook_url is None:
        logger.warning(
            "Teams webhook not configured; skipping notification",
            extra={"extra_fields": {"ticket_id": event.get("ticket_id")}},
        )
        return

    payload = build_payload(event)

    try:
        response = httpx.post(webhook_url, json=payload, timeout=_POST_TIMEOUT_SECONDS)
        response.raise_for_status()
        logger.info(
            "Posted ticket notification to Teams",
            extra={"extra_fields": {"ticket_id": event.get("ticket_id")}},
        )
    except httpx.HTTPError as exc:
        # Notification failures are logged, not raised: the ticket row is
        # already written by the time this runs, and a Teams outage
        # shouldn't cause Dapr to redeliver (and re-write) the whole event.
        logger.error(
            "Failed to post ticket notification to Teams",
            extra={"extra_fields": {"ticket_id": event.get("ticket_id"), "error": str(exc)}},
        )
