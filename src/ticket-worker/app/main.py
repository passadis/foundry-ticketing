import logging

from fastapi import FastAPI, Request

from app.config import get_settings
from app.handler import process_ticket_event
from app.logging_config import configure_logging

settings = get_settings()
configure_logging(settings.log_level)
logger = logging.getLogger(__name__)

app = FastAPI(title="HelpDesk Ticket Worker", version="0.1.0")


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.get("/dapr/subscribe")
def subscribe() -> list[dict]:
    """Dapr calls this at sidecar startup to discover subscriptions."""
    return [
        {
            "pubsubname": settings.pubsub_component_name,
            "topic": settings.servicebus_topic_name,
            "route": "/events/ticket-created",
        }
    ]


@app.post("/events/ticket-created")
async def handle_ticket_created(request: Request) -> dict:
    envelope = await request.json()
    # Dapr wraps published messages in a CloudEvents envelope; the payload
    # we published is in `data`.
    event = envelope.get("data", envelope)

    try:
        process_ticket_event(event)
    except Exception:
        logger.exception("Failed to process ticket event; Dapr will retry delivery")
        return {"status": "RETRY"}

    return {"status": "SUCCESS"}
