"use client";

import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { Check, ChevronDown, Search, X } from "lucide-react";
import { tr } from "@/lib/i18n";

export function useDismissPopover(
  open: boolean,
  onClose: () => void,
  containerRef: React.RefObject<HTMLElement | null>
) {
  useEffect(() => {
    if (!open) return;
    const onPointerDown = (e: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        onClose();
      }
    };
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    document.addEventListener("mousedown", onPointerDown);
    document.addEventListener("keydown", onKeyDown, true);
    return () => {
      document.removeEventListener("mousedown", onPointerDown);
      document.removeEventListener("keydown", onKeyDown, true);
    };
  }, [open, onClose, containerRef]);
}

/* --- GMS Viewport Portal Tooltip (z-[140], never clips) --- */
export function Tooltip({
  content,
  children,
}: {
  content: string;
  children: React.ReactElement;
}) {
  const [visible, setVisible] = useState(false);
  const [pos, setPos] = useState({ top: 0, left: 0 });
  const triggerRef = useRef<HTMLSpanElement>(null);

  const show = () => {
    if (!triggerRef.current) return;
    const r = triggerRef.current.getBoundingClientRect();
    setPos({
      top: Math.max(8, r.top - 34),
      left: Math.min(window.innerWidth - 180, Math.max(8, r.left + r.width / 2)),
    });
    setVisible(true);
  };

  return (
    <span
      ref={triggerRef}
      onMouseEnter={show}
      onMouseLeave={() => setVisible(false)}
      className="inline-flex"
    >
      {children}
      {visible &&
        typeof document !== "undefined" &&
        createPortal(
          <div
            style={{ top: pos.top, left: pos.left, transform: "translateX(-50%)" }}
            className="fixed z-[140] pointer-events-none rounded-lg border border-border bg-fg px-2.5 py-1 text-xs font-medium text-bg shadow-lg whitespace-nowrap"
          >
            {tr(content)}
          </div>,
          document.body
        )}
    </span>
  );
}

/* --- Portal-rendered Searchable Select (z-[130], zero OS popups) --- */
export interface SelectOption {
  value: string;
  label: string;
}

export function Select({
  value,
  onChange,
  options,
  placeholder = "Select...",
  compact = false,
  searchable,
  className = "",
}: {
  value: string;
  onChange: (val: string) => void;
  options: SelectOption[];
  placeholder?: string;
  compact?: boolean;
  searchable?: boolean;
  className?: string;
}) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [rect, setRect] = useState<DOMRect | null>(null);
  const btnRef = useRef<HTMLButtonElement>(null);
  const menuRef = useRef<HTMLDivElement>(null);

  const showSearch = searchable ?? options.length >= 8;

  useLayoutEffect(() => {
    if (open && btnRef.current) {
      setRect(btnRef.current.getBoundingClientRect());
    }
  }, [open]);

  useEffect(() => {
    if (!open) return;
    const onDown = (e: MouseEvent) => {
      if (
        btnRef.current?.contains(e.target as Node) ||
        menuRef.current?.contains(e.target as Node)
      ) {
        return;
      }
      setOpen(false);
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpen(false);
    };
    document.addEventListener("mousedown", onDown);
    document.addEventListener("keydown", onKey, true);
    return () => {
      document.removeEventListener("mousedown", onDown);
      document.removeEventListener("keydown", onKey, true);
    };
  }, [open]);

  const filtered = query
    ? options.filter((o) => tr(o.label).toLowerCase().includes(query.toLowerCase()))
    : options;
  const selected = options.find((o) => o.value === value);

  return (
    <>
      <button
        ref={btnRef}
        type="button"
        onClick={() => setOpen((v) => !v)}
        className={`flex items-center justify-between gap-2 rounded-lg border border-border bg-surface text-left text-fg hover:border-primary/50 transition ${
          compact ? "h-8 px-2.5 text-xs" : "h-9 px-3 text-sm"
        } ${className}`}
      >
        <span className="truncate khmer-safe">
          {selected ? tr(selected.label) : tr(placeholder)}
        </span>
        <ChevronDown className="h-3.5 w-3.5 text-fg-muted shrink-0" />
      </button>
      {open &&
        rect &&
        typeof document !== "undefined" &&
        createPortal(
          <div
            ref={menuRef}
            style={{
              top: Math.min(window.innerHeight - 240, rect.bottom + 4),
              left: rect.left,
              minWidth: Math.max(rect.width, 160),
            }}
            className="fixed z-[130] max-h-64 overflow-hidden rounded-xl border border-border bg-card shadow-2xl flex flex-col"
          >
            {showSearch && (
              <div className="flex items-center gap-1.5 border-b border-border px-2.5 py-1.5">
                <Search className="h-3.5 w-3.5 text-fg-muted shrink-0" />
                <input
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder={tr("Search")}
                  className="w-full bg-transparent text-xs text-fg outline-none"
                  autoFocus
                />
              </div>
            )}
            <div className="overflow-y-auto p-1">
              {filtered.map((opt) => (
                <button
                  key={opt.value}
                  type="button"
                  onClick={() => {
                    onChange(opt.value);
                    setOpen(false);
                    setQuery("");
                  }}
                  className={`flex w-full items-center justify-between rounded-lg px-2.5 py-1.5 text-xs transition khmer-safe ${
                    opt.value === value
                      ? "bg-accent text-primary font-semibold"
                      : "text-fg hover:bg-muted-bg"
                  }`}
                >
                  <span className="truncate">{tr(opt.label)}</span>
                  {opt.value === value && <Check className="h-3.5 w-3.5 shrink-0" />}
                </button>
              ))}
              {filtered.length === 0 && (
                <div className="px-3 py-2 text-xs text-fg-muted">No matches</div>
              )}
            </div>
          </div>,
          document.body
        )}
    </>
  );
}

