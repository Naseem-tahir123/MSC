import type { Metadata } from "next";
import { Suspense } from "react";
import { AuthCard } from "@/components/auth/AuthCard";
import { ResetPasswordForm } from "@/components/auth/ResetPasswordForm";
import { LoadingRegion } from "@/components/ui";
import { t } from "@/lib/i18n";

export const metadata: Metadata = { title: "New password · MSC", robots: { index: false } };

export default function Page() {
  return (
    <AuthCard title={t("auth.reset.title")}>
      <Suspense fallback={<LoadingRegion lines={2} />}>
        <ResetPasswordForm />
      </Suspense>
    </AuthCard>
  );
}
