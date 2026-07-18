import { useEffect, useState } from "react";
import { fetchTicketsForConversation } from "../api/client";
import type { Ticket } from "../types";

const POLL_INTERVAL_MS = 5000;

export function useTickets(conversationId: string | null) {
  const [tickets, setTickets] = useState<Ticket[]>([]);

  useEffect(() => {
    if (!conversationId) {
      setTickets([]);
      return;
    }

    let cancelled = false;

    const load = async () => {
      try {
        const result = await fetchTicketsForConversation(conversationId);
        if (!cancelled) setTickets(result);
      } catch {
        // Transient fetch failures shouldn't clear an already-loaded list;
        // the next poll will retry.
      }
    };

    load();
    const interval = setInterval(load, POLL_INTERVAL_MS);

    return () => {
      cancelled = true;
      clearInterval(interval);
    };
  }, [conversationId]);

  return tickets;
}
