import { z } from "zod";
import { t } from "@/lib/i18n";

// Client-side checks for quick feedback only; the server stays authoritative (SRS §13.4).
export const emailField = z.string().trim().pipe(z.email({ error: t("auth.validation.email") }));

export const newPasswordField = z
  .string()
  .min(10, { error: t("auth.validation.passwordLength") })
  .max(128);
