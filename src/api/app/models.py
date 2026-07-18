from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    conversation_id: str | None = Field(
        default=None,
        description="Omit to start a new conversation; pass a previously-returned conversation_id to continue one.",
    )


class TicketStatus(StrEnum):
    NEW = "New"
    IN_PROGRESS = "In Progress"
    RESOLVED = "Resolved"


class TicketUrgency(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Ticket(BaseModel):
    ticket_id: str
    subject: str
    description: str
    category: str
    urgency: TicketUrgency
    requester_email: str | None = None
    status: TicketStatus
    conversation_id: str
    created_at: datetime
    updated_at: datetime


class TicketCreateResult(BaseModel):
    ticket_id: str
    status: TicketStatus


class HealthResponse(BaseModel):
    status: str = "ok"
