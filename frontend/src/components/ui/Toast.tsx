"use client";

import { createContext, useCallback, useContext, useState, type ReactNode } from "react";
import { cn } from "@/lib/cn";
import { t } from "@/lib/i18n";
import type { StatusTone } from "./StatusBadge";

type ToastTone = Extract<StatusTone, "success" | "danger" | "info">;
type ToastItem = { id: number; tone: ToastTone; message: string };
type ShowToast = (message: string, tone?: ToastTone) => void;

const ToastCtx = createContext<ShowToast | null>(null);

const toneClasses: Record<ToastTone, string> = {
  success: "border-success-800 bg-success-50 text-success-800",
  danger: "border-danger-700 bg-danger-50 text-danger-700",
  info: "border-primary-700 bg-primary-50 text-primary-800",
};

const DISMISS_MS = 6000;
let nextId = 1;

export function ToastProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<ToastItem[]>([]);

  const dismiss = useCallback((id: number) => {
    setToasts((items) => items.filter((item) => item.id !== id));
  }, []);

  const show = useCallback<ShowToast>(
    (message, tone = "info") => {
      const id = nextId++;
      setToasts((items) => [...items, { id, tone, message }]);
      window.setTimeout(() => dismiss(id), DISMISS_MS);
    },
    [dismiss],
  );

  return (
    <ToastCtx value={show}>
      {children}
      <div
        aria-live="polite"
        className="pointer-events-none fixed inset-x-0 bottom-20 z-50 flex flex-col items-center gap-2 px-4 sm:bottom-6"
      >
        {toasts.map((toast) => (
          <div
            key={toast.id}
            role={toast.tone === "danger" ? "alert" : "status"}
            className={cn(
              "pointer-events-auto flex w-full max-w-md items-start gap-3 rounded-lg border-l-4 p-3 shadow-md",
              toneClasses[toast.tone],
            )}
          >
            <p className="flex-1 text-sm font-medium">
              <span className="sr-only">{t(`status.${toast.tone}`)}: </span>
              {toast.message}
            </p>
            <button
              type="button"
              onClick={() => dismiss(toast.id)}
              className="-m-2 flex size-11 items-center justify-center rounded-md"
              aria-label={t("common.close")}
            >
              <span aria-hidden="true">✕</span>
            </button>
          </div>
        ))}
      </div>
    </ToastCtx>
  );
}

export function useToast(): ShowToast {
  const show = useContext(ToastCtx);
  if (!show) throw new Error("useToast must be used inside <ToastProvider>");
  return show;
}
