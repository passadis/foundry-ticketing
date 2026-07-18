import { AlertCircle, Bot, FileText, Search, Ticket as TicketIcon } from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { ChatMessage } from "../types";

function toolLabel(name: string): { label: string; icon: typeof Search } {
  if (name === "file_search") return { label: "Searched knowledge base", icon: Search };
  if (name === "create_ticket") return { label: "Created a ticket", icon: TicketIcon };
  if (name === "get_ticket_status") return { label: "Checked ticket status", icon: TicketIcon };
  return { label: name, icon: Search };
}

export function MessageBubble({ message }: { message: ChatMessage }) {
  const isUser = message.role === "user";

  return (
    <div className={`flex gap-3 ${isUser ? "flex-row-reverse" : ""}`}>
      {!isUser && (
        <div className="flex h-8 w-8 flex-none items-center justify-center rounded-full bg-brand-100 text-brand-700">
          <Bot className="h-4 w-4" />
        </div>
      )}

      <div className={`flex max-w-[75%] flex-col gap-1.5 ${isUser ? "items-end" : "items-start"}`}>
        <div
          className={
            isUser
              ? "rounded-2xl rounded-tr-sm bg-brand-600 px-4 py-2.5 text-white"
              : "rounded-2xl rounded-tl-sm border border-slate-200 bg-white px-4 py-2.5 text-slate-800"
          }
        >
          {message.text ? (
            isUser ? (
              <p className="whitespace-pre-wrap text-sm leading-relaxed">{message.text}</p>
            ) : (
              <div className="text-sm leading-relaxed [&>*:first-child]:mt-0 [&>*:last-child]:mb-0">
                <ReactMarkdown
                  remarkPlugins={[remarkGfm]}
                  components={{
                    p: (props) => <p className="mb-2" {...props} />,
                    ul: (props) => <ul className="mb-2 list-disc space-y-1 pl-5" {...props} />,
                    ol: (props) => <ol className="mb-2 list-decimal space-y-1 pl-5" {...props} />,
                    strong: (props) => <strong className="font-semibold text-slate-900" {...props} />,
                    code: (props) => (
                      <code className="rounded bg-slate-100 px-1 py-0.5 text-xs" {...props} />
                    ),
                    a: (props) => <a className="text-brand-600 underline" {...props} />,
                  }}
                >
                  {message.text}
                </ReactMarkdown>
              </div>
            )
          ) : message.pending ? (
            <span className="flex gap-1 py-1">
              <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-slate-400 [animation-delay:-0.3s]" />
              <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-slate-400 [animation-delay:-0.15s]" />
              <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-slate-400" />
            </span>
          ) : null}
        </div>

        {message.toolCalls.length > 0 && (
          <div className="flex flex-wrap gap-1.5">
            {message.toolCalls.map((tool, i) => {
              const { label, icon: Icon } = toolLabel(tool.name);
              return (
                <span
                  key={`${tool.name}-${i}`}
                  className="inline-flex items-center gap-1 rounded-full bg-slate-100 px-2.5 py-1 text-xs text-slate-600"
                >
                  <Icon className="h-3 w-3" />
                  {label}
                </span>
              );
            })}
          </div>
        )}

        {message.citations.length > 0 && (
          <div className="flex flex-wrap gap-1.5">
            {message.citations.map((citation, i) => (
              <span
                key={`${citation.filename}-${i}`}
                className="inline-flex items-center gap-1 rounded-full bg-brand-50 px-2.5 py-1 text-xs text-brand-700"
              >
                <FileText className="h-3 w-3" />
                {citation.filename ?? "source"}
              </span>
            ))}
          </div>
        )}

        {message.error && (
          <div className="inline-flex items-center gap-1.5 rounded-lg bg-red-50 px-2.5 py-1.5 text-xs text-red-700">
            <AlertCircle className="h-3.5 w-3.5" />
            {message.error}
          </div>
        )}
      </div>
    </div>
  );
}
