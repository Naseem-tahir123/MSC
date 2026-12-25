"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation } from "@tanstack/react-query";
import Link from "next/link";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { Alert, Button, FormField, Input, buttonClasses } from "@/components/ui";
import { apiFetch } from "@/lib/api/client";
import { applyApiErrors } from "@/lib/forms";
import { t } from "@/lib/i18n";
import { emailField } from "./schemas";

const schema = z.object({ email: emailField });
type Values = z.infer<typeof schema>;

export function ForgotPasswordForm() {
  const [formError, setFormError] = useState<string>();
  const form = useForm<Values>({ resolver: zodResolver(schema) });
  const request = useMutation({
    mutationFn: (values: Values) => apiFetch<void>("/auth/password-reset", { json: values }),
    onError: (error) => setFormError(applyApiErrors(error, form.setError, ["email"])),
  });

  if (request.isSuccess) {
    return (
      <div className="flex flex-col gap-6">
        <Alert tone="success" title={t("auth.forgot.sentTitle")}>
          {t("auth.forgot.sentBody", { email: request.variables.email })}
        </Alert>
        <Link href="/login" className={buttonClasses("secondary", true)}>
          {t("auth.forgot.backToLogin")}
        </Link>
      </div>
    );
  }

  return (
    <form
      noValidate
      onSubmit={form.handleSubmit((values) => {
        setFormError(undefined);
        request.mutate(values);
      })}
      className="flex flex-col gap-4"
    >
      <p className="text-neutral-600">{t("auth.forgot.intro")}</p>
      {formError && <Alert tone="danger">{formError}</Alert>}
      <FormField label={t("auth.fields.email")} error={form.formState.errors.email?.message}>
        <Input type="email" autoComplete="email" inputMode="email" {...form.register("email")} />
      </FormField>
      <Button type="submit" loading={request.isPending} full>
        {t("auth.forgot.submit")}
      </Button>
      <Link
        href="/login"
        className="flex min-h-11 items-center justify-center font-medium text-primary-700 underline"
      >
        {t("auth.forgot.backToLogin")}
      </Link>
    </form>
  );
}
