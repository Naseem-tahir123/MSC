import { NextResponse, type NextRequest } from "next/server";

// Optimistic check only: no Django session cookie means no session, so skip straight to
// login. The member layout still verifies the session against /api/v1/me.
export function proxy(request: NextRequest) {
  if (request.cookies.has("sessionid")) return NextResponse.next();
  const login = new URL("/login", request.url);
  login.searchParams.set("next", request.nextUrl.pathname + request.nextUrl.search);
  return NextResponse.redirect(login);
}

export const config = {
  matcher: ["/home", "/more", "/account/:path*"],
};
