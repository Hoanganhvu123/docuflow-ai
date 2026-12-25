import type { ReactNode } from "react";

export function EmptyState({
  title,
  description,
  action,
}: {
  title: string;
  description: string;
  action?: ReactNode;
}) {
  return (
    <div className="rounded-xl border border-dashed border-[#D1D5DB] bg-white p-10 text-center">
      <h3 className="text-sm font-semibold text-[#111827]">{title}</h3>
      <p className="mt-1 text-xs text-[#6B7280]">{description}</p>
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}
