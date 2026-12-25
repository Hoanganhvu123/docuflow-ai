import { useState } from "react";
import { Loader2, ShieldAlert } from "lucide-react";
import { Badge, Button, Card, RiskMeter } from "@docuflow-ai/ui";
import type { AnalyzeResult } from "@docuflow-ai/shared-schemas";
import { apiRequest } from "../../../lib/api/client";
import { useAppStore } from "../../../stores/useAppStore";

const SAMPLE_RISKY_DRAFT = `Master Services Agreement
Vendor accepts unlimited liability for any outage.
This agreement will automatically renew each year.
Client grants irrevocable transfer of all intellectual property created as work made for hire.`;

export function AnalyzerPage() {
  const setError = useAppStore((s) => s.setError);
  const [text, setText] = useState(SAMPLE_RISKY_DRAFT);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<AnalyzeResult | null>(null);

  const handleScan = async () => {
    setBusy(true);
    try {
      const res = await apiRequest<AnalyzeResult>("/analyzer/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text, title: "Interactive Draft" }),
      });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Risk scan failed");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
      <Card className="space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold">Python Edge Risk Scanner</h2>
          <Badge tone="neutral">POST /functions/docuflow-risk-analyzer</Badge>
        </div>
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          rows={11}
          className="w-full rounded-lg border border-[#E5E7EB] bg-[#FAFAFA] p-3 text-sm font-mono focus:border-[#111827] focus:bg-white focus:outline-none"
        />
        <Button variant="accent" onClick={() => void handleScan()} disabled={busy}>
          {busy ? <Loader2 className="h-4 w-4 animate-spin" /> : <ShieldAlert className="h-4 w-4" />}
          Run Python Edge Function
        </Button>
      </Card>

      <Card className="space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold">Scan Report</h3>
          {result && (
            <Badge tone="success">
              runtime: {result.runtime || "python"} · {result.durationMs}ms
            </Badge>
          )}
        </div>
        {!result ? (
          <p className="text-xs text-[#6B7280]">
            Click <strong>Run Python Edge Function</strong> to invoke PyForge&apos;s isolated Python runner live.
          </p>
        ) : (
          <div className="space-y-4">
            <RiskMeter score={result.riskScore} level={result.riskLevel} />
            <p className="text-xs text-[#4B5563]">{result.summary}</p>
            <div className="space-y-2.5">
              {result.clauses.map((c, idx) => (
                <div key={idx} className="rounded-lg border border-[#E5E7EB] bg-[#FAFAFA] p-3 space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold">{c.clauseType}</span>
                    <Badge tone={c.severity === "critical" || c.severity === "high" ? "danger" : "warning"}>
                      {c.severity}
                    </Badge>
                  </div>
                  <p className="text-[11px] text-[#4B5563]">{c.recommendation}</p>
                </div>
              ))}
            </div>
          </div>
        )}
      </Card>
    </div>
  );
}
