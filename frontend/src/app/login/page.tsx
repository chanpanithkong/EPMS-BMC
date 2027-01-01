"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { Lock, ShieldCheck, Smartphone } from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { LanguageSwitcher } from "@/components/language-switcher";
import { Button, Input } from "@/components/ui";
import { tr } from "@/lib/i18n";

const DEMO_ACCOUNTS = [
  { label: "Admin", user: "admin" },
  { label: "Supervisor", user: "supervisor" },
  { label: "Cashier", user: "cashier" },
  { label: "Stock", user: "stock" },
  { label: "Service", user: "service" },
  { label: "Finance", user: "finance" },
];

export default function LoginPage() {
  const { login } = useAuth();
  const router = useRouter();
  const [loginName, setLoginName] = useState("admin");
  const [password, setPassword] = useState("Password123!");
  const [totpCode, setTotpCode] = useState("");
  const [mfaStep, setMfaStep] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const res = await login(loginName, password, mfaStep ? totpCode : undefined);
      if (res.mfa_required) {
        setMfaStep(true);
      } else {
        router.replace("/dashboard");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sign in failed");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-bg p-4">
      <div className="absolute right-5 top-5">
        <LanguageSwitcher />
      </div>

      <div className="w-full max-w-md rounded-2xl border border-border bg-card p-7 shadow-xl space-y-6">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-primary text-primary-fg">
            <Smartphone className="h-5 w-5" />
          </div>
          <div>
            <h1 className="text-lg font-bold tracking-tight text-fg">EPMS-BMC</h1>
            <p className="text-xs text-fg-muted">Electronics & Phone Shop POS Platform</p>
          </div>
        </div>

        <form onSubmit={onSubmit} className="space-y-4">
          {!mfaStep ? (
            <>
              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-fg">{tr("Username")}</label>
                <Input
                  value={loginName}
                  onChange={(e) => setLoginName(e.target.value)}
                  placeholder={tr("Enter username")}
                  required
                />
              </div>
              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-fg">{tr("Password")}</label>
                <Input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder={tr("Enter password")}
                  required
                />
              </div>
            </>
          ) : (
            <div className="space-y-1.5">
              <label className="flex items-center gap-1.5 text-xs font-semibold text-fg">
                <ShieldCheck className="h-4 w-4 text-primary" /> 2FA Authenticator Code
              </label>
              <Input
                value={totpCode}
                onChange={(e) => setTotpCode(e.target.value)}
                placeholder="123456"
                required
                autoFocus
              />
            </div>
          )}

          {error && (
            <div className="rounded-lg border border-danger/25 bg-danger-soft px-3 py-2 text-xs text-danger">
              {error}
            </div>
          )}

          <Button type="submit" disabled={submitting} className="w-full h-10">
            <Lock className="h-3.5 w-3.5" /> {submitting ? "Signing in..." : tr("Sign In")}
          </Button>
        </form>

        <div className="border-t border-border pt-4 space-y-2">
          <div className="text-[11px] font-medium text-fg-muted">Quick Demo Accounts (Password123!)</div>
          <div className="flex flex-wrap gap-1.5">
            {DEMO_ACCOUNTS.map((acc) => (
              <button
                key={acc.user}
                type="button"
                onClick={() => {
                  setLoginName(acc.user);
                  setPassword("Password123!");
                  setMfaStep(false);
                }}
                className="rounded-full border border-border bg-muted-bg px-2.5 py-1 text-[11px] font-medium text-fg hover:border-primary hover:text-primary transition"
              >
                {acc.label}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
