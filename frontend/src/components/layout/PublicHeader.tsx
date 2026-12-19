import Link from "next/link";
import { buttonClasses } from "@/components/ui";
import { t } from "@/lib/i18n";

export function PublicHeader() {
  return (
    <header className="border-b border-neutral-200 bg-white">
      <div className="mx-auto flex max-w-5xl items-center justify-between gap-3 px-4 py-2">
        <Link
          href="/"
          className="flex min-h-11 items-center text-lg font-bold text-primary-700"
        >
          <span className="sm:hidden">{t("common.appShortName")}</span>
          <span className="hidden sm:inline">{t("common.appName")}</span>
        </Link>
        <nav aria-label={t("nav.main")} className="flex items-center gap-2">
          <Link href="/login" className={buttonClasses("ghost")}>
            {t("nav.login")}
          </Link>
          <Link href="/register" className={buttonClasses("primary")}>
            {t("nav.register")}
          </Link>
        </nav>
      </div>
    </header>
  );
}
