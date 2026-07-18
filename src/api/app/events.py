import json
import logging

import httpx
from azure.identity import DefaultAzureCredential
from azure.servicebus import ServiceBusClient, ServiceBusMessage

from app.config import Settings, get_settings

logger = logging.getLogger(__name__)

_DAPR_PUBLISH_TIMEOUT_SECONDS = 2.0


def publish_ticket_event(event: dict, *, settings: Settings | None = None) -> None:
    """Publishes a ticket lifecycle event to the ticket-events topic.

    Tries the Dapr sidecar first (the real path once this runs in ACA with
    Dapr enabled). Falls back to a direct Service Bus SDK publish for local
    dev, where there's no sidecar. If neither is reachable, logs and
    continues — a missed event only delays the ticket-worker's write, it
    doesn't fail the chat response, since ticket creation is already
    confirmed to the user via the deterministic ticket_id.
    """
    settings = settings or get_settings()

    if _publish_via_dapr(event, settings):
        return
    if _publish_via_servicebus_sdk(event, settings):
        return

    logger.warning(
        "Could not publish ticket event via Dapr or Service Bus SDK; ticket-worker will not see it",
        extra={"extra_fields": {"ticket_id": event.get("ticket_id")}},
    )


def _publish_via_dapr(event: dict, settings: Settings) -> bool:
    url = (
        f"http://localhost:{settings.dapr_http_port}"
        f"/v1.0/publish/{settings.pubsub_component_name}/{settings.servicebus_topic_name}"
    )
    try:
        response = httpx.post(url, json=event, timeout=_DAPR_PUBLISH_TIMEOUT_SECONDS)
        response.raise_for_status()
        return True
    except httpx.HTTPError:
        return False


def _publish_via_servicebus_sdk(event: dict, settings: Settings) -> bool:
    if not settings.servicebus_namespace_fqdn:
        return False
    try:
        credential = DefaultAzureCredential(managed_identity_client_id=settings.azure_client_id)
        with ServiceBusClient(settings.servicebus_namespace_fqdn, credential) as client:
            with client.get_topic_sender(settings.servicebus_topic_name) as sender:
                sender.send_messages(ServiceBusMessage(json.dumps(event)))
        return True
    except Exception:
        logger.exception("Direct Service Bus publish failed")
        return False
