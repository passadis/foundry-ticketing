"""Wraps the Foundry Prompt Agent (Responses API) behind a generator that
yields SSE-shaped events for the /chat endpoint.

See docs/architecture.md "single-agent-with-tools design" for why this is
one agent with two tool types (FileSearchTool + FunctionTool) instead of a
separate orchestrator/knowledge agent pair, and for the function-call loop
shape this file implements.
"""

import json
import logging
from functools import lru_cache
from typing import Any, Callable, Iterator

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

from app.config import Settings, get_settings
from app.telemetry import agent_invocation_span, record_token_usage
from app.tools import create_ticket, get_ticket_status

logger = logging.getLogger(__name__)

_TOOL_DISPATCH: dict[str, Callable[..., dict[str, Any]]] = {
    "create_ticket": create_ticket,
    "get_ticket_status": get_ticket_status,
}


class AgentService:
    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()
        self._project: AIProjectClient | None = None

    @property
    def project(self) -> AIProjectClient:
        if self._project is None:
            credential = DefaultAzureCredential(managed_identity_client_id=self._settings.azure_client_id)
            self._project = AIProjectClient(endpoint=self._settings.project_endpoint, credential=credential)
        return self._project

    def start_conversation(self) -> str:
        conversation = self.project.get_openai_client().conversations.create()
        return conversation.id

    def stream_chat(self, *, message: str, conversation_id: str) -> Iterator[dict[str, Any]]:
        """Yields dicts of shape {"event": str, "data": dict}, terminated by
        a final {"event": "done", "data": {}}.
        """
        openai = self.project.get_openai_client()
        agent_reference = {"name": self._settings.agent_name, "type": "agent_reference"}

        with agent_invocation_span(
            agent_name=self._settings.agent_name, conversation_id=conversation_id
        ) as span:
            pending_input: str | list[Any] = message
            tool_calls_seen: list[str] = []

            while True:
                stream = openai.responses.create(
                    input=pending_input,
                    conversation=conversation_id,
                    stream=True,
                    extra_body={"agent_reference": agent_reference},
                )

                function_outputs: list[Any] = []

                for chunk in stream:
                    if chunk.type == "response.output_text.delta":
                        yield {"event": "delta", "data": {"text": chunk.delta}}

                    elif chunk.type == "response.output_item.done":
                        item = chunk.item

                        if item.type == "function_call":
                            tool_calls_seen.append(item.name)
                            span.set_attribute("helpdesk.tool_calls", tuple(tool_calls_seen))
                            yield {"event": "tool_call", "data": {"name": item.name}}
                            output = self._execute_tool(item.name, item.arguments, conversation_id)
                            function_outputs.append(
                                {
                                    "type": "function_call_output",
                                    "call_id": item.call_id,
                                    "output": json.dumps(output),
                                }
                            )

                        elif item.type == "file_search_call":
                            tool_calls_seen.append("file_search")
                            span.set_attribute("helpdesk.tool_calls", tuple(tool_calls_seen))
                            yield {"event": "tool_call", "data": {"name": "file_search"}}

                        elif item.type == "message":
                            for block in item.content:
                                if getattr(block, "type", None) != "output_text":
                                    continue
                                for annotation in getattr(block, "annotations", None) or []:
                                    if getattr(annotation, "type", None) == "file_citation":
                                        yield {
                                            "event": "citation",
                                            "data": {"filename": getattr(annotation, "filename", None)},
                                        }

                    elif chunk.type == "response.completed":
                        usage = getattr(chunk.response, "usage", None)
                        if usage is not None:
                            record_token_usage(
                                span,
                                input_tokens=getattr(usage, "input_tokens", None),
                                output_tokens=getattr(usage, "output_tokens", None),
                            )

                if function_outputs:
                    pending_input = function_outputs
                    continue  # submit tool outputs and let the agent continue

                break

        yield {"event": "done", "data": {}}

    def _execute_tool(self, name: str, arguments_json: str, conversation_id: str) -> dict[str, Any]:
        handler = _TOOL_DISPATCH.get(name)
        if handler is None:
            return {"error": f"unknown tool: {name}"}
        try:
            args = json.loads(arguments_json)
            return handler(conversation_id=conversation_id, **args)
        except Exception as exc:  # tool args/execution errors are untrusted input, not a 500
            logger.warning("Tool execution failed", extra={"extra_fields": {"tool": name, "error": str(exc)}})
            return {"error": str(exc)}


@lru_cache
def get_agent_service() -> AgentService:
    return AgentService()
