from contextlib import contextmanager
from typing import Iterator

from opentelemetry import trace
from opentelemetry.trace import Span

_TRACER_NAME = "helpdesk.api"


def configure_telemetry(connection_string: str | None) -> None:
    """Wires OpenTelemetry to App Insights when a connection string is configured.

    No-ops locally when APPLICATIONINSIGHTS_CONNECTION_STRING isn't set, so
    local dev never needs an App Insights resource just to run the app.
    """
    if not connection_string:
        return

    from azure.monitor.opentelemetry import configure_azure_monitor

    configure_azure_monitor(connection_string=connection_string)


def get_tracer() -> trace.Tracer:
    return trace.get_tracer(_TRACER_NAME)


@contextmanager
def agent_invocation_span(*, agent_name: str, conversation_id: str) -> Iterator[Span]:
    """Custom span around a single agent Responses API call.

    Deliberately uses `start_span` + manual `span.end()` rather than
    `start_as_current_span`: this span wraps a generator (stream_chat) that
    yields many times across a single call, and Starlette's StreamingResponse
    iterates sync generators via a thread pool — each `next()` can land on a
    different thread. `start_as_current_span` attaches/detaches the span via
    contextvars, which breaks with a "Token was created in a different
    Context" error once attach and detach happen on different threads.
    `start_span` skips the attach/detach dance entirely; the span is still
    recorded and exported normally via `span.end()`, we just don't get
    ambient "current span" propagation to nested calls, which nothing here
    relies on.
    """
    tracer = get_tracer()
    span = tracer.start_span("agent.invoke")
    span.set_attribute("helpdesk.agent_name", agent_name)
    span.set_attribute("helpdesk.conversation_id", conversation_id)
    try:
        yield span
    finally:
        span.end()


def record_token_usage(span: Span, *, input_tokens: int | None, output_tokens: int | None) -> None:
    if input_tokens is not None:
        span.set_attribute("gen_ai.usage.input_tokens", input_tokens)
    if output_tokens is not None:
        span.set_attribute("gen_ai.usage.output_tokens", output_tokens)
