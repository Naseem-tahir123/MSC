"use client";

import { createContext, useContext, useId, type ReactNode } from "react";

type FieldContext = { id: string; describedBy?: string; invalid: boolean };

const Ctx = createContext<FieldContext | null>(null);

/** Inputs inside a FormField pick up their id, aria-describedby and aria-invalid from here. */
export function useFormField(): FieldContext | null {
  return useContext(Ctx);
}

type FormFieldProps = {
  label: ReactNode;
  error?: string;
  hint?: ReactNode;
  id?: string;
  children: ReactNode;
};

/** Label + control + hint + error. The error is announced politely (aria-live). */
export function FormField({ label, error, hint, id, children }: FormFieldProps) {
  const autoId = useId();
  const fieldId = id ?? autoId;
  const hintId = hint ? `${fieldId}-hint` : undefined;
  const errorId = `${fieldId}-error`;
  const describedBy = [hintId, error ? errorId : undefined].filter(Boolean).join(" ") || undefined;

  return (
    <Ctx value={{ id: fieldId, describedBy, invalid: Boolean(error) }}>
      <div className="flex flex-col gap-1.5">
        <label htmlFor={fieldId} className="text-sm font-medium text-neutral-900">
          {label}
        </label>
        {children}
        {hint && (
          <p id={hintId} className="text-sm text-neutral-600">
            {hint}
          </p>
        )}
        <p id={errorId} aria-live="polite" className="text-sm font-medium text-danger-700">
          {error && (
            <>
              <span aria-hidden="true">⚠ </span>
              {error}
            </>
          )}
        </p>
      </div>
    </Ctx>
  );
}
