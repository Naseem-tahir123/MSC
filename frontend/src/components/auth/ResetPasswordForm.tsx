"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { Alert, Button, FormField, Input, buttonClasses } from "@/components/ui";
import { ApiError, apiFetch } from "@/lib/api/client";
import { applyApiErrors } from "@/lib/forms";
import { t } from "@/lib/i18n";
import { newPasswordField } from "./schemas";

const schema = z.object({ password: newPasswordField });
type Values = z.infer<typeof schema>;

export function ResetPasswordForm() {
  const token = useSearchParams().get("token");
  const queryClient = useQueryClient();
  const [formError, setFormError] = useState<string>();
  const [tokenProblem, setTokenProblem] = useState<"expired" | "invalid">();
  const form = useForm<Values>({ resolver: zodResolver(schema) });
  const reset = useMutation({
    mutationFn: (values: Values) =>
      apiFetch<void>("/auth/password-reset/confirm", { json: { token, ...values } }),
    // Every session was invalidated server-side; drop any cached user.
    onSuccess: () => queryClient.clear(),
    onError: (error) => {
      if (error instanceof ApiError && error.type === "token-expired") setTokenProblem("expired");
      else if (error instanceof ApiError && error.type === "token-invalid") {
        setTokenProblem("invalid");
      } else setFormError(applyApiErrors(error, form.setError, ["password"]));
    },
  });

  const requestNew = (
    <Link href="/forgot-password" className={buttonClasses("primary", true)}>
      {t("auth.reset.requestNew")}
    </Link>
  );

  if (!token || tokenProblem) {
    return (
      <div className="flex flex-col gap-6">
        <Alert tone="danger">
          {tokenProblem === "expired" ? t("auth.reset.expired") : t("auth.reset.invalid")}
        </Alert>
        {requestNew}
      </div>
    );
  }

  if (reset.isSuccess) {
    return (
      <div className="flex flex-col gap-6">
        <Alert tone="success" title={t("auth.reset.successTitle")}>
          {t("auth.reset.successBody")}
        </Alert>
        <Link href="/login" className={buttonClasses("primary", true)}>
          {t("nav.login")}
        </Link>
      </div>
    );
  }

  return (
    <form
      noValidate
      onSubmit={form.handleSubmit((values) => {
        setFormError(undefined);
        reset.mutate(values);
      })}
      className="flex flex-col gap-4"
    >
      {formError && <Alert tone="danger">{formError}</Alert>}
      <FormField
        label={t("auth.fields.newPassword")}
        hint={t("auth.fields.passwordHint")}
        error={form.formState.errors.password?.message}
      >
        <Input type="password" autoComplete="new-password" {...form.register("password")} />
      </FormField>
      <Button type="submit" loading={reset.isPending} full>
        {t("auth.reset.submit")}
      </Button>
    </form>
  );
}
