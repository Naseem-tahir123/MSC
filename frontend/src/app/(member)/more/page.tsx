import type { Metadata } from "next";
import Link from "next/link";
import { LogoutButton } from "@/components/auth/LogoutButton";
import { t } from "@/lib/i18n";

// Gated by AuthGuard in the member layout; see that file.
export const instant = false;

export const metadata: Metadata = { title: "More · MSC" };

export default function MorePage() {
  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold">{t("member.moreTitle")}</h1>
      <ul className="divide-y divide-neutral-200 rounded-xl border border-neutral-200 bg-white">
        <li>
          <Link
            href="/account/security"
            className="flex min-h-12 items-center justify-between px-4 font-medium text-neutral-900"
          >
            {t("nav.accountSecurity")}
            <span aria-hidden="true">›</span>
          </Link>
        </li>
      </ul>
      <LogoutButton />
    </div>
  );
}
