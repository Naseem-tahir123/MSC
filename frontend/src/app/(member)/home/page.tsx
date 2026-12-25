import type { Metadata } from "next";
import { EmptyState } from "@/components/ui";
import { t } from "@/lib/i18n";

// Gated by AuthGuard in the member layout; see that file.
export const instant = false;

export const metadata: Metadata = { title: "Home · MSC" };

// Landing page after login. The real dashboard arrives with the admin-dashboard spec (09).
export default function MemberHomePage() {
  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-2xl font-semibold">{t("member.homeTitle")}</h1>
      <EmptyState title={t("member.homeComingSoon")} />
    </div>
  );
}
