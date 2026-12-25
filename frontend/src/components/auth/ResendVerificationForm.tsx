"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation } from "@tanstack/react-query";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { Alert, Button, FormField, Input } from "@/components/ui";
import { apiFetch } from "@/lib/api/client";
import { applyApiErrors } from "@/lib/forms";
import { t } from "@/lib/i18n";
import { emailField } from "./schemas";

const schema = z.object({ email: emailField });
type Values = z.infer<typeof schema>;

/** Ask for a new verification link. The API always answers 202 (no account probing). */
export function ResendVerificationForm({ email }: { email?: string }) {
  const [formError, setFormError] = useState<string>();
  const form = useForm<Values>({ resolver: zodResolver(schema), defaultValues: { email } });
  const resend = useMutation({
    mutationFn: (values: Values) =>
      apiFetch<void>("/auth/verify-email/resend", { json: values }),
    onError: (error) => setFormError(applyApiErrors(error, form.setError, ["email"])),
  });

  if (resend.isSuccess) return <Alert tone="success">{t("auth.resend.sent")}</Alert>;

  return (
    <form
      noValidate
      onSubmit={form.handleSubmit((values) => {
        setFormError(undefined);
        resend.mutate(values);
      })}
      className="flex flex-col gap-4"
    >
      {formError && <Alert tone="danger">{formError}</Alert>}
      {email ? (
        <input type="hidden" {...form.register("email")} />
      ) : (
        <FormField label={t("auth.fields.email")} error={form.formState.errors.email?.message}>
          <Input type="email" autoComplete="email" inputMode="email" {...form.register("email")} />
        </FormField>
      )}
      <Button type="submit" variant="secondary" loading={resend.isPending} full>
        {t("auth.resend.submit")}
      </Button>
    </form>
  );
}
