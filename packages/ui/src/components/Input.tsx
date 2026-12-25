import type { InputHTMLAttributes } from "react";
import { cn } from "../cn";

export function Input({ className, ...rest }: InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      className={cn(
        "w-full rounded-lg border border-[#E5E7EB] bg-[#FAFAFA] px-3 py-2 text-sm text-[#111827] placeholder:text-[#9CA3AF] focus:border-[#111827] focus:bg-white focus:outline-none",
        className
      )}
      {...rest}
    />
  );
}
