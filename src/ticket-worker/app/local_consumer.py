"""Local-dev stand-in for the Dapr sidecar: reads directly from the
ticket-worker subscription on ticket-events via the Service Bus SDK,
mirroring how src/api/app/events.py falls back to a direct SDK publish when
no Dapr sidecar is present. Not used in ACA — there, Dapr delivers to the
/events/ticket-created route in app/main.py instead.

Run with: python -m app.local_consumer
"""

import json
import logging

from azure.identity import DefaultAzureCredential
from azure.servicebus import ServiceBusClient

from app.config import get_settings
from app.handler import process_ticket_event
from app.logging_config import configure_logging

logger = logging.getLogger(__name__)


def main() -> None:
    settings = get_settings()
    configure_logging(settings.log_level)

    if not settings.servicebus_namespace_fqdn:
        raise SystemExit("SERVICEBUS_NAMESPACE_FQDN is not set")

    credential = DefaultAzureCredential(managed_identity_client_id=settings.azure_client_id)
    logger.info(
        "Starting local consumer",
        extra={
            "extra_fields": {
                "topic": settings.servicebus_topic_name,
                "subscription": settings.servicebus_subscription_name,
            }
        },
    )

    with ServiceBusClient(settings.servicebus_namespace_fqdn, credential) as client:
        with client.get_subscription_receiver(
            topic_name=settings.servicebus_topic_name,
            subscription_name=settings.servicebus_subscription_name,
        ) as receiver:
            for message in receiver:
                try:
                    body = b"".join(message.body).decode("utf-8")
                    event = json.loads(body)
                    process_ticket_event(event)
                    receiver.complete_message(message)
                except Exception:
                    logger.exception("Failed to process message; abandoning for redelivery")
                    receiver.abandon_message(message)


if __name__ == "__main__":
    main()
