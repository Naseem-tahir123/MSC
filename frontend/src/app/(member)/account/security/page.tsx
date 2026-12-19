import type { Metadata } from "next";
import Link from "next/link";
import { TwoFactorSettings } from "@/components/auth/TwoFactorSettings";
import { t } from "@/lib/i18n";

// Gated by AuthGuard in the member layout; see that file.
export const instant = false;

export const metadata: Metadata = { title: "Account security · MSC" };

export default function AccountSecurityPage() {
  return (
    <div className="flex flex-col gap-6">
      <Link
        href="/more"
        className="flex min-h-11 items-center self-start font-medium text-primary-700 underline lg:hidden"
      >
        <span aria-hidden="true">‹&nbsp;</span>
        {t("nav.back")}
      </Link>
      <h1 className="text-2xl font-semibold">{t("security.title")}</h1>
      <TwoFactorSettings />
    </div>
  );
}
