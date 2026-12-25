import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import {
  Activity,
  Bot,
  Database,
  FileText,
  GitBranch,
  HardDrive,
  ShieldAlert,
  Users,
} from "lucide-react";
import { Badge, Button, Card, MetricCard } from "@docuflow-ai/ui";
import type { SystemHealth } from "@docuflow-ai/shared-schemas";
import { apiRequest } from "../../../lib/api/client";
import { getTranslations } from "../../../lib/i18n/translations";
import { useAppStore } from "../../../stores/useAppStore";

export function OverviewPage() {
  const locale = useAppStore((s) => s.locale);
  const t = getTranslations(locale);
  const { data: health } = useQuery({
    queryKey: ["health"],
    queryFn: () => apiRequest<SystemHealth>("/health"),
    refetchInterval: 15000,
  });

  const m = health?.metrics;
  const engines = health?.engines ?? [];

  return (
    <div className="space-y-6">
      <Card className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2 mb-2">
            <Badge tone={health?.pyforge.connected ? "success" : "danger"}>
              PyForge {health?.pyforge.version || "—"} · driver: {health?.pyforge.driver || "offline"}
            </Badge>
            <Badge tone="neutral">Langflow lfx DAG</Badge>
          </div>
          <h2 className="text-xl sm:text-2xl font-semibold tracking-tight">{t.heroTitle}</h2>
          <p className="mt-1 text-sm text-[#4B5563]">{t.heroSub}</p>
        </div>
        <div className="flex flex-wrap gap-2 shrink-0">
          <Link to="/workflows">
            <Button variant="accent">
              <GitBranch className="h-4 w-4" /> {t.openWorkflow}
            </Button>
          </Link>
          <Link to="/documents">
            <Button variant="secondary">{t.openDocuments}</Button>
          </Link>
        </div>
      </Card>

      <section className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          label="Contracts"
          value={m?.documents ?? 0}
          hint={`${m?.clauses ?? 0} risk clauses`}
          icon={<FileText className="h-4 w-4 text-[#6B7280]" />}
        />
        <MetricCard
          label="Vault Files"
          value={m?.files ?? 0}
          hint="PyForge Storage"
          icon={<HardDrive className="h-4 w-4 text-[#6B7280]" />}
        />
        <MetricCard
          label="Edge Reviews"
          value={m?.reviews ?? 0}
          hint={`${m?.functions ?? 0} active Python fn`}
          icon={<ShieldAlert className="h-4 w-4 text-[#6B7280]" />}
        />
        <MetricCard
          label="Auth Users"
          value={m?.users ?? 0}
          hint={`${m?.schedules ?? 0} cron · ${m?.channels ?? 0} WS`}
          icon={<Users className="h-4 w-4 text-[#6B7280]" />}
        />
      </section>

      <Card>
        <div className="flex items-center justify-between gap-2 mb-4">
          <div className="flex items-center gap-2 min-w-0">
            <Activity className="h-4 w-4 text-[#DC2626] shrink-0" />
            <h3 className="text-sm font-semibold truncate">{t.enginesTitle}</h3>
          </div>
          <Badge tone="success">{engines.length}/8 Live</Badge>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          {engines.map((eng) => (
            <div
              key={eng.key}
              className="min-w-0 rounded-lg border border-[#E5E7EB] bg-[#FAFAFA] p-3"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="truncate text-xs font-semibold text-[#111827]">{eng.name}</span>
                <span
                  className={`h-2 w-2 rounded-full shrink-0 ${
                    eng.status === "healthy" ? "bg-emerald-500" : "bg-amber-500"
                  }`}
                />
              </div>
              <div className="mt-1 truncate text-[11px] text-[#6B7280]">{eng.detail}</div>
            </div>
          ))}
        </div>
      </Card>

      <section className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {[
          {
            to: "/workflows",
            icon: GitBranch,
            title: "Visual DAG Studio",
            desc: "Execute the 5-node Contract Review DAG via @xyflow/react with live checkpoints.",
          },
          {
            to: "/analyzer",
            icon: Database,
            title: "Python Edge Risk Scanner",
            desc: "Run the 8-rule compliance analyzer inside PyForge's isolated Python runtime.",
          },
          {
            to: "/copilot",
            icon: Bot,
            title: "AI Legal Copilot",
            desc: "Ask grounded contract questions routed through PyForge AI Model Gateway.",
          },
        ].map((item) => {
          const Icon = item.icon;
          return (
            <Link key={item.to} to={item.to} className="block min-w-0">
              <Card className="h-full hover:border-[#111827] transition">
                <Icon className="h-5 w-5 text-[#DC2626] mb-3" />
                <div className="text-sm font-semibold">{item.title}</div>
                <p className="mt-1 text-xs text-[#6B7280]">{item.desc}</p>
              </Card>
            </Link>
          );
        })}
      </section>
    </div>
  );
}
