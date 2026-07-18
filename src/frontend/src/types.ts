export type ChatRole = "user" | "assistant";

export interface ToolCallInfo {
  name: string;
}

export interface CitationInfo {
  filename: string | null;
}

export interface ChatMessage {
  id: string;
  role: ChatRole;
  text: string;
  toolCalls: ToolCallInfo[];
  citations: CitationInfo[];
  pending: boolean;
  error?: string;
}

export type TicketStatus = "New" | "In Progress" | "Resolved";
export type TicketUrgency = "low" | "medium" | "high";

export interface Ticket {
  ticket_id: string;
  subject: string;
  description: string;
  category: string;
  urgency: TicketUrgency;
  requester_email: string | null;
  status: TicketStatus;
  conversation_id: string;
  created_at: string;
  updated_at: string;
}

export type ChatSseEvent =
  | { event: "conversation"; data: { conversation_id: string } }
  | { event: "delta"; data: { text: string } }
  | { event: "tool_call"; data: { name: string } }
  | { event: "citation"; data: { filename: string | null } }
  | { event: "error"; data: { message: string } }
  | { event: "done"; data: Record<string, never> };
