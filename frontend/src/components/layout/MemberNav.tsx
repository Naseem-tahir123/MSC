"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";
import { cn } from "@/lib/cn";
import { t, type MessageKey } from "@/lib/i18n";
import { CalendarIcon, HomeIcon, MenuIcon, WalletIcon } from "./icons";

type NavItem = { href: string; label: MessageKey; icon: ReactNode; permission?: string };

// Items with a `permission` are hidden (not disabled) for users who lack it (SRS §13).
export const MEMBER_NAV: NavItem[] = [
  { href: "/home", label: "nav.home", icon: <HomeIcon /> },
  { href: "/dues", label: "nav.dues", icon: <WalletIcon /> },
  { href: "/events", label: "nav.events", icon: <CalendarIcon /> },
  { href: "/more", label: "nav.more", icon: <MenuIcon /> },
];

function isActive(pathname: string, href: string) {
  return pathname === href || pathname.startsWith(`${href}/`);
}

function useItems(permissions: string[]) {
  return MEMBER_NAV.filter((item) => !item.permission || permissions.includes(item.permission));
}

/** Mobile: fixed bottom bar with four large targets. Hidden from lg up. */
export function BottomBar({ permissions }: { permissions: string[] }) {
  const pathname = usePathname();
  return (
    <nav
      aria-label={t("nav.main")}
      className="fixed inset-x-0 bottom-0 z-40 border-t border-neutral-200 bg-white pb-[env(safe-area-inset-bottom)] lg:hidden"
    >
      <ul className="grid grid-cols-4">
        {useItems(permissions).map((item) => {
          const active = isActive(pathname, item.href);
          return (
            <li key={item.href}>
              <Link
                href={item.href}
                aria-current={active ? "page" : undefined}
                className={cn(
                  "flex min-h-14 flex-col items-center justify-center gap-0.5 text-xs font-medium",
                  active ? "text-primary-700" : "text-neutral-600",
                )}
              >
                {item.icon}
                <span className={cn(active && "underline underline-offset-4")}>
                  {t(item.label)}
                </span>
              </Link>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}

/** Desktop: left sidebar. */
export function Sidebar({ permissions }: { permissions: string[] }) {
  const pathname = usePathname();
  return (
    <nav aria-label={t("nav.main")} className="flex flex-col gap-1">
      {useItems(permissions).map((item) => {
        const active = isActive(pathname, item.href);
        return (
          <Link
            key={item.href}
            href={item.href}
            aria-current={active ? "page" : undefined}
            className={cn(
              "flex min-h-11 items-center gap-3 rounded-lg border-l-4 px-3 font-medium",
              active
                ? "border-primary-700 bg-primary-50 text-primary-800"
                : "border-transparent text-neutral-700 hover:bg-neutral-100",
            )}
          >
            {item.icon}
            {t(item.label)}
          </Link>
        );
      })}
    </nav>
  );
}
