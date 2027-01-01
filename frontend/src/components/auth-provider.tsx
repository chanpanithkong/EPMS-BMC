"use client";

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { usePathname, useRouter } from "next/navigation";
import { apiFetch, clearTokens, getAccessToken, setActiveOutletId, setTokens } from "@/lib/api";
import { initLocale, Locale, setLocale as setI18nLocale, subscribeLocale } from "@/lib/i18n";

export interface AuthUser {
  id: string;
  login_name: string;
  full_name: string;
  email?: string | null;
  phone?: string | null;
  role_code: string;
  merchant_id: string;
  outlet_id: string | null;
  mfa_enabled: boolean;
  can_view_cost?: boolean;
  permissions: Record<string, Record<string, boolean>>;
}

export interface OutletOption {
  id: string;
  code: string;
  display_name: string;
  display_name_km?: string | null;
  base_currency: string;
}

interface AuthContextValue {
  user: AuthUser | null;
  merchant: { id: string; code: string; name: string; name_km?: string | null; base_currency: string } | null;
  outlets: OutletOption[];
  activeOutlet: OutletOption | null;
  fxUsdKhr: number;
  loading: boolean;
  locale: Locale;
  setLocale: (loc: Locale) => void;
  setOutlet: (outletId: string) => void;
  can: (moduleCode: string, action?: string) => boolean;
  login: (loginName: string, password: string, totpCode?: string) => Promise<{ mfa_required?: boolean }>;
  logout: () => Promise<void>;
  refreshMe: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [merchant, setMerchant] = useState<AuthContextValue["merchant"]>(null);
  const [outlets, setOutlets] = useState<OutletOption[]>([]);
  const [outletId, setOutletIdState] = useState<string | null>(null);
  const [fxUsdKhr, setFxUsdKhr] = useState<number>(4100);
  const [loading, setLoading] = useState<boolean>(true);
  const [locale, setLocaleState] = useState<Locale>("en");

  const pathname = usePathname();
  const router = useRouter();

  useEffect(() => {
    const initial = initLocale();
    setLocaleState(initial);
    return subscribeLocale(() => {
      setLocaleState(initLocale());
    });
  }, []);

  const refreshMe = useCallback(async () => {
    const tok = getAccessToken();
    if (!tok) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const data = await apiFetch<{
        user: AuthUser;
        merchant: AuthContextValue["merchant"];
        outlets: OutletOption[];
        fx_usd_khr: number;
      }>("/auth/me");
      setUser(data.user);
      setMerchant(data.merchant);
      setOutlets(data.outlets || []);
      setFxUsdKhr(data.fx_usd_khr || 4100);
      const effOutlet = data.user.outlet_id || data.outlets?.[0]?.id || null;
      if (effOutlet) {
        setOutletIdState(effOutlet);
        setActiveOutletId(effOutlet);
      }
    } catch {
      clearTokens();
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshMe();
  }, [refreshMe]);

  useEffect(() => {
    if (!loading && !user && pathname !== "/login" && !pathname.endsWith("/login")) {
      router.replace("/login");
    }
  }, [loading, user, pathname, router]);

  const login = useCallback(
    async (loginName: string, password: string, totpCode?: string) => {
      const res = await apiFetch<{
        mfa_required?: boolean;
        access_token?: string;
        refresh_token?: string;
      }>("/auth/login", {
        method: "POST",
        body: JSON.stringify({ login_name: loginName, password, totp_code: totpCode }),
      });
      if (res.mfa_required) return { mfa_required: true };
      if (res.access_token && res.refresh_token) {
        setTokens(res.access_token, res.refresh_token);
        await refreshMe();
      }
      return { mfa_required: false };
    },
    [refreshMe]
  );

  const logout = useCallback(async () => {
    try {
      await apiFetch("/auth/logout", { method: "POST" });
    } catch {
      // ignore
    }
    clearTokens();
    setUser(null);
    router.replace("/login");
  }, [router]);

  const setOutlet = useCallback((id: string) => {
    setOutletIdState(id);
    setActiveOutletId(id);
  }, []);

  const setLocale = useCallback((loc: Locale) => {
    setI18nLocale(loc);
    setLocaleState(loc);
  }, []);

  const can = useCallback(
    (moduleCode: string, action = "view") => {
      if (!user) return false;
      if (user.role_code === "ADM") return true;
      const mod = user.permissions?.[moduleCode.toUpperCase()];
      if (!mod) return false;
      return Boolean(mod[action] || (action !== "view" && mod.manage));
    },
    [user]
  );

  const activeOutlet = outlets.find((o) => o.id === outletId) || outlets[0] || null;

  return (
    <AuthContext.Provider
      value={{
        user,
        merchant,
        outlets,
        activeOutlet,
        fxUsdKhr,
        loading,
        locale,
        setLocale,
        setOutlet,
        can,
        login,
        logout,
        refreshMe,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
