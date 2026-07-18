from app.agent_service import get_agent_service
from app.main import app


def _parse_sse(body: str) -> list[dict]:
    frames = []
    for block in body.strip().split("\n\n"):
        if not block.strip():
            continue
        lines = block.splitlines()
        event = next(line.removeprefix("event: ") for line in lines if line.startswith("event: "))
        data = next(line.removeprefix("data: ") for line in lines if line.startswith("data: "))
        frames.append({"event": event, "data": data})
    return frames


class FakeAgentService:
    def __init__(self, events, conversation_id="conv-new"):
        self._events = events
        self._conversation_id = conversation_id
        self.stream_chat_calls = []

    def start_conversation(self):
        return self._conversation_id

    def stream_chat(self, *, message, conversation_id):
        self.stream_chat_calls.append({"message": message, "conversation_id": conversation_id})
        yield from self._events


def test_chat_starts_new_conversation_and_streams_events(client):
    fake = FakeAgentService(
        events=[
            {"event": "delta", "data": {"text": "Hello"}},
            {"event": "done", "data": {}},
        ]
    )
    app.dependency_overrides[get_agent_service] = lambda: fake

    try:
        response = client.post("/chat", json={"message": "hi"})
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    frames = _parse_sse(response.text)

    assert frames[0]["event"] == "conversation"
    assert '"conv-new"' in frames[0]["data"]
    assert frames[1] == {"event": "delta", "data": '{"text": "Hello"}'}
    assert frames[-1]["event"] == "done"
    assert fake.stream_chat_calls == [{"message": "hi", "conversation_id": "conv-new"}]


def test_chat_reuses_provided_conversation_id(client):
    fake = FakeAgentService(events=[{"event": "done", "data": {}}])
    app.dependency_overrides[get_agent_service] = lambda: fake

    try:
        response = client.post("/chat", json={"message": "hi again", "conversation_id": "conv-existing"})
    finally:
        app.dependency_overrides.clear()

    frames = _parse_sse(response.text)
    assert '"conv-existing"' in frames[0]["data"]
    assert fake.stream_chat_calls == [{"message": "hi again", "conversation_id": "conv-existing"}]


def test_chat_emits_error_event_on_failure(client):
    class FailingAgentService(FakeAgentService):
        def stream_chat(self, *, message, conversation_id):
            raise RuntimeError("boom")
            yield  # pragma: no cover - makes this a generator

    fake = FailingAgentService(events=[])
    app.dependency_overrides[get_agent_service] = lambda: fake

    try:
        response = client.post("/chat", json={"message": "hi"})
    finally:
        app.dependency_overrides.clear()

    frames = _parse_sse(response.text)
    assert frames[-1]["event"] == "error"
