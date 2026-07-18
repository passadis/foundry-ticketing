import logging

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.agent_service import AgentService, get_agent_service
from app.models import ChatRequest
from app.sse import format_sse

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/chat")
def chat(request: ChatRequest, agent_service: AgentService = Depends(get_agent_service)) -> StreamingResponse:
    conversation_id = request.conversation_id or agent_service.start_conversation()

    def event_stream():
        yield format_sse({"event": "conversation", "data": {"conversation_id": conversation_id}})
        try:
            for event in agent_service.stream_chat(message=request.message, conversation_id=conversation_id):
                yield format_sse(event)
        except Exception:
            logger.exception("Chat stream failed", extra={"extra_fields": {"conversation_id": conversation_id}})
            yield format_sse({"event": "error", "data": {"message": "The assistant hit an error. Please try again."}})

    return StreamingResponse(event_stream(), media_type="text/event-stream")
