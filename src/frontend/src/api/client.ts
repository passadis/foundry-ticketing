import type { ChatSseEvent, Ticket } from "../types";

function parseSseFrame(frame: string): ChatSseEvent | null {
  const lines = frame.split("\n");
  const eventLine = lines.find((l) => l.startsWith("event: "));
  const dataLine = lines.find((l) => l.startsWith("data: "));
  if (!eventLine || !dataLine) return null;

  const event = eventLine.slice("event: ".length);
  const data = JSON.parse(dataLine.slice("data: ".length));
  return { event, data } as ChatSseEvent;
}

export async function streamChat(
  message: string,
  conversationId: string | null,
  onEvent: (event: ChatSseEvent) => void,
  signal?: AbortSignal,
): Promise<void> {
  const response = await fetch("/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, conversation_id: conversationId }),
    signal,
  });

  if (!response.ok || !response.body) {
    throw new Error(`Chat request failed: ${response.status}`);
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const frames = buffer.split("\n\n");
    buffer = frames.pop() ?? "";

    for (const frame of frames) {
      if (!frame.trim()) continue;
      const parsed = parseSseFrame(frame);
      if (parsed) onEvent(parsed);
    }
  }
}

export async function fetchTicketsForConversation(conversationId: string): Promise<Ticket[]> {
  const response = await fetch(`/tickets?conversation_id=${encodeURIComponent(conversationId)}`);
  if (!response.ok) throw new Error(`Failed to load tickets: ${response.status}`);
  return response.json();
}
