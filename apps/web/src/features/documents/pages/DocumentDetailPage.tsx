import { FormEvent, useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";
import { ArrowLeft, MessageSquarePlus } from "lucide-react";
import { Badge, Button, Card, Input, RiskMeter, StatusPill } from "@docuflow-ai/ui";
import type { ClauseItem, DocumentItem, ReviewComment } from "@docuflow-ai/shared-schemas";
import { apiRequest } from "../../../lib/api/client";
import { useAppStore } from "../../../stores/useAppStore";

interface DocumentDetail extends DocumentItem {
  clauses: ClauseItem[];
  comments: ReviewComment[];
}

export function DocumentDetailPage() {
  const { id } = useParams();
  const qc = useQueryClient();
  const flash = useAppStore((s) => s.flash);
  const session = useAppStore((s) => s.session);
  const [commentBody, setCommentBody] = useState("");

  const { data: doc, isLoading } = useQuery({
    queryKey: ["document", id],
    queryFn: () => apiRequest<DocumentDetail>(`/documents/${id}`),
    enabled: Boolean(id),
  });

  const handleAddComment = async (e: FormEvent) => {
    e.preventDefault();
    if (!id || !commentBody.trim()) return;
    await apiRequest(`/documents/${id}/comments`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        author: session?.user.profile?.name || "Legal Counsel",
        body: commentBody.trim(),
      }),
    });
    setCommentBody("");
    await qc.invalidateQueries({ queryKey: ["document", id] });
    flash("Review comment saved to PyForge DB");
  };

  if (isLoading || !doc) {
    return <div className="py-12 text-center text-sm text-[#6B7280]">Loading contract detail...</div>;
  }

  return (
    <div className="space-y-5">
      <div className="flex items-center gap-2 text-xs text-[#6B7280]">
        <Link to="/documents" className="inline-flex items-center gap-1 hover:text-[#111827]">
          <ArrowLeft className="h-3.5 w-3.5" /> Back to Documents
        </Link>
      </div>

      <Card className="space-y-3">
        <div className="flex flex-wrap items-start justify-between gap-2">
          <div>
            <h2 className="text-lg font-semibold">{doc.title}</h2>
            <p className="text-xs text-[#6B7280]">
              {doc.doc_type} · {doc.counterparty}
            </p>
          </div>
          <StatusPill status={doc.status} />
        </div>
        <RiskMeter score={doc.risk_score} level={doc.risk_level} />
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Card>
          <h3 className="text-sm font-semibold mb-3">
            Extracted Risk Clauses ({doc.clauses.length})
          </h3>
          <div className="space-y-3">
            {doc.clauses.length === 0 ? (
              <p className="text-xs text-[#6B7280]">No risky clauses flagged.</p>
            ) : (
              doc.clauses.map((c) => (
                <div key={c.id} className="rounded-lg border border-[#E5E7EB] bg-[#FAFAFA] p-3 space-y-1.5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-semibold">{c.clause_type}</span>
                    <Badge tone={c.severity === "critical" || c.severity === "high" ? "danger" : "warning"}>
                      {c.severity}
                    </Badge>
                  </div>
                  <p className="text-[11px] text-[#4B5563] italic">&ldquo;{c.excerpt}&rdquo;</p>
                  <p className="text-xs text-[#111827]">{c.recommendation}</p>
                </div>
              ))
            )}
          </div>
        </Card>

        <Card className="space-y-4">
          <h3 className="text-sm font-semibold">Legal Review Comments ({doc.comments.length})</h3>
          <form onSubmit={(e) => void handleAddComment(e)} className="flex gap-2">
            <Input
              value={commentBody}
              onChange={(e) => setCommentBody(e.target.value)}
              placeholder="Add counsel redline note..."
            />
            <Button type="submit">
              <MessageSquarePlus className="h-4 w-4" /> Post
            </Button>
          </form>
          <div className="divide-y divide-[#F3F4F6]">
            {doc.comments.map((cm) => (
              <div key={cm.id} className="py-2.5 text-xs">
                <div className="font-semibold text-[#111827]">{cm.author}</div>
                <p className="text-[#4B5563] mt-0.5">{cm.body}</p>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </div>
  );
}
