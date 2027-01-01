import kmDict from "./locales/km.json";
import zhDict from "./locales/zh.json";

export type Locale = "en" | "km" | "zh";

const DICTS: Record<Locale, Record<string, string>> = {
  en: {},
  km: kmDict as Record<string, string>,
  zh: zhDict as Record<string, string>,
};

let currentLocale: Locale = "en";
const listeners = new Set<() => void>();

export function initLocale(): Locale {
  if (typeof window === "undefined") return "en";
  const pathSeg = window.location.pathname.split("/")[1];
  if (pathSeg === "en" || pathSeg === "km" || pathSeg === "zh") {
    currentLocale = pathSeg;
    localStorage.setItem("epms_locale", pathSeg);
    return currentLocale;
  }
  const saved = localStorage.getItem("epms_locale");
  if (saved === "en" || saved === "km" || saved === "zh") {
    currentLocale = saved;
  }
  return currentLocale;
}

export function getLocale(): Locale {
  return currentLocale;
}

export function setLocale(loc: Locale) {
  currentLocale = loc;
  if (typeof window !== "undefined") {
    localStorage.setItem("epms_locale", loc);
    document.cookie = `epms_locale=${loc}; path=/; max-age=31536000`;
    document.documentElement.lang = loc;
  }
  listeners.forEach((fn) => fn());
}

export function subscribeLocale(fn: () => void) {
  listeners.add(fn);
  return () => {
    listeners.delete(fn);
  };
}

export function tr(text: string): string {
  if (!text) return "";
  if (currentLocale === "en") return text;
  const dict = DICTS[currentLocale];
  return dict[text] || text;
}

export function tStatus(status: string | null | undefined): string {
  if (!status) return "—";
  const pretty = status
    .replace(/_/g, " ")
    .toLowerCase()
    .replace(/\b\w/g, (c) => c.toUpperCase());
  return tr(pretty);
}