/* --- PageHeader --- */
export function PageHeader({
  icon,
  title,
  subtitle,
  action,
}: {
  icon?: React.ReactNode;
  title: string;
  subtitle?: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-4">
      <div className="flex items-center gap-3 min-w-0">
        {icon && (
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-accent text-primary">
            {icon}
          </div>
        )}
        <div className="min-w-0">
          <h1 className="truncate text-xl font-semibold tracking-tight text-fg khmer-safe">
            {tr(title)}
          </h1>
          {subtitle && (
            <p className="truncate text-xs text-fg-muted khmer-safe">{tr(subtitle)}</p>
          )}
        </div>
      </div>
      {action && <div className="flex items-center gap-2 shrink-0">{action}</div>}
    </div>
  );
}

/* --- StatCard --- */
export function StatCard({
  label,
  value,
  subvalue,
  icon,
  tone = "primary",
}: {
  label: string;
  value: string | number;
  subvalue?: string;
  icon?: React.ReactNode;
  tone?: "primary" | "success" | "warning" | "danger" | "info";
}) {
  const toneCls = {
    primary: "bg-accent text-primary",
    success: "bg-success-soft text-success",
    warning: "bg-warning-soft text-warning",
    danger: "bg-danger-soft text-danger",
    info: "bg-info-soft text-info",
  }[tone];

  return (
    <div className="rounded-2xl border border-border bg-card p-4 shadow-xs hover:border-primary/30 transition">
      <div className="flex items-start justify-between gap-2">
        <span className="text-xs font-medium text-fg-muted khmer-safe">{tr(label)}</span>
        {icon && (
          <span className={`flex h-8 w-8 items-center justify-center rounded-lg ${toneCls}`}>
            {icon}
          </span>
        )}
      </div>
      <div className="mt-2 text-2xl font-bold tracking-tight text-fg tabular-nums">
        {value}
      </div>
      {subvalue && (
        <div className="mt-1 text-xs text-fg-muted tabular-nums khmer-safe">{tr(subvalue)}</div>
      )}
    </div>
  );
}

/* --- Section --- */
export function Section({
  title,
  description,
  actions,
  flush = false,
  children,
}: {
  title: string;
  description?: string;
  actions?: React.ReactNode;
  flush?: boolean;
  children: React.ReactNode;
}) {
  return (
    <section className="rounded-2xl border border-border bg-card shadow-xs overflow-hidden">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border px-5 py-3.5">
        <div>
          <h2 className="text-sm font-semibold text-fg khmer-safe">{tr(title)}</h2>
          {description && (
            <p className="text-xs text-fg-muted khmer-safe">{tr(description)}</p>
          )}
        </div>
        {actions && <div className="flex items-center gap-2">{actions}</div>}
      </div>
      <div className={flush ? "" : "p-5"}>{children}</div>
    </section>
  );
}

