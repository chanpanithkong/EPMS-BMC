export const TOKEN_KEY = "epms_admin_access_token";
export const REFRESH_KEY = "epms_admin_refresh_token";
export const OUTLET_KEY = "epms_admin_outlet_id";

export function getAccessToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(TOKEN_KEY);
}

export function setTokens(access: string, refresh: string) {
  if (typeof window === "undefined") return;
  localStorage.setItem(TOKEN_KEY, access);
  localStorage.setItem(REFRESH_KEY, refresh);
}

export function clearTokens() {
  if (typeof window === "undefined") return;
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(REFRESH_KEY);
}

export function getActiveOutletId(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(OUTLET_KEY);
}

export function setActiveOutletId(outletId: string) {
  if (typeof window === "undefined") return;
  localStorage.setItem(OUTLET_KEY, outletId);
}

export async function apiFetch<T = unknown>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const token = getAccessToken();
  const outletId = getActiveOutletId();
  const headers = new Headers(options.headers || {});
  if (!headers.has("Content-Type") && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (outletId) headers.set("X-Outlet-Id", outletId);

  const url = path.startsWith("/api/") ? path : `/api/v1${path.startsWith("/") ? path : `/${path}`}`;
  const res = await fetch(url, { ...options, headers });

  if (res.status === 401 && typeof window !== "undefined") {
    const refresh = localStorage.getItem(REFRESH_KEY);
    if (refresh && !path.includes("/auth/")) {
      const r2 = await fetch("/api/v1/auth/refresh", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh_token: refresh }),
      });
      if (r2.ok) {
        const data = await r2.json();
        setTokens(data.access_token, data.refresh_token);
        headers.set("Authorization", `Bearer ${data.access_token}`);
        const retry = await fetch(url, { ...options, headers });
        if (retry.ok) return retry.json() as Promise<T>;
      } else {
        clearTokens();
      }
    }
  }

  if (!res.ok) {
    let msg = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      msg = err?.detail?.message || err?.detail || msg;
    } catch {
      // ignore
    }
    throw new Error(typeof msg === "string" ? msg : JSON.stringify(msg));
  }

  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

export async function downloadFile(path: string, filename: string) {
  const token = getAccessToken();
  const outletId = getActiveOutletId();
  const headers = new Headers();
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (outletId) headers.set("X-Outlet-Id", outletId);
  const url = path.startsWith("/api/") ? path : `/api/v1${path}`;
  const res = await fetch(url, { headers });
  if (!res.ok) throw new Error(`Download failed (${res.status})`);
  const blob = await res.blob();
  const objUrl = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = objUrl;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(objUrl);
}

export function fmtUsd(val: number | string | null | undefined): string {
  if (val === null || val === undefined || val === "") return "—";
  const num = Number(val);
  if (Number.isNaN(num)) return String(val);
  return `$${num.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
}

export function fmtKhr(val: number | string | null | undefined): string {
  if (val === null || val === undefined || val === "") return "—";
  const num = Number(val);
  if (Number.isNaN(num)) return String(val);
  return `៛${Math.round(num).toLocaleString("en-US")}`;
}
