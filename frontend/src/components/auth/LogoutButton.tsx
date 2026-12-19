"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { Button, useToast } from "@/components/ui";
import { apiFetch } from "@/lib/api/client";
import { t } from "@/lib/i18n";

export function LogoutButton() {
  const router = useRouter();
  const queryClient = useQueryClient();
  const toast = useToast();
  const logout = useMutation({
    mutationFn: () => apiFetch<void>("/auth/logout", { method: "POST" }),
    onSettled: () => {
      queryClient.clear();
      router.replace("/login");
    },
    onError: () => toast(t("common.genericError"), "danger"),
  });
  return (
    <Button variant="secondary" full loading={logout.isPending} onClick={() => logout.mutate()}>
      {t("nav.logout")}
    </Button>
  );
}
