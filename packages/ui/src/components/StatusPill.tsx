import { Badge } from "./Badge";

export function StatusPill({ status }: { status: string }) {
  const map: Record<string, "success" | "warning" | "danger" | "info" | "neutral"> = {
    approved: "success",
    healthy: "success",
    in_review: "warning",
    degraded: "warning",
    flagged: "danger",
    offline: "danger",
    draft: "neutral",
  };
  return (
    <Badge tone={map[status] || "neutral"} className="capitalize">
      {status.replace("_", " ")}
    </Badge>
  );
}
