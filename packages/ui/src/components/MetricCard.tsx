import type { ReactNode } from "react";
import { Card } from "./Card";

export function MetricCard({
  label,
  value,
  hint,
  icon,
}: {
  label: string;
  value: string | number;
  hint?: string;
  icon?: ReactNode;
}) {
  return (
    <Card>
      <div className="flex items-center justify-between text-xs font-medium text-[#6B7280]">
        <span className="truncate">{label}</span>
        {icon && <span className="shrink-0">{icon}</span>}
      </div>
      <div className="mt-2 text-2xl font-semibold tracking-tight text-[#111827]">{value}</div>
      {hint && <div className="mt-1 text-[11px] text-[#6B7280] truncate">{hint}</div>}
    </Card>
  );
}
