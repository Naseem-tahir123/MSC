import type { ComponentProps, ReactNode } from "react";
import { cn } from "@/lib/cn";

type CardProps = ComponentProps<"section"> & { title?: ReactNode; actions?: ReactNode };

export function Card({ title, actions, className, children, ...props }: CardProps) {
  return (
    <section
      className={cn("rounded-xl border border-neutral-200 bg-white p-4 sm:p-6", className)}
      {...props}
    >
      {(title || actions) && (
        <header className="mb-3 flex items-center justify-between gap-3">
          {title && <h2 className="text-lg font-semibold text-neutral-900">{title}</h2>}
          {actions}
        </header>
      )}
      {children}
    </section>
  );
}
