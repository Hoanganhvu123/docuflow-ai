import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Bot, Loader2, Send } from "lucide-react";
import { Button, Card, Input } from "@docuflow-ai/ui";
import type { AIChatReply, AIModel, DocumentItem } from "@docuflow-ai/shared-schemas";
import { apiRequest } from "../../../lib/api/client";
import { useAppStore } from "../../../stores/useAppStore";

interface Turn {
  role: "user" | "assistant";
  content: string;
  meta?: string;
}

export function CopilotPage() {
  const setError = useAppStore((s) => s.setError);
  const { data: docs = [] } = useQuery({
    queryKey: ["documents"],
    queryFn: () => apiRequest<DocumentItem[]>("/documents"),
  });
  const { data: modelsData } = useQuery({
    queryKey: ["ai-models"],
    queryFn: () => apiRequest<{ models: AIModel[] }>("/copilot/models"),
  });
  const models = modelsData?.models ?? [];

  const [docId, setDocId] = useState("");
  const [model, setModel] = useState("google/gemini-2.5-flash");
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [turns, setTurns] = useState<Turn[]>([
    {
      role: "assistant",
      content:
        "Connected live to PyForge AI Model Gateway. Choose a contract context above and ask about liability caps, renewal traps, or redline suggestions.",
    },
  ]);

  const send = async (promptText?: string) => {
    const content = (promptText ?? input).trim();
    if (!content || busy) return;
    const nextTurns: Turn[] = [...turns, { role: "user", content }];
    setTurns(nextTurns);
    setInput("");
    setBusy(true);
    try {
      const reply = await apiRequest<AIChatReply>("/copilot/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          model,
          document_id: docId || docs[0]?.id || null,
          messages: nextTurns.slice(-8).map((t) => ({ role: t.role, content: t.content })),
        }),
      });
      setTurns((prev) => [
        ...prev,
        {
          role: "assistant",
          content: reply.text,
          meta: `${reply.model} · ${reply.latencyMs}ms${reply.usage?.totalTokens ? ` · ${reply.usage.totalTokens} tok` : ""}`,
        },
      ]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "AI Gateway error");
    } finally {
      setBusy(false);
    }
  };

  return (
    <Card className="flex flex-col h-[calc(100vh-9.5rem)] min-h-[460px] p-0 overflow-hidden">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#E5E7EB] p-4">
        <div className="flex items-center gap-2">
          <Bot className="h-4 w-4 text-[#DC2626]" />
          <h2 className="text-sm font-semibold">Grounded Legal AI Copilot</h2>
        </div>
        <div className="flex flex-wrap gap-2">
          <select
            value={docId || docs[0]?.id || ""}
            onChange={(e) => setDocId(e.target.value)}
            className="rounded-lg border border-[#E5E7EB] bg-[#FAFAFA] px-2.5 py-1.5 text-xs max-w-[200px]"
          >
            {docs.map((d) => (
              <option key={d.id} value={d.id}>
                {d.title}
              </option>
            ))}
          </select>
          <select
            value={model}
            onChange={(e) => setModel(e.target.value)}
            className="rounded-lg border border-[#E5E7EB] bg-[#FAFAFA] px-2.5 py-1.5 text-xs"
          >
            {models.length === 0 ? (
              <option value="google/gemini-2.5-flash">google/gemini-2.5-flash</option>
            ) : (
              models.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.id}
                </option>
              ))
            )}
          </select>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {turns.map((t, i) => (
          <div key={i} className={`flex ${t.role === "user" ? "justify-end" : "justify-start"}`}>
            <div
              className={`max-w-[85%] rounded-xl px-4 py-3 text-sm whitespace-pre-wrap ${
                t.role === "user"
                  ? "bg-[#111827] text-white"
                  : "border border-[#E5E7EB] bg-[#FAFAFA] text-[#111827]"
              }`}
            >
              <div>{t.content}</div>
              {t.meta && <div className="mt-1.5 text-[11px] text-[#6B7280]">{t.meta}</div>}
            </div>
          </div>
        ))}
        {busy && (
          <div className="flex items-center gap-2 text-xs text-[#6B7280]">
            <Loader2 className="h-3.5 w-3.5 animate-spin" /> Querying PyForge AI Gateway...
          </div>
        )}
      </div>

      <div className="border-t border-[#E5E7EB] p-4 space-y-2">
        <div className="flex flex-wrap gap-1.5">
          {[
            "Summarize the top liability risk in this contract",
            "Suggest a redline for auto-renewal",
          ].map((q) => (
            <button
              key={q}
              type="button"
              onClick={() => void send(q)}
              className="rounded-full border border-[#E5E7EB] bg-[#FAFAFA] px-3 py-1 text-[11px] text-[#4B5563] hover:bg-[#F3F4F6]"
            >
              {q}
            </button>
          ))}
        </div>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            void send();
          }}
          className="flex gap-2"
        >
          <Input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask a grounded contract question..."
          />
          <Button type="submit" disabled={busy}>
            <Send className="h-4 w-4" /> Send
          </Button>
        </form>
      </div>
    </Card>
  );
}
