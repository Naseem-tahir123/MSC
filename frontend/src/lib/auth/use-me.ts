"use client";

import { useQuery } from "@tanstack/react-query";
import { ApiError, apiFetch } from "@/lib/api/client";
import type { Me } from "./types";

export const ME_QUERY_KEY = ["me"] as const;

/** The signed-in user. `error.status === 401` means there is no session. */
export function useMe() {
  return useQuery<Me, ApiError>({
    queryKey: ME_QUERY_KEY,
    queryFn: () => apiFetch<Me>("/me"),
    retry: (count, error) => error.status !== 401 && count < 1,
    staleTime: 60_000,
  });
}

/** Whether the user holds a permission code; menus hide (not disable) what fails this. */
export function can(me: Me | undefined, permission: string): boolean {
  return Boolean(me?.permissions.includes(permission));
}
