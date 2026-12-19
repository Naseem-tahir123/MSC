import { MemberShell } from "@/components/layout/MemberShell";

// Member pages render only after the client confirms the session (AuthGuard withholds
// children until then), so the segment opts out of instant-navigation validation.
export const instant = false;

export default function MemberLayout({ children }: LayoutProps<"/">) {
  return <MemberShell>{children}</MemberShell>;
}
