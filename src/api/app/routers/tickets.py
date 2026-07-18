from fastapi import APIRouter, Depends, HTTPException, Query

from app.models import Ticket
from app.ticket_store import TicketStore, get_ticket_store

router = APIRouter()


@router.get("/tickets", response_model=list[Ticket])
def list_tickets(
    conversation_id: str = Query(..., description="Return tickets created within this chat conversation."),
    store: TicketStore = Depends(get_ticket_store),
) -> list[Ticket]:
    return store.list_for_conversation(conversation_id)


@router.get("/tickets/{ticket_id}", response_model=Ticket)
def get_ticket(ticket_id: str, store: TicketStore = Depends(get_ticket_store)) -> Ticket:
    ticket = store.get_by_id(ticket_id)
    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found. If it was just created, it may take a few seconds to appear.",
        )
    return ticket
