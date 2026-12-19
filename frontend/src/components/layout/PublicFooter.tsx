import { cacheLife } from "next/cache";
import { t } from "@/lib/i18n";

export async function PublicFooter() {
  "use cache";
  cacheLife("days");
  const year = new Date().getFullYear();
  return (
    <footer className="border-t border-neutral-200 bg-neutral-50">
      <div className="mx-auto max-w-5xl px-4 py-6 text-sm text-neutral-600">
        {t("footer.rights", { year })}
      </div>
    </footer>
  );
}
