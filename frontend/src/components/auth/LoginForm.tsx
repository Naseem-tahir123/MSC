"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { Alert, Button, FormField, Input } from "@/components/ui";
import { ApiError, apiFetch } from "@/lib/api/client";
import { safeNext } from "@/lib/auth/redirect";
import type { Me } from "@/lib/auth/types";
import { ME_QUERY_KEY } from "@/lib/auth/use-me";
import { applyApiErrors } from "@/lib/forms";
import { t } from "@/lib/i18n";
import { emailField } from "./schemas";

const passwordSchema = z.object({
  email: emailField,
  password: z.string().min(1, { error: t("auth.validation.passwordRequired") }),
});
const otpSchema = z.object({
  code: z.string().trim().min(6, { error: t("auth.validation.code") }).max(32),
});
type PasswordValues = z.infer<typeof passwordSchema>;
type OtpValues = z.infer<typeof otpSchema>;
type LoginResult = Me | { otp_required: true };

export function LoginForm() {
  const router = useRouter();
  const next = safeNext(useSearchParams().get("next"));
  const queryClient = useQueryClient();
  const [step, setStep] = useState<"password" | "otp">("password");
  const [formError, setFormError] = useState<string>();
  const [notice, setNotice] = useState<string>();

  const finish = (me: Me) => {
    queryClient.setQueryData(ME_QUERY_KEY, me);
    router.replace(next);
  };

  const passwordForm = useForm<PasswordValues>({ resolver: zodResolver(passwordSchema) });
  const otpForm = useForm<OtpValues>({ resolver: zodResolver(otpSchema) });

  const login = useMutation({
    mutationFn: (values: PasswordValues) => apiFetch<LoginResult>("/auth/login", { json: values }),
    onSuccess: (result) => {
      if ("otp_required" in result) {
        setStep("otp");
        otpForm.reset();
      } else {
        finish(result);
      }
    },
    onError: (error) =>
      setFormError(applyApiErrors(error, passwordForm.setError, ["email", "password"])),
  });

  const verifyOtp = useMutation({
    mutationFn: (values: OtpValues) => apiFetch<Me>("/auth/login/otp", { json: values }),
    onSuccess: finish,
    onError: (error) => {
      if (error instanceof ApiError && error.type === "not-authenticated") {
        // Partial session expired or too many wrong codes: back to the password step.
        setStep("password");
        passwordForm.resetField("password");
        setNotice(t("auth.login.otpRestart"));
        return;
      }
      if (error instanceof ApiError && error.status === 401) {
        otpForm.setError("code", { type: "server", message: error.detail });
        return;
      }
      setFormError(applyApiErrors(error, otpForm.setError, ["code"]));
    },
  });

  if (step === "otp") {
    return (
      <form
        noValidate
        onSubmit={otpForm.handleSubmit((values) => {
          setFormError(undefined);
          verifyOtp.mutate(values);
        })}
        className="flex flex-col gap-4"
      >
        <h2 className="text-lg font-semibold">{t("auth.login.otpTitle")}</h2>
        <p className="text-neutral-600">{t("auth.login.otpIntro")}</p>
        {formError && <Alert tone="danger">{formError}</Alert>}
        <FormField label={t("auth.fields.code")} error={otpForm.formState.errors.code?.message}>
          <Input
            autoComplete="one-time-code"
            autoCapitalize="none"
            spellCheck={false}
            autoFocus
            {...otpForm.register("code")}
          />
        </FormField>
        <Button type="submit" loading={verifyOtp.isPending} full>
          {t("auth.login.otpSubmit")}
        </Button>
        <Button
          variant="ghost"
          full
          onClick={() => {
            setStep("password");
            setFormError(undefined);
          }}
        >
          {t("auth.login.startOver")}
        </Button>
      </form>
    );
  }

  const errors = passwordForm.formState.errors;
  return (
    <form
      noValidate
      onSubmit={passwordForm.handleSubmit((values) => {
        setFormError(undefined);
        setNotice(undefined);
        login.mutate(values);
      })}
      className="flex flex-col gap-4"
    >
      {notice && <Alert tone="info">{notice}</Alert>}
      {formError && <Alert tone="danger">{formError}</Alert>}
      <FormField label={t("auth.fields.email")} error={errors.email?.message}>
        <Input
          type="email"
          autoComplete="username"
          inputMode="email"
          {...passwordForm.register("email")}
        />
      </FormField>
      <FormField label={t("auth.fields.password")} error={errors.password?.message}>
        <Input
          type="password"
          autoComplete="current-password"
          {...passwordForm.register("password")}
        />
      </FormField>
      <Link
        href="/forgot-password"
        className="flex min-h-11 items-center self-start font-medium text-primary-700 underline"
      >
        {t("auth.login.forgot")}
      </Link>
      <Button type="submit" loading={login.isPending} full>
        {t("auth.login.submit")}
      </Button>
      <p className="text-center text-sm text-neutral-600">
        {t("auth.login.noAccount")}{" "}
        <Link href="/register" className="font-semibold text-primary-700 underline">
          {t("nav.register")}
        </Link>
      </p>
    </form>
  );
}
