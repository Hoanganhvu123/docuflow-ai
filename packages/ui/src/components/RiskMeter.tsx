import { Badge } from "./Badge";

export function RiskMeter({
  score,
  level,
}: {
  score: number;
  level: "low" | "medium" | "high" | "critical";
}) {
  const clamped = Math.max(0, Math.min(100, Math.round(score)));
  const barColor =
    level === "critical" || level === "high"
      ? "bg-[#DC2626]"
      : level === "medium"
        ? "bg-amber-500"
        : "bg-emerald-500";
  const tone =
    level === "critical" || level === "high"
      ? "danger"
      : level === "medium"
        ? "warning"
        : "success";

  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between text-xs">
        <span className="font-medium text-[#374151]">Risk Score: {clamped}/100</span>
        <Badge tone={tone} className="uppercase">
          {level}
        </Badge>
      </div>
      <div className="h-2 w-full rounded-full bg-[#F3F4F6] overflow-hidden">
        <div className={`h-full rounded-full transition-all ${barColor}`} style={{ width: `${clamped}%` }} />
      </div>
    </div>
  );
}
