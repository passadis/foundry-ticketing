import { Inbox } from "lucide-react";
import type { Ticket } from "../types";
import { TicketCard } from "./TicketCard";

export function TicketPanel({ tickets }: { tickets: Ticket[] }) {
  return (
    <aside className="flex h-full w-80 flex-none flex-col border-l border-slate-200 bg-white">
      <div className="border-b border-slate-200 px-5 py-4">
        <h2 className="text-sm font-semibold text-slate-800">My Tickets</h2>
        <p className="text-xs text-slate-500">Created during this conversation</p>
      </div>

      <div className="flex-1 overflow-y-auto p-4">
        {tickets.length === 0 ? (
          <div className="flex h-full flex-col items-center justify-center gap-2 px-4 text-center">
            <Inbox className="h-8 w-8 text-slate-300" />
            <p className="text-xs text-slate-400">
              No tickets yet. If your issue needs a human, one will show up here automatically.
            </p>
          </div>
        ) : (
          <div className="flex flex-col gap-3">
            {tickets.map((ticket) => (
              <TicketCard key={ticket.ticket_id} ticket={ticket} />
            ))}
          </div>
        )}
      </div>
    </aside>
  );
}
