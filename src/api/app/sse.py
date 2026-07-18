import json
from typing import Any


def format_sse(event: dict[str, Any]) -> str:
    """Formats a {"event": str, "data": dict} pair as a Server-Sent Events frame."""
    return f"event: {event['event']}\ndata: {json.dumps(event['data'])}\n\n"
