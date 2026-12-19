"use client";

import Link from "next/link";
import type { ReactNode } from "react";
import { useMe } from "@/lib/auth/use-me";
import { t } from "@/lib/i18n";
import { AuthGuard } from "./AuthGuard";
import { BottomBar, Sidebar } from "./MemberNav";
import { SkipLink } from "./SkipLink";

export function MemberShell({ children }: { children: ReactNode }) {
  const { data: me } = useMe();
  const permissions = me?.permissions ?? [];
  return (
    <div className="flex min-h-full flex-1 flex-col lg:flex-row">
      <SkipLink />
      <header className="sticky top-0 z-30 border-b border-neutral-200 bg-white px-4 py-2 lg:hidden">
        <Link href="/home" className="flex min-h-11 items-center text-lg font-bold text-primary-700">
          {t("common.appShortName")}
        </Link>
      </header>
      <aside className="hidden w-64 shrink-0 flex-col gap-6 border-r border-neutral-200 bg-neutral-50 p-4 lg:flex">
        <Link href="/home" className="flex min-h-11 items-center px-3 text-lg font-bold text-primary-700">
          {t("common.appName")}
        </Link>
        <Sidebar permissions={permissions} />
      </aside>
      <main id="main" className="mx-auto w-full max-w-3xl flex-1 px-4 pt-4 pb-24 lg:px-8 lg:pt-8 lg:pb-8">
        <AuthGuard>{children}</AuthGuard>
      </main>
      <BottomBar permissions={permissions} />
    </div>
  );
}
