import type { Metadata } from "next";
import { Suspense } from "react";
import { AuthCard } from "@/components/auth/AuthCard";
import { VerifyEmail } from "@/components/auth/VerifyEmail";
import { LoadingRegion } from "@/components/ui";
import { t } from "@/lib/i18n";

export const metadata: Metadata = { title: "Verify email · MSC", robots: { index: false } };

export default function VerifyEmailPage() {
  return (
    <AuthCard title={t("auth.verify.title")}>
      <Suspense fallback={<LoadingRegion lines={2} />}>
        <VerifyEmail />
      </Suspense>
    </AuthCard>
  );
}
