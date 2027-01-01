"use client";

import React, { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  BarChart3,
  Bell,
  Building2,
  Check,
  ChevronDown,
  LayoutDashboard,
  LogOut,
  Maximize2,
  Moon,
  PanelLeft,
  Plus,
  Search,
  Settings,
  ShoppingCart,
  Smartphone,
  Sun,
  User as UserIcon,
} from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { LanguageSwitcher } from "@/components/language-switcher";
import { Badge, Modal, Tooltip, useDismissPopover } from "@/components/ui";
import { apiFetch } from "@/lib/api";
import { tr } from "@/lib/i18n";
import { NAV_GROUPS } from "@/lib/ops-catalog";

interface NotifItem {
  id: string;
  severity: string;
  title: string;
  message: string;
  link?: string | null;
  is_read: boolean;
}

const ACCENTS = [
  { id: "blue", color: "#2563eb" },
  { id: "emerald", color: "#059669" },
  { id: "violet", color: "#7c3aed" },
  { id: "amber", color: "#d97706" },
  { id: "rose", color: "#e11d48" },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const { user, merchant, outlets, activeOutlet, fxUsdKhr, setOutlet, can, logout, locale } = useAuth();
  const pathname = usePathname();
  const router = useRouter();

  const [collapsed, setCollapsed] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [quickOpen, setQuickOpen] = useState(false);
  const [branchOpen, setBranchOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [userOpen, setUserOpen] = useState(false);
  const [notifs, setNotifs] = useState<NotifItem[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [theme, setTheme] = useState<"light" | "dark">("light");
  const [fontSize, setFontSize] = useState<string>("md");

  const sidebarScrollRef = useRef<HTMLDivElement>(null);
  const quickRef = useRef<HTMLDivElement>(null);
  const branchRef = useRef<HTMLDivElement>(null);
  const notifRef = useRef<HTMLDivElement>(null);
  const userRef = useRef<HTMLDivElement>(null);

  useDismissPopover(quickOpen, () => setQuickOpen(false), quickRef);
  useDismissPopover(branchOpen, () => setBranchOpen(false), branchRef);
  useDismissPopover(notifOpen, () => setNotifOpen(false), notifRef);
  useDismissPopover(userOpen, () => setUserOpen(false), userRef);

  // Restore sidebar scroll position across navigation
  useEffect(() => {
    const saved = sessionStorage.getItem("epms_sidebar_scroll");
    if (saved && sidebarScrollRef.current) {
      sidebarScrollRef.current.scrollTop = Number(saved);
    }
  }, [pathname]);

  useEffect(() => {
    setTheme(document.documentElement.classList.contains("dark") ? "dark" : "light");
    setFontSize(document.documentElement.getAttribute("data-font-size") || "md");
  }, []);

  // Ctrl+K Global Search shortcut
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setSearchOpen((v) => !v);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  useEffect(() => {
    if (!user) return;
    apiFetch<{ items: NotifItem[]; unread_count: number }>("/notifications")
      .then((res) => {
        setNotifs(res.items || []);
        setUnreadCount(res.unread_count || 0);
      })
      .catch(() => {});
  }, [user]);

  const applyTheme = (mode: "light" | "dark") => {
    setTheme(mode);
    localStorage.setItem("epms_theme", mode);
    document.documentElement.classList.toggle("dark", mode === "dark");
  };

  const applyAccent = (accent: string) => {
    localStorage.setItem("epms_accent", accent);
    document.documentElement.setAttribute("data-accent", accent);
  };

  const applyFontSize = (sz: string) => {
    setFontSize(sz);
    localStorage.setItem("epms_font_size", sz);
    document.documentElement.setAttribute("data-font-size", sz);
  };

  const markAllRead = async () => {
    await apiFetch("/notifications/mark-all-read", { method: "POST" }).catch(() => {});
    setNotifs((prev) => prev.map((n) => ({ ...n, is_read: true })));
    setUnreadCount(0);
  };

  const allNavLinks = [
    { label: "Dashboard", href: "/dashboard" },
    { label: "Reports", href: "/reports" },
    { label: "Settings", href: "/settings" },
    { label: "My Account", href: "/account" },
    ...NAV_GROUPS.flatMap((g) => g.items),
  ];

  const searchResults = searchQuery
    ? allNavLinks.filter((l) => tr(l.label).toLowerCase().includes(searchQuery.toLowerCase()))
    : allNavLinks.slice(0, 8);

  const initials = (user?.full_name || "U")
    .split(" ")
    .map((w) => w[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();

  return (
    <div className="flex min-h-screen bg-bg text-fg">
      {/* Sticky 100vh Collapsible Sidebar */}
      <aside
        className={`sticky top-0 h-screen shrink-0 border-r border-border bg-surface flex flex-col transition-all duration-200 ${
          collapsed ? "w-[68px]" : "w-64"
        }`}
      >
        <div className="flex h-14 items-center gap-2.5 border-b border-border px-3.5 shrink-0">
          <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-primary text-primary-fg">
            <Smartphone className="h-4 w-4" />
          </div>
          {!collapsed && (
            <div className="min-w-0">
              <div className="truncate text-sm font-bold tracking-tight text-fg">EPMS-BMC</div>
              <div className="truncate text-[10px] text-fg-muted">
                {locale === "km" && merchant?.name_km ? merchant.name_km : "Electronics & Phone POS"}
              </div>
            </div>
          )}
        </div>

        {/* Scroll-preserved Nav Area */}
        <div
          ref={sidebarScrollRef}
          onScroll={(e) => sessionStorage.setItem("epms_sidebar_scroll", String(e.currentTarget.scrollTop))}
          className="flex-1 overflow-y-auto px-2.5 py-3 space-y-4"
        >
          <div className="space-y-1">
            {[
              { label: "Dashboard", href: "/dashboard", icon: <LayoutDashboard className="h-4 w-4 shrink-0" /> },
              { label: "Counter Checkout", href: "/pos/workspace", icon: <ShoppingCart className="h-4 w-4 shrink-0" /> },
              { label: "Reports", href: "/reports", icon: <BarChart3 className="h-4 w-4 shrink-0" /> },
              { label: "Settings", href: "/settings", icon: <Settings className="h-4 w-4 shrink-0" /> },
            ].map((item) => {
              const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
              const linkEl = (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`flex items-center gap-2.5 rounded-xl px-2.5 py-2 text-xs font-medium transition khmer-safe ${
                    active ? "bg-accent text-primary font-semibold" : "text-fg-muted hover:bg-muted-bg hover:text-fg"
                  }`}
                >
                  {item.icon}
                  {!collapsed && <span className="truncate">{tr(item.label)}</span>}
                </Link>
              );
              return collapsed ? <Tooltip key={item.href} content={item.label}>{linkEl}</Tooltip> : linkEl;
            })}
          </div>

          {!collapsed &&
            NAV_GROUPS.filter((g) => can(g.module, "view")).map((group) => (
              <div key={group.label} className="space-y-1">
                <div className="px-2.5 text-[10px] font-bold uppercase tracking-wider text-fg-muted">
                  {tr(group.label)}
                </div>
                {group.items.map((item) => {
                  const active = pathname === item.href;
                  return (
                    <Link
                      key={item.href}
                      href={item.href}
                      className={`flex items-center justify-between rounded-lg px-2.5 py-1.5 text-xs transition khmer-safe ${
                        active
                          ? "bg-accent text-primary font-semibold"
                          : "text-fg-muted hover:bg-muted-bg hover:text-fg"
                      }`}
                    >
                      <span className="truncate">{tr(item.label)}</span>
                      {item.badge && <Badge tone="primary">{item.badge}</Badge>}
                    </Link>
                  );
                })}
              </div>
            ))}
        </div>

        {/* Bottom-of-Sidebar User Identity / Role / Outlet Card */}
        <div className="border-t border-border p-2.5 shrink-0">
          <Link
            href="/account"
            className="flex items-center gap-2.5 rounded-xl p-1.5 hover:bg-muted-bg transition"
          >
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-primary text-xs font-bold text-primary-fg">
              {initials}
            </div>
            {!collapsed && (
              <div className="min-w-0 flex-1">
                <div className="truncate text-xs font-semibold text-fg">{user?.full_name || "Staff"}</div>
                <div className="flex items-center gap-1.5 text-[10px] text-fg-muted">
                  <span className="font-bold text-primary">{user?.role_code}</span>
                  <span>·</span>
                  <span className="truncate">{activeOutlet?.code || "PP01"}</span>
                </div>
              </div>
            )}
          </Link>
        </div>
      </aside>

      {/* Main Column */}
      <div className="flex min-w-0 flex-1 flex-col">
        {/* Single-Line Top Header */}
        <header className="sticky top-0 z-30 flex h-14 items-center justify-between gap-2 border-b border-border bg-surface/90 px-4 backdrop-blur-md">
          <div className="flex items-center gap-2 min-w-0">
            <Tooltip content="Toggle Sidebar">
              <button
                type="button"
                onClick={() => setCollapsed((v) => !v)}
                className="flex h-9 w-9 items-center justify-center rounded-lg border border-border bg-surface text-fg-muted hover:bg-muted-bg hover:text-fg shrink-0"
                aria-label="Toggle sidebar"
              >
                <PanelLeft className="h-4 w-4" />
              </button>
            </Tooltip>

            <button
              type="button"
              onClick={() => setSearchOpen(true)}
              className="flex h-9 items-center gap-2 rounded-lg border border-border bg-muted-bg/60 px-3 text-xs text-fg-muted hover:border-primary/40 whitespace-nowrap shrink-0"
            >
              <Search className="h-3.5 w-3.5 shrink-0" />
              <span className="hidden sm:inline">{tr("Search")}...</span>
              <kbd className="hidden xl:inline rounded border border-border bg-surface px-1.5 py-0.5 text-[10px] font-semibold">
                Ctrl+K
              </kbd>
            </button>
          </div>

          <div className="flex items-center gap-2 shrink-0">
            {/* Quick Create (+) */}
            <div ref={quickRef} className="relative shrink-0">
              <Tooltip content="Quick Create">
                <button
                  type="button"
                  onClick={() => setQuickOpen((v) => !v)}
                  className="flex h-9 w-9 items-center justify-center rounded-full bg-primary text-primary-fg hover:opacity-90 shrink-0"
                  aria-label="Quick Create"
                >
                  <Plus className="h-4 w-4" />
                </button>
              </Tooltip>
              {quickOpen && (
                <div className="absolute right-0 mt-1.5 w-52 rounded-xl border border-border bg-card p-1.5 shadow-xl z-[130]">
                  {[
                    { label: "Counter Checkout", href: "/pos/workspace" },
                    { label: "Unit History", href: "/dev/workspace" },
                    { label: "Coverage Review", href: "/war/workspace" },
                    { label: "Trade-in Settlement", href: "/trd/workspace" },
                    { label: "Service Collection", href: "/rep/workspace" },
                    { label: "Shift Review", href: "/fin/workspace" },
                  ].map((q) => (
                    <button
                      key={q.href}
                      type="button"
                      onClick={() => {
                        setQuickOpen(false);
                        router.push(q.href);
                      }}
                      className="flex w-full items-center rounded-lg px-2.5 py-2 text-xs text-fg hover:bg-muted-bg khmer-safe"
                    >
                      {tr(q.label)}
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* Custom BranchSwitcher Pill */}
            <div ref={branchRef} className="relative shrink-0">
              <button
                type="button"
                onClick={() => setBranchOpen((v) => !v)}
                className="flex h-9 items-center gap-1.5 rounded-full border border-border bg-surface px-3 text-xs font-medium text-fg hover:bg-muted-bg whitespace-nowrap shrink-0"
              >
                <Building2 className="h-3.5 w-3.5 text-primary shrink-0" />
                <span className="rounded bg-accent px-1.5 py-0.5 text-[10px] font-bold text-primary">
                  {activeOutlet?.code || "PP01"}
                </span>
                <span className="hidden md:inline max-w-[130px] truncate khmer-safe">
                  {locale === "km" && activeOutlet?.display_name_km
                    ? activeOutlet.display_name_km
                    : activeOutlet?.display_name || "Phnom Penh"}
                </span>
                <ChevronDown className="h-3.5 w-3.5 text-fg-muted" />
              </button>
              {branchOpen && (
                <div
                  role="listbox"
                  className="absolute right-0 mt-1.5 w-64 rounded-xl border border-border bg-card p-1.5 shadow-xl z-[130]"
                >
                  {outlets.map((o) => (
                    <button
                      key={o.id}
                      type="button"
                      onClick={() => {
                        setOutlet(o.id);
                        setBranchOpen(false);
                      }}
                      className="flex w-full items-center justify-between rounded-lg px-2.5 py-2 text-xs text-fg hover:bg-muted-bg khmer-safe"
                    >
                      <span className="flex items-center gap-2 truncate">
                        <span className="rounded bg-accent px-1.5 py-0.5 text-[10px] font-bold text-primary">
                          {o.code}
                        </span>
                        <span className="truncate">
                          {locale === "km" && o.display_name_km ? o.display_name_km : o.display_name}
                        </span>
                      </span>
                      {activeOutlet?.id === o.id && <Check className="h-3.5 w-3.5 text-primary shrink-0" />}
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* Active FX Pill */}
            <div className="hidden lg:flex h-9 items-center rounded-full border border-border bg-muted-bg/60 px-3 text-xs font-semibold tabular-nums whitespace-nowrap shrink-0">
              $1 = ៛{Math.round(fxUsdKhr).toLocaleString("en-US")}
            </div>

            {/* SVG Country Flag Language Dropdown */}
            <LanguageSwitcher />

            {/* Notifications Dropdown */}
            <div ref={notifRef} className="relative shrink-0">
              <Tooltip content="Notifications">
                <button
                  type="button"
                  onClick={() => setNotifOpen((v) => !v)}
                  className="relative flex h-9 w-9 items-center justify-center rounded-full border border-border bg-surface text-fg-muted hover:bg-muted-bg hover:text-fg shrink-0"
                  aria-label="Notifications"
                >
                  <Bell className="h-4 w-4" />
                  {unreadCount > 0 && (
                    <span className="absolute -right-0.5 -top-0.5 flex h-4 min-w-4 items-center justify-center rounded-full bg-danger px-1 text-[10px] font-bold text-white">
                      {unreadCount}
                    </span>
                  )}
                </button>
              </Tooltip>
              {notifOpen && (
                <div className="absolute right-0 mt-1.5 w-80 rounded-2xl border border-border bg-card shadow-2xl z-[130] overflow-hidden">
                  <div className="flex items-center justify-between border-b border-border px-3.5 py-2.5">
                    <span className="text-xs font-semibold text-fg">{tr("Notifications")}</span>
                    <button
                      type="button"
                      onClick={markAllRead}
                      className="text-[11px] font-medium text-primary hover:underline"
                    >
                      {tr("Mark all read")}
                    </button>
                  </div>
                  <div className="max-h-72 overflow-y-auto divide-y divide-border">
                    {notifs.map((n) => (
                      <button
                        key={n.id}
                        type="button"
                        onClick={() => {
                          setNotifOpen(false);
                          if (n.link) router.push(n.link);
                        }}
                        className={`block w-full text-left px-3.5 py-2.5 hover:bg-muted-bg transition ${
                          n.is_read ? "opacity-70" : ""
                        }`}
                      >
                        <div className="text-xs font-semibold text-fg">{n.title}</div>
                        <div className="mt-0.5 text-[11px] text-fg-muted">{n.message}</div>
                      </button>
                    ))}
                    {notifs.length === 0 && (
                      <div className="p-4 text-center text-xs text-fg-muted">No notifications</div>
                    )}
                  </div>
                </div>
              )}
            </div>

            {/* User Menu */}
            <div ref={userRef} className="relative shrink-0">
              <button
                type="button"
                onClick={() => setUserOpen((v) => !v)}
                className="flex h-9 items-center gap-2 rounded-full border border-border bg-surface pl-1 pr-2.5 text-xs font-medium text-fg hover:bg-muted-bg whitespace-nowrap shrink-0"
              >
                <span className="flex h-7 w-7 items-center justify-center rounded-full bg-primary text-[11px] font-bold text-primary-fg">
                  {initials}
                </span>
                <ChevronDown className="h-3.5 w-3.5 text-fg-muted" />
              </button>
              {userOpen && (
                <div className="absolute right-0 mt-1.5 w-64 rounded-2xl border border-border bg-card p-3 shadow-2xl z-[130] space-y-3">
                  <div>
                    <div className="text-xs font-semibold text-fg">{user?.full_name}</div>
                    <div className="text-[11px] text-fg-muted">{user?.email || user?.login_name}</div>
                  </div>
                  <div className="border-t border-border pt-2.5 space-y-2">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-fg-muted">{tr("Theme")}</span>
                      <div className="flex gap-1">
                        <button
                          type="button"
                          onClick={() => applyTheme("light")}
                          className={`flex items-center gap-1 rounded-md px-2 py-1 text-[11px] ${
                            theme === "light" ? "bg-accent text-primary font-semibold" : "text-fg-muted"
                          }`}
                        >
                          <Sun className="h-3 w-3" /> {tr("Light")}
                        </button>
                        <button
                          type="button"
                          onClick={() => applyTheme("dark")}
                          className={`flex items-center gap-1 rounded-md px-2 py-1 text-[11px] ${
                            theme === "dark" ? "bg-accent text-primary font-semibold" : "text-fg-muted"
                          }`}
                        >
                          <Moon className="h-3 w-3" /> {tr("Dark")}
                        </button>
                      </div>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-fg-muted">Accent</span>
                      <div className="flex gap-1.5">
                        {ACCENTS.map((a) => (
                          <button
                            key={a.id}
                            type="button"
                            onClick={() => applyAccent(a.id)}
                            style={{ backgroundColor: a.color }}
                            className="h-4 w-4 rounded-full ring-1 ring-border"
                            aria-label={a.id}
                          />
                        ))}
                      </div>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-fg-muted">{tr("Font Size")}</span>
                      <div className="flex gap-1">
                        {["sm", "md", "lg", "xl"].map((sz) => (
                          <button
                            key={sz}
                            type="button"
                            onClick={() => applyFontSize(sz)}
                            className={`rounded px-1.5 py-0.5 text-[11px] uppercase ${
                              fontSize === sz ? "bg-accent text-primary font-bold" : "text-fg-muted"
                            }`}
                          >
                            {sz}
                          </button>
                        ))}
                      </div>
                    </div>
                  </div>
                  <div className="border-t border-border pt-2 space-y-1">
                    <button
                      type="button"
                      onClick={() => {
                        if (!document.fullscreenElement) document.documentElement.requestFullscreen().catch(() => {});
                        else document.exitFullscreen().catch(() => {});
                        setUserOpen(false);
                      }}
                      className="flex w-full items-center gap-2 rounded-lg px-2 py-1.5 text-xs text-fg hover:bg-muted-bg"
                    >
                      <Maximize2 className="h-3.5 w-3.5 text-fg-muted" /> {tr("Fullscreen")}
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        setUserOpen(false);
                        router.push("/account");
                      }}
                      className="flex w-full items-center gap-2 rounded-lg px-2 py-1.5 text-xs text-fg hover:bg-muted-bg"
                    >
                      <UserIcon className="h-3.5 w-3.5 text-fg-muted" /> {tr("My Account")}
                    </button>
                    <button
                      type="button"
                      onClick={logout}
                      className="flex w-full items-center gap-2 rounded-lg px-2 py-1.5 text-xs text-danger hover:bg-danger-soft"
                    >
                      <LogOut className="h-3.5 w-3.5" /> {tr("Sign Out")}
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </header>

        <main className="flex-1 p-5 md:p-6 max-w-[1600px] w-full mx-auto">{children}</main>
      </div>

      {/* Global Search Modal (Ctrl+K) */}
      <Modal open={searchOpen} onClose={() => setSearchOpen(false)} title="Search">
        <div className="space-y-3">
          <input
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder={tr("Search")}
            className="h-10 w-full rounded-xl border border-border bg-surface px-3 text-sm text-fg outline-none focus:border-primary"
            autoFocus
          />
          <div className="max-h-64 overflow-y-auto divide-y divide-border rounded-xl border border-border">
            {searchResults.map((r) => (
              <button
                key={r.href}
                type="button"
                onClick={() => {
                  setSearchOpen(false);
                  setSearchQuery("");
                  router.push(r.href);
                }}
                className="flex w-full items-center justify-between px-3.5 py-2.5 text-xs text-fg hover:bg-muted-bg khmer-safe"
              >
                <span className="font-medium">{tr(r.label)}</span>
                <span className="text-[11px] text-fg-muted">{r.href}</span>
              </button>
            ))}
          </div>
        </div>
      </Modal>
    </div>
  );
}
