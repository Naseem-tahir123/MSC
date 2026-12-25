import type { ComponentProps } from "react";
import { cn } from "@/lib/cn";

export type ButtonVariant = "primary" | "secondary" | "ghost" | "danger";

const base =
  "inline-flex min-h-11 items-center justify-center gap-2 rounded-lg px-4 text-base font-medium " +
  "transition-colors disabled:cursor-not-allowed disabled:opacity-60";

const variants: Record<ButtonVariant, string> = {
  primary: "bg-primary-700 text-white hover:bg-primary-800",
  secondary:
    "border border-neutral-400 bg-white text-neutral-900 hover:bg-neutral-50",
  ghost: "text-primary-700 hover:bg-primary-50",
  danger: "bg-danger-700 text-white hover:bg-[#8a1e16]",
};

/** Class names for a button look, e.g. on a `<Link>`. */
export function buttonClasses(variant: ButtonVariant = "primary", full = false): string {
  return cn(base, variants[variant], full && "w-full");
}

type ButtonProps = ComponentProps<"button"> & {
  variant?: ButtonVariant;
  loading?: boolean;
  full?: boolean;
};

export function Button({
  variant = "primary",
  loading = false,
  full = false,
  disabled,
  className,
  children,
  type = "button",
  ...props
}: ButtonProps) {
  return (
    <button
      type={type}
      disabled={disabled || loading}
      aria-busy={loading || undefined}
      className={cn(buttonClasses(variant, full), className)}
      {...props}
    >
      {loading && (
        <span
          aria-hidden="true"
          className="size-4 animate-spin rounded-full border-2 border-current border-t-transparent"
        />
      )}
      {children}
    </button>
  );
}
