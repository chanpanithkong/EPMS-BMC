import { NextRequest, NextResponse } from "next/server";

const LOCALES = ["en", "km", "zh"];

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;
  if (
    pathname.startsWith("/_next") ||
    pathname.startsWith("/api") ||
    pathname.startsWith("/health") ||
    pathname.includes(".")
  ) {
    return NextResponse.next();
  }

  const seg = pathname.split("/")[1];
  if (LOCALES.includes(seg)) {
    const stripped = pathname.slice(seg.length + 1) || "/";
    const url = request.nextUrl.clone();
    url.pathname = stripped;
    const res = NextResponse.rewrite(url);
    res.cookies.set("epms_locale", seg, { path: "/" });
    return res;
  }
  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!_next/static|_next/image|favicon.ico).*)"],
};
