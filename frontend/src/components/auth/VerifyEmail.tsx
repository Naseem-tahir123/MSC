"use client";

import { useMutation } from "@tanstack/react-query";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect, useRef } from "react";
import { Alert, buttonClasses, LoadingRegion } from "@/components/ui";
import { ApiError, apiFetch } from "@/lib/api/client";
import { t } from "@/lib/i18n";
import { ResendVerificationForm } from "./ResendVerificationForm";

export function VerifyEmail() {
  const token = useSearchParams().get("token");
  const started = useRef(false);
  const verify = useMutation({
    mutationFn: (value: string) => apiFetch("/auth/verify-email", { json: { token: value } }),
  });
  const { mutate } = verify;

  useEffect(() => {
    // Tokens are single use: never send the same one twice (StrictMode, re-shown routes).
    if (token && !started.current) {
      started.current = true;
      mutate(token);
    }
  }, [token, mutate]);

  if (!token) return <Alert tone="danger">{t("auth.verify.missingToken")}</Alert>;

  if (verify.isSuccess) {
    return (
      <div className="flex flex-col gap-6">
        <Alert tone="success" title={t("auth.verify.successTitle")}>
          {t("auth.verify.successBody")}
        </Alert>
        <Link href="/login" className={buttonClasses("primary", true)}>
          {t("nav.login")}
        </Link>
      </div>
    );
  }

  if (verify.isError) {
    const error = verify.error;
    const expired = error instanceof ApiError && error.type === "token-expired";
    const known = error instanceof ApiError && error.status === 422;
    return (
      <div className="flex flex-col gap-6">
        {known ? (
          <Alert
            tone="danger"
            title={expired ? t("auth.verify.expiredTitle") : t("auth.verify.invalidTitle")}
          >
            {expired ? t("auth.verify.expiredBody") : t("auth.verify.invalidBody")}
          </Alert>
        ) : (
          <Alert tone="danger">
            {error instanceof ApiError && error.status === 0
              ? t("common.networkError")
              : t("common.genericError")}
          </Alert>
        )}
        <ResendVerificationForm />
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-3">
      <p>{t("auth.verify.verifying")}</p>
      <LoadingRegion lines={2} />
    </div>
  );
}
