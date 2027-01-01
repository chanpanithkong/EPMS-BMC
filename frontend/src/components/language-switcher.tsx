"use client";

import React, { useRef, useState } from "react";
import { Check, ChevronDown } from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { useDismissPopover } from "@/components/ui";
import { Locale } from "@/lib/i18n";

function FlagIcon({ locale }: { locale: Locale }) {
  if (locale === "km") {
    return (
      <svg viewBox="0 0 24 16" className="h-4 w-6 rounded-[2px] border border-border/60 shrink-0" aria-hidden="true">
        <rect width="24" height="16" fill="#032EA1" />
        <rect y="4" width="24" height="8" fill="#E00025" />
        <path d="M9 11h6v-1.2h-.8V8.2L12 6.4 9.8 8.2v1.6H9V11z" fill="#FFFFFF" />
      </svg>
    );
  }
  if (locale === "zh") {
    return (
      <svg viewBox="0 0 24 16" className="h-4 w-6 rounded-[2px] border border-border/60 shrink-0" aria-hidden="true">
        <rect width="24" height="16" fill="#DE2910" />
        <circle cx="5.2" cy="4.8" r="1.7" fill="#FFDE00" />
        <circle cx="9" cy="2.6" r="0.55" fill="#FFDE00" />
        <circle cx="10.2" cy="4.4" r="0.55" fill="#FFDE00" />
        <circle cx="10" cy="6.6" r="0.55" fill="#FFDE00" />
        <circle cx="8.6" cy="8.1" r="0.55" fill="#FFDE00" />
      </svg>
    );
  }
  return (
    <svg viewBox="0 0 24 16" className="h-4 w-6 rounded-[2px] border border-border/60 shrink-0" aria-hidden="true">
      <rect width="24" height="16" fill="#012169" />
      <path d="M0 0l24 16M24 0L0 16" stroke="#FFFFFF" strokeWidth="2.8" />
      <path d="M0 0l24 16M24 0L0 16" stroke="#C8102E" strokeWidth="1.2" />
      <path d="M12 0v16M0 8h24" stroke="#FFFFFF" strokeWidth="4.4" />
      <path d="M12 0v16M0 8h24" stroke="#C8102E" strokeWidth="2.4" />
    </svg>
  );
}

const OPTIONS: { code: Locale; short: string; label: string }[] = [
  { code: "en", short: "EN", label: "English" },
  { code: "km", short: "KM", label: "ភាសាខ្មែរ" },
  { code: "zh", short: "ZH", label: "中文" },
];

export function LanguageSwitcher() {
  const { locale, setLocale } = useAuth();
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  useDismissPopover(open, () => setOpen(false), ref);

  const current = OPTIONS.find((o) => o.code === locale) || OPTIONS[0];

  return (
    <div ref={ref} className="relative shrink-0">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        className="flex h-9 items-center gap-1.5 rounded-full border border-border bg-surface px-2.5 text-xs font-medium text-fg hover:bg-muted-bg whitespace-nowrap shrink-0 transition"
        aria-label="Language"
      >
        <FlagIcon locale={current.code} />
        <span>{current.short}</span>
        <ChevronDown className="h-3.5 w-3.5 text-fg-muted" />
      </button>
      {open && (
        <div
          role="listbox"
          className="absolute right-0 mt-1.5 w-40 rounded-xl border border-border bg-card p-1 shadow-xl z-[130]"
        >
          {OPTIONS.map((opt) => (
            <button
              key={opt.code}
              type="button"
              onClick={() => {
                setLocale(opt.code);
                setOpen(false);
              }}
              className="flex w-full items-center justify-between rounded-lg px-2.5 py-2 text-xs text-fg hover:bg-muted-bg transition khmer-safe"
            >
              <span className="flex items-center gap-2">
                <FlagIcon locale={opt.code} />
                <span>{opt.label}</span>
              </span>
              {locale === opt.code && <Check className="h-3.5 w-3.5 text-primary" />}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
