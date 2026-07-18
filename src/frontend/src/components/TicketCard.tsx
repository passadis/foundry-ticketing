import type { Ticket, TicketStatus, TicketUrgency } from "../types";

const STATUS_STYLES: Record<TicketStatus, string> = {
  New: "bg-amber-100 text-amber-700",
  "In Progress": "bg-blue-100 text-blue-700",
  Resolved: "bg-emerald-100 text-emerald-700",
};

const URGENCY_STYLES: Record<TicketUrgency, string> = {
  high: "text-red-600",
  medium: "text-amber-600",
  low: "text-slate-500",
};

function relativeTime(iso: string): string {
  const diffMs = Date.now() - new Date(iso).getTime();
  const minutes = Math.round(diffMs / 60000);
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.round(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  return `${Math.round(hours / 24)}d ago`;
}

export function TicketCard({ ticket }: { ticket: Ticket }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-3.5">
      <div className="flex items-start justify-between gap-2">
        <p className="text-sm font-medium leading-snug text-slate-800">{ticket.subject}</p>
        <span className={`flex-none rounded-full px-2 py-0.5 text-xs font-medium ${STATUS_STYLES[ticket.status]}`}>
          {ticket.status}
        </span>
      </div>
      <div className="mt-2 flex items-center gap-2 text-xs text-slate-400">
        <span className="font-mono">#{ticket.ticket_id.slice(0, 8)}</span>
        <span>&middot;</span>
        <span className={URGENCY_STYLES[ticket.urgency]}>{ticket.urgency} urgency</span>
        <span>&middot;</span>
        <span>{relativeTime(ticket.updated_at)}</span>
      </div>
    </div>
  );
}
