import type { Metadata } from "next";
import { Suspense } from "react";
import { AuthCard } from "@/components/auth/AuthCard";
import { LoginForm } from "@/components/auth/LoginForm";
import { LoadingRegion } from "@/components/ui";
import { t } from "@/lib/i18n";

export const metadata: Metadata = { title: "Log in · MSC", robots: { index: false } };

export default function Page() {
  return (
    <AuthCard title={t("auth.login.title")}>
      <Suspense fallback={<LoadingRegion lines={2} />}>
        <LoginForm />
      </Suspense>
    </AuthCard>
  );
}
