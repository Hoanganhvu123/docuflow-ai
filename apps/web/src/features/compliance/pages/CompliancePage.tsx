import { useQuery } from "@tanstack/react-query";
import { Badge, Card } from "@docuflow-ai/ui";
import { apiRequest } from "../../../lib/api/client";
import { formatShortDate } from "../../../lib/utils/format";

interface ComplianceData {
  schedules: { id: string; name: string; cronSchedule: string; httpMethod: string }[];
  channels: { id: string; pattern: string; enabled: boolean }[];
  secrets: { id: string; key: string; isActive: boolean }[];
  functions: { slug: string; name: string; status: string }[];
  functionLogs: { id: string; eventMessage: string; timestamp?: string }[];
  audits: { id: string; action: string; module: string; createdAt?: string }[];
}

interface RbacSnapshot {
  model: string;
  roles: Record<string, string[]>;
  recentDecisions: { role: string; action: string; object: string; allowed: boolean }[];
}

export function CompliancePage() {
  const { data } = useQuery({
    queryKey: ["compliance"],
    queryFn: () => apiRequest<ComplianceData>("/compliance/overview"),
  });
  const { data: rbac } = useQuery({
    queryKey: ["rbac"],
    queryFn: () => apiRequest<RbacSnapshot>("/workflows/rbac"),
  });

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <h3 className="text-sm font-semibold mb-3">Cron Schedules</h3>
          {(data?.schedules ?? []).map((s) => (
            <div key={s.id} className="py-2 border-t border-[#F3F4F6] text-xs flex items-center justify-between gap-2">
              <span className="font-mono truncate">{s.name}</span>
              <Badge tone="info">{s.cronSchedule}</Badge>
            </div>
          ))}
        </Card>

        <Card>
          <h3 className="text-sm font-semibold mb-3">Realtime Channels</h3>
          {(data?.channels ?? []).map((c) => (
            <div key={c.id} className="py-2 border-t border-[#F3F4F6] text-xs flex items-center justify-between gap-2">
              <span className="font-mono truncate">{c.pattern}</span>
              <Badge tone="success">{c.enabled ? "active" : "paused"}</Badge>
            </div>
          ))}
        </Card>

        <Card>
          <h3 className="text-sm font-semibold mb-3">Encrypted Secrets (Keys Only)</h3>
          {(data?.secrets ?? []).map((sec) => (
            <div key={sec.id} className="py-2 border-t border-[#F3F4F6] text-xs flex items-center justify-between gap-2">
              <span className="font-mono truncate">{sec.key}</span>
              <Badge tone="neutral">Fernet</Badge>
            </div>
          ))}
        </Card>
      </div>

      <Card>
        <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
          <h3 className="text-sm font-semibold">Langflow-Style RBAC Matrix</h3>
          <Badge tone="neutral">{rbac?.model || "(subject, domain, object, action)"}</Badge>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          {Object.entries(rbac?.roles ?? {}).map(([role, perms]) => (
            <div key={role} className="rounded-lg border border-[#E5E7EB] bg-[#FAFAFA] p-3">
              <div className="text-xs font-semibold uppercase text-[#111827] mb-1.5">{role}</div>
              <div className="flex flex-wrap gap-1">
                {perms.map((p) => (
                  <span
                    key={p}
                    className="rounded bg-white border border-[#E5E7EB] px-1.5 py-0.5 text-[10px] font-mono text-[#374151]"
                  >
                    {p}
                  </span>
                ))}
              </div>
            </div>
          ))}
        </div>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Card>
          <h3 className="text-sm font-semibold mb-3">Python Edge Function Logs</h3>
          <div className="divide-y divide-[#F3F4F6]">
            {(data?.functionLogs ?? []).slice(0, 8).map((l) => (
              <div key={l.id} className="py-2 text-xs text-[#374151] truncate">
                {l.eventMessage}
              </div>
            ))}
          </div>
        </Card>

        <Card>
          <h3 className="text-sm font-semibold mb-3">PyForge Audit Trail</h3>
          <div className="divide-y divide-[#F3F4F6]">
            {(data?.audits ?? []).slice(0, 8).map((a) => (
              <div key={a.id} className="py-2 flex items-center justify-between text-xs gap-2">
                <div className="min-w-0">
                  <span className="font-mono font-medium">{a.action}</span>
                  <span className="ml-2 text-[#6B7280]">{a.module}</span>
                </div>
                <span className="text-[#9CA3AF] shrink-0">{formatShortDate(a.createdAt)}</span>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </div>
  );
}
