import type { ReactNode } from "react";
import { cn } from "../cn";

export function Card({
  children,
  className,
}: {
  children: ReactNode;
  className?: string;
}) {
  return (
    <div
      className={cn(
        "min-w-0 rounded-xl border border-[#E5E7EB] bg-white p-4 sm:p-5",
        className
      )}
    >
      {children}
    </div>
  );
}
