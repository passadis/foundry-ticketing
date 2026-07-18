"""Local function tools exposed to the helpdesk agent.

Kept free of any azure-ai-projects import so the tool contract (schemas +
execution logic) can be unit tested without a live SDK/credential.
"""

from typing import Any

from app.events import publish_ticket_event
from app.models import TicketStatus, TicketUrgency
from app.ticket_store import TicketStore, compute_ticket_id, now_iso

CREATE_TICKET_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "subject": {
            "type": "string",
            "description": "Short summary of the issue, e.g. 'VPN drops every hour on home Wi-Fi'.",
        },
        "description": {
            "type": "string",
            "description": "Full detail of the issue as reported by the employee, including any troubleshooting already tried.",
        },
        "category": {
            "type": "string",
            "enum": [
                "vpn",
                "mfa-identity",
                "software",
                "shared-drive-access",
                "hardware",
                "onboarding",
                "password",
                "remote-work",
                "printer",
                "email",
                "other",
            ],
            "description": "Best-matching category for routing.",
        },
        "urgency": {
            "type": "string",
            "enum": ["low", "medium", "high"],
            "description": "high = employee fully blocked from working; medium = degraded but functional; low = everything else.",
        },
        "requester_email": {
            "type": ["string", "null"],
            "description": "Employee's contoso.com email if known from the conversation, otherwise null.",
        },
    },
    # strict mode requires every property to be listed here; optional-in-spirit
    # fields (like requester_email) are modeled as nullable instead of omitted.
    "required": ["subject", "description", "category", "urgency", "requester_email"],
    "additionalProperties": False,
}

GET_TICKET_STATUS_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "ticket_id": {
            "type": "string",
            "description": "The ticket ID previously returned by create_ticket.",
        },
    },
    "required": ["ticket_id"],
    "additionalProperties": False,
}


def create_ticket(
    *,
    conversation_id: str,
    subject: str,
    description: str,
    category: str,
    urgency: str,
    requester_email: str | None = None,
) -> dict[str, Any]:
    if not subject.strip() or not description.strip():
        raise ValueError("subject and description must not be empty")
    if category not in CREATE_TICKET_SCHEMA["properties"]["category"]["enum"]:
        raise ValueError(f"unknown category: {category}")
    TicketUrgency(urgency)  # raises ValueError if not low/medium/high

    ticket_id = compute_ticket_id(conversation_id, subject)
    timestamp = now_iso()

    event = {
        "type": "ticket.created",
        "ticket_id": ticket_id,
        "conversation_id": conversation_id,
        "subject": subject,
        "description": description,
        "category": category,
        "urgency": urgency,
        "requester_email": requester_email,
        "status": TicketStatus.NEW.value,
        "created_at": timestamp,
        "updated_at": timestamp,
    }
    publish_ticket_event(event)

    return {"ticket_id": ticket_id, "status": TicketStatus.NEW.value}


def get_ticket_status(*, conversation_id: str, ticket_id: str) -> dict[str, Any]:
    ticket = TicketStore().get(ticket_id, conversation_id)
    if ticket is None:
        return {
            "found": False,
            "message": (
                "No ticket found with that ID yet. If it was just created, "
                "the status may not be visible for a few seconds while it's processed."
            ),
        }
    return {
        "found": True,
        "ticket_id": ticket.ticket_id,
        "status": ticket.status.value,
        "updated_at": ticket.updated_at.isoformat(),
    }


def build_function_tools() -> list:
    """Constructs the real azure-ai-projects FunctionTool objects from the
    schemas above. Only used by scripts/seed_knowledge.py at agent-creation
    time — kept out of the module-level imports so importing this file for
    unit tests never requires azure-ai-projects to be installed/configured.
    """
    from azure.ai.projects.models import FunctionTool

    return [
        FunctionTool(
            name="create_ticket",
            description=(
                "Create an IT support ticket when the employee's issue cannot be resolved from the "
                "knowledge base, or when the knowledge base explicitly says the situation requires a "
                "ticket (e.g. Restricted-data access, lost devices, identity verification, urgent issues)."
            ),
            parameters=CREATE_TICKET_SCHEMA,
            strict=True,
        ),
        FunctionTool(
            name="get_ticket_status",
            description="Look up the current status of a previously created ticket by its ticket_id.",
            parameters=GET_TICKET_STATUS_SCHEMA,
            strict=True,
        ),
    ]
