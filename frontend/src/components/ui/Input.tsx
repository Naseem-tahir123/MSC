"use client";

import type { ComponentProps } from "react";
import { cn } from "@/lib/cn";
import { useFormField } from "./FormField";

export const controlClasses =
  "min-h-11 w-full rounded-lg border bg-white px-3 text-base text-neutral-900 " +
  "placeholder:text-neutral-600 disabled:bg-neutral-100";

export function Input({ className, id, ...props }: ComponentProps<"input">) {
  const field = useFormField();
  const invalid = field?.invalid ?? false;
  return (
    <input
      id={id ?? field?.id}
      aria-describedby={field?.describedBy}
      aria-invalid={invalid || undefined}
      className={cn(
        controlClasses,
        invalid ? "border-danger-700 border-2" : "border-neutral-400",
        className,
      )}
      {...props}
    />
  );
}
