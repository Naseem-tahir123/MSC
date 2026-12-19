import type { ReactNode } from "react";
import { cn } from "@/lib/cn";
import { t } from "@/lib/i18n";

type AlertTone = "success" | "danger" | "info" | "warning";

const tones: Record<AlertTone, { classes: string; icon: string }> = {
  success: { classes: "border-success-800 bg-success-50 text-success-800", icon: "✓" },
  danger: { classes: "border-danger-700 bg-danger-50 text-danger-700", icon: "✕" },
  warning: { classes: "border-warning-800 bg-warning-50 text-warning-800", icon: "!" },
  info: { classes: "border-primary-700 bg-primary-50 text-primary-800", icon: "i" },
};

/** Inline message box. Danger alerts are announced immediately (role="alert"). */
export function Alert({
  tone,
  title,
  children,
}: {
  tone: AlertTone;
  title?: ReactNode;
  children?: ReactNode;
}) {
  const { classes, icon } = tones[tone];
  return (
    <div
      role={tone === "danger" ? "alert" : "status"}
      className={cn("flex gap-3 rounded-lg border-l-4 p-3", classes)}
    >
      <span aria-hidden="true" className="font-bold">
        {icon}
      </span>
      <div className="flex flex-col gap-1 text-sm">
        <span className="sr-only">{t(`status.${tone}`)}: </span>
        {title && <p className="font-semibold">{title}</p>}
        {children && <div>{children}</div>}
      </div>
    </div>
  );
}
