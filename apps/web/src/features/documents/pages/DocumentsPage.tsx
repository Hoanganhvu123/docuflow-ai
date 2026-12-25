import { useRef, useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { FileText, Loader2, Trash2, Upload } from "lucide-react";
import { Button, Card, EmptyState, RiskMeter, StatusPill } from "@docuflow-ai/ui";
import type { DocumentItem } from "@docuflow-ai/shared-schemas";
import { apiFileUrl, apiRequest } from "../../../lib/api/client";
import { useAppStore } from "../../../stores/useAppStore";

export function DocumentsPage() {
  const qc = useQueryClient();
  const flash = useAppStore((s) => s.flash);
  const setError = useAppStore((s) => s.setError);
  const fileRef = useRef<HTMLInputElement | null>(null);
  const [uploading, setUploading] = useState(false);

  const { data: docs = [], isLoading } = useQuery({
    queryKey: ["documents"],
    queryFn: () => apiRequest<DocumentItem[]>("/documents"),
  });

  const handleUpload = async (file: File | undefined) => {
    if (!file) return;
    setUploading(true);
    try {
      const fd = new FormData();
      fd.append("file", file);
      await apiRequest<DocumentItem>("/documents/upload", { method: "POST", body: fd });
      await qc.invalidateQueries({ queryKey: ["documents"] });
      void qc.invalidateQueries({ queryKey: ["health"] });
      flash(`Uploaded & analyzed "${file.name}"`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setUploading(false);
      if (fileRef.current) fileRef.current.value = "";
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await apiRequest(`/documents/${encodeURIComponent(id)}`, { method: "DELETE" });
      await qc.invalidateQueries({ queryKey: ["documents"] });
      void qc.invalidateQueries({ queryKey: ["health"] });
      flash("Document deleted");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Delete failed");
    }
  };

  return (
    <div className="space-y-5">
      <Card className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="text-sm font-semibold">Contract Repository &amp; Storage Vault</h2>
          <p className="text-xs text-[#6B7280]">
            Every upload persists to PyForge Storage (<code className="bg-[#F3F4F6] px-1 rounded">df-documents</code>) and auto-runs Python Edge risk scanning.
          </p>
        </div>
        <div>
          <input
            ref={fileRef}
            type="file"
            accept=".md,.txt,.json"
            className="hidden"
            onChange={(e) => void handleUpload(e.target.files?.[0])}
          />
          <Button onClick={() => fileRef.current?.click()} disabled={uploading}>
            {uploading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Upload className="h-4 w-4" />}
            Upload Contract
          </Button>
        </div>
      </Card>

      {isLoading ? (
        <div className="text-sm text-[#6B7280] py-12 text-center">Loading documents...</div>
      ) : docs.length === 0 ? (
        <EmptyState
          title="No contracts yet"
          description="Upload a .md or .txt contract to store it in PyForge and analyze clauses."
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {docs.map((doc) => (
            <Card key={doc.id} className="flex flex-col justify-between gap-4">
              <div className="space-y-3 min-w-0">
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-center gap-2 min-w-0">
                    <FileText className="h-4 w-4 text-[#DC2626] shrink-0" />
                    <Link
                      to={`/documents/${doc.id}`}
                      className="truncate text-sm font-semibold text-[#111827] hover:text-[#DC2626]"
                    >
                      {doc.title}
                    </Link>
                  </div>
                  <StatusPill status={doc.status} />
                </div>
                <div className="text-xs text-[#6B7280] truncate">
                  {doc.doc_type} · {doc.counterparty}
                </div>
                <RiskMeter score={doc.risk_score} level={doc.risk_level} />
              </div>

              <div className="flex items-center justify-between pt-3 border-t border-[#F3F4F6] text-xs">
                <div className="flex gap-3">
                  <Link to={`/documents/${doc.id}`} className="font-medium text-[#111827] hover:text-[#DC2626]">
                    Inspect Clauses
                  </Link>
                  {doc.storage_key && (
                    <a
                      href={apiFileUrl(doc.storage_key)}
                      target="_blank"
                      rel="noreferrer"
                      className="text-[#6B7280] hover:underline"
                    >
                      Raw File
                    </a>
                  )}
                </div>
                <button
                  type="button"
                  onClick={() => void handleDelete(doc.id)}
                  className="text-[#6B7280] hover:text-red-600"
                  aria-label="Delete document"
                >
                  <Trash2 className="h-3.5 w-3.5" />
                </button>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
