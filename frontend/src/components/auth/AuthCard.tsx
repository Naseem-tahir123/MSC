import type { ReactNode } from "react";

/** Narrow centred column used by every auth page. */
export function AuthCard({ title, children }: { title: ReactNode; children: ReactNode }) {
  return (
    <div className="mx-auto flex w-full max-w-md flex-col gap-6 px-4 py-8 sm:py-12">
      <h1 className="text-2xl font-semibold text-neutral-900">{title}</h1>
      {children}
    </div>
  );
}
