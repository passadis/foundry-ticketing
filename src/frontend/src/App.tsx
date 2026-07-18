import { ChatPanel } from "./components/ChatPanel";
import { Header } from "./components/Header";
import { TicketPanel } from "./components/TicketPanel";
import { useChat } from "./hooks/useChat";
import { useTickets } from "./hooks/useTickets";

export default function App() {
  const { messages, conversationId, isStreaming, sendMessage, reset } = useChat();
  const tickets = useTickets(conversationId);

  return (
    <div className="flex h-screen flex-col bg-slate-50">
      <Header showReset={messages.length > 0} onReset={reset} />
      <div className="flex min-h-0 flex-1">
        <main className="min-w-0 flex-1">
          <ChatPanel messages={messages} isStreaming={isStreaming} onSend={sendMessage} />
        </main>
        <TicketPanel tickets={tickets} />
      </div>
    </div>
  );
}
