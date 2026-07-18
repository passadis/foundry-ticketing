import { useCallback, useRef, useState } from "react";
import { streamChat } from "../api/client";
import type { ChatMessage } from "../types";

function updateMessage(
  setMessages: React.Dispatch<React.SetStateAction<ChatMessage[]>>,
  id: string,
  updater: (message: ChatMessage) => ChatMessage,
) {
  setMessages((prev) => prev.map((m) => (m.id === id ? updater(m) : m)));
}

export function useChat() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [isStreaming, setIsStreaming] = useState(false);
  const abortRef = useRef<AbortController | null>(null);

  const sendMessage = useCallback(
    async (text: string) => {
      const trimmed = text.trim();
      if (!trimmed || isStreaming) return;

      const userMessage: ChatMessage = {
        id: crypto.randomUUID(),
        role: "user",
        text: trimmed,
        toolCalls: [],
        citations: [],
        pending: false,
      };
      const assistantId = crypto.randomUUID();
      const assistantMessage: ChatMessage = {
        id: assistantId,
        role: "assistant",
        text: "",
        toolCalls: [],
        citations: [],
        pending: true,
      };

      setMessages((prev) => [...prev, userMessage, assistantMessage]);
      setIsStreaming(true);

      const controller = new AbortController();
      abortRef.current = controller;

      try {
        await streamChat(
          trimmed,
          conversationId,
          (event) => {
            switch (event.event) {
              case "conversation":
                setConversationId(event.data.conversation_id);
                break;
              case "delta":
                updateMessage(setMessages, assistantId, (m) => ({ ...m, text: m.text + event.data.text }));
                break;
              case "tool_call":
                updateMessage(setMessages, assistantId, (m) => ({
                  ...m,
                  toolCalls: [...m.toolCalls, { name: event.data.name }],
                }));
                break;
              case "citation":
                updateMessage(setMessages, assistantId, (m) =>
                  m.citations.some((c) => c.filename === event.data.filename)
                    ? m
                    : { ...m, citations: [...m.citations, { filename: event.data.filename }] },
                );
                break;
              case "error":
                updateMessage(setMessages, assistantId, (m) => ({
                  ...m,
                  error: event.data.message,
                  pending: false,
                }));
                break;
              case "done":
                updateMessage(setMessages, assistantId, (m) => ({ ...m, pending: false }));
                break;
            }
          },
          controller.signal,
        );
      } catch {
        updateMessage(setMessages, assistantId, (m) => ({
          ...m,
          error: "Connection lost. Please try again.",
          pending: false,
        }));
      } finally {
        setIsStreaming(false);
      }
    },
    [conversationId, isStreaming],
  );

  const reset = useCallback(() => {
    abortRef.current?.abort();
    setMessages([]);
    setConversationId(null);
    setIsStreaming(false);
  }, []);

  return { messages, conversationId, isStreaming, sendMessage, reset };
}
