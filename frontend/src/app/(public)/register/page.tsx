import type { Metadata } from "next";
import { AuthCard } from "@/components/auth/AuthCard";
import { RegisterForm } from "@/components/auth/RegisterForm";
import { t } from "@/lib/i18n";

export const metadata: Metadata = { title: "Create account · MSC" };

export default function RegisterPage() {
  return (
    <AuthCard title={t("auth.register.title")}>
      <RegisterForm />
    </AuthCard>
  );
}
