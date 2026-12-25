import type { Metadata } from "next";
import { Suspense } from "react";
import { AuthCard } from "@/components/auth/AuthCard";
import { ForgotPasswordForm } from "@/components/auth/ForgotPasswordForm";
import { LoadingRegion } from "@/components/ui";
import { t } from "@/lib/i18n";

export const metadata: Metadata = { title: "Reset password · MSC", robots: { index: false } };

export default function Page() {
  return (
    <AuthCard title={t("auth.forgot.title")}>
      <Suspense fallback={<LoadingRegion lines={2} />}>
        <ForgotPasswordForm />
      </Suspense>
    </AuthCard>
  );
}
