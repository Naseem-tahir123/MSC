import { cn } from "@/lib/cn";
import { t } from "@/lib/i18n";

/** Grey placeholder block. Pair with <LoadingRegion> so screen readers hear "Loading…". */
export function Skeleton({ className }: { className?: string }) {
  return (
    <div aria-hidden="true" className={cn("animate-pulse rounded-md bg-neutral-200", className)} />
  );
}

export function LoadingRegion({ lines = 3 }: { lines?: number }) {
  return (
    <div role="status" className="flex flex-col gap-3">
      <span className="sr-only">{t("common.loading")}</span>
      {Array.from({ length: lines }, (_, i) => (
        <Skeleton key={i} className={i === 0 ? "h-6 w-2/3" : "h-4 w-full"} />
      ))}
    </div>
  );
}
