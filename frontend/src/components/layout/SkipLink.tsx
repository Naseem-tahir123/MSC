import { t } from "@/lib/i18n";

export function SkipLink() {
  return (
    <a
      href="#main"
      className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:rounded-md focus:bg-white focus:px-4 focus:py-3 focus:text-primary-700"
    >
      {t("common.skipToContent")}
    </a>
  );
}
