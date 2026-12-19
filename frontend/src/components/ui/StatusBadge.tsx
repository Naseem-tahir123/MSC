import type { ReactNode } from "react";
import { cn } from "@/lib/cn";

export type StatusTone = "success" | "warning" | "danger" | "info" | "neutral";

// Each tone has a distinct symbol as well as a colour, so status never relies on colour alone.
const tones: Record<StatusTone, { classes: string; icon: string }> = {
  success: { classes: "bg-success-50 text-success-800", icon: "✓" },
  warning: { classes: "bg-warning-50 text-warning-800", icon: "!" },
  danger: { classes: "bg-danger-50 text-danger-700", icon: "✕" },
  info: { classes: "bg-primary-50 text-primary-800", icon: "i" },
  neutral: { classes: "bg-neutral-100 text-neutral-700", icon: "•" },
};

export function StatusBadge({ tone, children }: { tone: StatusTone; children: ReactNode }) {
  const { classes, icon } = tones[tone];
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-sm font-medium",
        classes,
      )}
    >
      <span aria-hidden="true" className="font-bold">
        {icon}
      </span>
      {children}
    </span>
  );
}
