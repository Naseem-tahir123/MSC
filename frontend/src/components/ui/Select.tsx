"use client";

import type { ComponentProps } from "react";
import { cn } from "@/lib/cn";
import { useFormField } from "./FormField";
import { controlClasses } from "./Input";

export function Select({ className, id, children, ...props }: ComponentProps<"select">) {
  const field = useFormField();
  const invalid = field?.invalid ?? false;
  return (
    <select
      id={id ?? field?.id}
      aria-describedby={field?.describedBy}
      aria-invalid={invalid || undefined}
      className={cn(
        controlClasses,
        invalid ? "border-danger-700 border-2" : "border-neutral-400",
        className,
      )}
      {...props}
    >
      {children}
    </select>
  );
}
