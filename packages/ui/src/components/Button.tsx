import type { ButtonHTMLAttributes, ReactNode } from "react";
import { cn } from "../cn";

export function Button({
  children,
  variant = "primary",
  size = "md",
  className,
  ...rest
}: ButtonHTMLAttributes<HTMLButtonElement> & {
  children: ReactNode;
  variant?: "primary" | "accent" | "secondary" | "ghost";
  size?: "sm" | "md";
}) {
  const variants = {
    primary: "bg-[#111827] text-white hover:bg-[#1F2937] border border-[#111827]",
    accent: "bg-[#DC2626] text-white hover:bg-[#B91C1C] border border-[#DC2626]",
    secondary: "bg-white text-[#111827] hover:bg-[#F3F4F6] border border-[#E5E7EB]",
    ghost: "bg-transparent text-[#4B5563] hover:bg-[#F3F4F6] border border-transparent",
  };
  const sizes = {
    sm: "px-2.5 py-1.5 text-xs",
    md: "px-3.5 py-2 text-xs sm:text-sm",
  };
  return (
    <button
      className={cn(
        "inline-flex items-center justify-center gap-1.5 rounded-lg font-medium transition disabled:opacity-60 disabled:cursor-not-allowed",
        variants[variant],
        sizes[size],
        className
      )}
      {...rest}
    >
      {children}
    </button>
  );
}