/* --- Semantic Badge --- */
export function Badge({
  children,
  tone = "neutral",
  dot = false,
}: {
  children: React.ReactNode;
  tone?: "neutral" | "success" | "warning" | "danger" | "info" | "primary";
  dot?: boolean;
}) {
  const cls = {
    neutral: "border-border bg-muted-bg text-fg-muted",
    success: "border-success/25 bg-success-soft text-success",
    warning: "border-warning/30 bg-warning-soft text-warning",
    danger: "border-danger/25 bg-danger-soft text-danger",
    info: "border-info/25 bg-info-soft text-info",
    primary: "border-primary/25 bg-accent text-primary",
  }[tone];
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[11px] font-semibold whitespace-nowrap ${cls}`}
    >
      {dot && <span className="h-1.5 w-1.5 rounded-full bg-current" />}
      {typeof children === "string" ? tr(children) : children}
    </span>
  );
}

export function statusTone(status: string | null | undefined): "success" | "warning" | "danger" | "info" | "neutral" {
  const s = (status || "").toUpperCase();
  if (["ACTIVE", "POSTED", "APPROVED", "AVAILABLE", "DELIVERED", "PAID", "PAIRED", "BALANCED", "UP", "OK"].includes(s)) return "success";
  if (["OPEN", "PENDING", "IN_TRANSIT", "IN_REPAIR", "IN_REVIEW", "PENDING_REVIEW", "HELD", "DEMO"].includes(s)) return "warning";
  if (["QUARANTINED", "VOIDED", "REJECTED", "DECLINED", "SUSPENDED", "REVOKED", "DISABLED", "DISPUTED", "REORDER"].includes(s)) return "danger";
  if (["SOLD", "CLOSED", "SUBMITTED", "ISSUED"].includes(s)) return "info";
  return "neutral";
}

/* --- Button & Input --- */
export function Button({
  variant = "primary",
  className = "",
  children,
  ...props
}: React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary" | "danger" | "ghost";
}) {
  const styles = {
    primary: "bg-primary text-primary-fg hover:opacity-95 border-transparent",
    secondary: "bg-surface text-fg border-border hover:bg-muted-bg",
    danger: "bg-danger-soft text-danger border-danger/30 hover:opacity-90",
    ghost: "bg-transparent text-fg-muted border-transparent hover:bg-muted-bg hover:text-fg",
  }[variant];
  return (
    <button
      {...props}
      className={`inline-flex h-9 items-center justify-center gap-1.5 rounded-lg border px-3.5 text-xs font-semibold whitespace-nowrap shrink-0 transition disabled:opacity-50 cursor-pointer ${styles} ${className}`}
    >
      {children}
    </button>
  );
}

export function Input({
  placeholder,
  className = "",
  ...props
}: React.InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      {...props}
      placeholder={placeholder ? tr(placeholder) : undefined}
      className={`h-9 w-full rounded-lg border border-border bg-surface px-3 text-sm text-fg placeholder:text-fg-muted focus:border-primary focus:outline-none transition ${className}`}
    />
  );
}

/* --- Modal --- */
export function Modal({
  open,
  onClose,
  title,
  children,
}: {
  open: boolean;
  onClose: () => void;
  title: string;
  children: React.ReactNode;
}) {
  if (!open || typeof document === "undefined") return null;
  return createPortal(
    <div className="fixed inset-0 z-[120] flex items-center justify-center bg-black/50 p-4 backdrop-blur-[2px]">
      <div className="w-full max-w-lg rounded-2xl border border-border bg-card shadow-2xl overflow-hidden">
        <div className="flex items-center justify-between border-b border-border px-5 py-3.5">
          <h3 className="text-sm font-semibold text-fg khmer-safe">{tr(title)}</h3>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg p-1 text-fg-muted hover:bg-muted-bg hover:text-fg"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
        <div className="p-5 max-h-[75vh] overflow-y-auto">{children}</div>
      </div>
    </div>,
    document.body
  );
}

/* --- PaginationBar (uses Portal Select, never OS <select>) --- */
export function PaginationBar({
  page,
  totalPages,
  total,
  pageSize,
  onPageChange,
  onPageSizeChange,
}: {
  page: number;
  totalPages: number;
  total: number;
  pageSize: number;
  onPageChange: (p: number) => void;
  onPageSizeChange: (ps: number) => void;
}) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-3 border-t border-border px-5 py-3 text-xs text-fg-muted">
      <div className="tabular-nums">
        Page <strong className="text-fg">{page}</strong> / {totalPages} ({total} records)
      </div>
      <div className="flex items-center gap-2">
        <Select
          compact
          value={String(pageSize)}
          onChange={(v) => onPageSizeChange(Number(v))}
          options={[
            { value: "10", label: "10 / page" },
            { value: "25", label: "25 / page" },
            { value: "50", label: "50 / page" },
          ]}
        />
        <Button variant="secondary" disabled={page <= 1} onClick={() => onPageChange(page - 1)}>
          Prev
        </Button>
        <Button variant="secondary" disabled={page >= totalPages} onClick={() => onPageChange(page + 1)}>
          Next
        </Button>
      </div>
    </div>
  );
}
