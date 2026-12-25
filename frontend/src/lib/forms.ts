import type { FieldValues, Path, UseFormSetError } from "react-hook-form";
import { ApiError } from "@/lib/api/client";
import { t } from "@/lib/i18n";

/**
 * Put server-side field errors (422) on the matching form fields. Returns a message for
 * anything that is not tied to a known field, to show above the form; or undefined.
 */
export function applyApiErrors<T extends FieldValues>(
  error: unknown,
  setError: UseFormSetError<T>,
  fields: ReadonlyArray<Path<T>>,
): string | undefined {
  if (!(error instanceof ApiError)) return t("common.genericError");
  if (error.status === 0) return t("common.networkError");
  if (error.status === 429) return t("auth.rateLimited");
  let unmatched: string | undefined;
  for (const [field, messages] of Object.entries(error.fieldErrors)) {
    if ((fields as ReadonlyArray<string>).includes(field)) {
      setError(field as Path<T>, { type: "server", message: messages[0] });
    } else {
      unmatched ??= messages[0];
    }
  }
  if (Object.keys(error.fieldErrors).length > 0) return unmatched;
  return error.detail || t("common.genericError");
}
