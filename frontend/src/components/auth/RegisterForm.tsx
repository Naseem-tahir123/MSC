"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation } from "@tanstack/react-query";
import Link from "next/link";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { Alert, Button, FormField, Input } from "@/components/ui";
import { ApiError, apiFetch } from "@/lib/api/client";
import { applyApiErrors } from "@/lib/forms";
import { t } from "@/lib/i18n";
import { ResendVerificationForm } from "./ResendVerificationForm";
import { emailField, newPasswordField } from "./schemas";

const schema = z.object({
  full_name: z
    .string()
    .trim()
    .min(3, { error: t("auth.validation.fullNameLength") })
    .max(100, { error: t("auth.validation.fullNameLength") }),
  email: emailField,
  password: newPasswordField,
});
type Values = z.infer<typeof schema>;
const FIELDS = ["full_name", "email", "password"] as const;

export function RegisterForm() {
  const [formError, setFormError] = useState<string>();
  const [accountExists, setAccountExists] = useState(false);
  const form = useForm<Values>({ resolver: zodResolver(schema) });
  const errors = form.formState.errors;

  const register = useMutation({
    mutationFn: (values: Values) => apiFetch("/auth/register", { json: values }),
    onError: (error) => {
      if (error instanceof ApiError && error.status === 409) {
        setAccountExists(true);
        return;
      }
      setFormError(applyApiErrors(error, form.setError, FIELDS));
    },
  });

  if (register.isSuccess) {
    const email = register.variables.email;
    return (
      <div className="flex flex-col gap-6">
        <Alert tone="success" title={t("auth.register.checkEmailTitle")}>
          {t("auth.register.checkEmailBody", { email })}
        </Alert>
        <p className="text-sm text-neutral-600">{t("auth.resend.prompt")}</p>
        <ResendVerificationForm email={email} />
      </div>
    );
  }

  return (
    <form
      noValidate
      onSubmit={form.handleSubmit((values) => {
        setFormError(undefined);
        setAccountExists(false);
        register.mutate(values);
      })}
      className="flex flex-col gap-4"
    >
      <p className="text-neutral-600">{t("auth.register.intro")}</p>
      {formError && <Alert tone="danger">{formError}</Alert>}
      {accountExists && (
        <Alert tone="danger" title={t("auth.register.accountExists")}>
          <span className="flex flex-wrap gap-x-4">
            <Link href="/login" className="font-semibold underline">
              {t("nav.login")}
            </Link>
            <Link href="/forgot-password" className="font-semibold underline">
              {t("auth.login.forgot")}
            </Link>
          </span>
        </Alert>
      )}
      <FormField label={t("auth.fields.fullName")} error={errors.full_name?.message}>
        <Input autoComplete="name" {...form.register("full_name")} />
      </FormField>
      <FormField label={t("auth.fields.email")} error={errors.email?.message}>
        <Input type="email" autoComplete="email" inputMode="email" {...form.register("email")} />
      </FormField>
      <FormField
        label={t("auth.fields.password")}
        hint={t("auth.fields.passwordHint")}
        error={errors.password?.message}
      >
        <Input type="password" autoComplete="new-password" {...form.register("password")} />
      </FormField>
      <Button type="submit" loading={register.isPending} full>
        {t("auth.register.submit")}
      </Button>
      <p className="text-center text-sm text-neutral-600">
        {t("auth.register.haveAccount")}{" "}
        <Link href="/login" className="font-semibold text-primary-700 underline">
          {t("nav.login")}
        </Link>
      </p>
    </form>
  );
}
