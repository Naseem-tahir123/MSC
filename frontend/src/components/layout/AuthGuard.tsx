"use client";

import { usePathname, useRouter } from "next/navigation";
import { useEffect, type ReactNode } from "react";
import { Button, LoadingRegion } from "@/components/ui";
import { useMe } from "@/lib/auth/use-me";
import { t } from "@/lib/i18n";

/** Render member pages only with a live session; otherwise go to /login?next=<here>. */
export function AuthGuard({ children }: { children: ReactNode }) {
  const me = useMe();
  const router = useRouter();
  const pathname = usePathname();
  const unauthenticated = me.error?.status === 401;

  useEffect(() => {
    if (unauthenticated) router.replace(`/login?next=${encodeURIComponent(pathname)}`);
  }, [unauthenticated, pathname, router]);

  if (me.data) return children;
  if (me.error && !unauthenticated) {
    return (
      <div role="alert" className="flex flex-col items-start gap-3">
        <p>{me.error.status === 0 ? t("common.networkError") : t("common.genericError")}</p>
        <Button variant="secondary" onClick={() => me.refetch()}>
          {t("common.tryAgain")}
        </Button>
      </div>
    );
  }
  return <LoadingRegion />;
}
