"use client";

import React, { useEffect, useState } from "react";
import { KeyRound, ShieldCheck, Trash2, User as UserIcon } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { useAuth } from "@/components/auth-provider";
import { Badge, Button, Input, PageHeader, Section } from "@/components/ui";
import { apiFetch } from "@/lib/api";
import { tr } from "@/lib/i18n";

interface SessionItem {
  id: string;
  ip_address?: string;
  user_agent?: string;
  revoked: boolean;
  is_current: boolean;
  created_at: string;
}

interface LoginEvent {
  id: string;
  event_type: string;
  occurred_at: string;
  source_ref: string;
}

export default function AccountPage() {
  const { user, refreshMe } = useAuth();
  const [curPw, setCurPw] = useState("");
  const [newPw, setNewPw] = useState("");
  const [pwMsg, setPwMsg] = useState<string | null>(null);

  const [totpSecret, setTotpSecret] = useState<string | null>(null);
  const [totpCode, setTotpCode] = useState("");
  const [mfaMsg, setMfaMsg] = useState<string | null>(null);

  const [sessions, setSessions] = useState<SessionItem[]>([]);
  const [history, setHistory] = useState<LoginEvent[]>([]);

  const loadAccountData = () => {
    apiFetch<{ items: SessionItem[] }>("/auth/sessions").then((r) => setSessions(r.items || [])).catch(() => {});
    apiFetch<{ items: LoginEvent[] }>("/auth/login-history").then((r) => setHistory(r.items || [])).catch(() => {});
  };

  useEffect(() => {
    loadAccountData();
  }, []);

  const updatePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setPwMsg(null);
    try {
      await apiFetch("/auth/password", {
        method: "POST",
        body: JSON.stringify({ current_password: curPw, new_password: newPw }),
      });
      setCurPw("");
      setNewPw("");
      setPwMsg("Password updated successfully");
    } catch (err) {
      setPwMsg(err instanceof Error ? err.message : "Failed");
    }
  };

  const start2fa = async () => {
    const res = await apiFetch<{ secret: string }>("/auth/2fa/setup", { method: "POST" });
    setTotpSecret(res.secret);
  };

  const enable2fa = async () => {
    setMfaMsg(null);
    try {
      await apiFetch("/auth/2fa/enable", { method: "POST", body: JSON.stringify({ code: totpCode }) });
      setTotpSecret(null);
      setTotpCode("");
      setMfaMsg("2FA enabled");
      await refreshMe();
    } catch (err) {
      setMfaMsg(err instanceof Error ? err.message : "Invalid code");
    }
  };

  const disable2fa = async () => {
    setMfaMsg(null);
    try {
      await apiFetch("/auth/2fa/disable", { method: "POST", body: JSON.stringify({ code: totpCode }) });
      setTotpCode("");
      setMfaMsg("2FA disabled");
      await refreshMe();
    } catch (err) {
      setMfaMsg(err instanceof Error ? err.message : "Invalid code");
    }
  };

  const revokeSession = async (id: string) => {
    await apiFetch(`/auth/sessions/${id}`, { method: "DELETE" });
    loadAccountData();
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <PageHeader
          icon={<UserIcon className="h-5 w-5" />}
          title="My Account"
          subtitle="Identity profile, password security, TOTP 2FA authenticator, and active session management"
        />

        <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
          <Section title="Password Security" description="Update your staff login password (min 8 characters)">
            <form onSubmit={updatePassword} className="space-y-3">
              <Input type="password" value={curPw} onChange={(e) => setCurPw(e.target.value)} placeholder={tr("Current password")} required />
              <Input type="password" value={newPw} onChange={(e) => setNewPw(e.target.value)} placeholder={tr("New password")} required />
              <div className="flex items-center gap-3">
                <Button type="submit">
                  <KeyRound className="h-3.5 w-3.5" /> Update Password
                </Button>
                {pwMsg && <span className="text-xs text-primary font-medium">{pwMsg}</span>}
              </div>
            </form>
          </Section>

          <Section
            title="Two-Factor Authentication (TOTP)"
            description="Required for privileged administration and restricted exports (SEC-09)"
            actions={
              <Badge tone={user?.mfa_enabled ? "success" : "warning"} dot>
                {user?.mfa_enabled ? "Enabled" : "Not Enabled"}
              </Badge>
            }
          >
            <div className="space-y-3">
              {!user?.mfa_enabled && !totpSecret && (
                <Button onClick={start2fa}>
                  <ShieldCheck className="h-3.5 w-3.5" /> Setup Authenticator App
                </Button>
              )}
              {totpSecret && (
                <div className="space-y-2 rounded-xl border border-border bg-muted-bg p-3">
                  <div className="text-xs text-fg-muted">Add this secret key in Google Authenticator / Authy:</div>
                  <div className="font-mono text-sm font-bold text-primary select-all">{totpSecret}</div>
                  <div className="flex gap-2">
                    <Input value={totpCode} onChange={(e) => setTotpCode(e.target.value)} placeholder={tr("Enter 6-digit code")} />
                    <Button onClick={enable2fa}>Verify & Enable</Button>
                  </div>
                </div>
              )}
              {user?.mfa_enabled && (
                <div className="flex gap-2">
                  <Input value={totpCode} onChange={(e) => setTotpCode(e.target.value)} placeholder={tr("6-digit code to disable")} />
                  <Button variant="danger" onClick={disable2fa}>Disable 2FA</Button>
                </div>
              )}
              {mfaMsg && <div className="text-xs text-primary font-medium">{mfaMsg}</div>}
            </div>
          </Section>
        </div>

        <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
          <Section title="Active Sessions" flush>
            <div className="divide-y divide-border">
              {sessions.map((s) => (
                <div key={s.id} className="flex items-center justify-between px-4 py-3 text-xs">
                  <div>
                    <div className="font-semibold text-fg">
                      {s.ip_address || "127.0.0.1"} {s.is_current && <Badge tone="primary">Current</Badge>}
                    </div>
                    <div className="text-[11px] text-fg-muted truncate max-w-xs">{s.user_agent || "Browser"}</div>
                  </div>
                  {!s.revoked ? (
                    <Button variant="ghost" onClick={() => revokeSession(s.id)}>
                      <Trash2 className="h-3.5 w-3.5 text-danger" />
                    </Button>
                  ) : (
                    <Badge tone="neutral">Revoked</Badge>
                  )}
                </div>
              ))}
            </div>
          </Section>

          <Section title="Login Audit History" flush>
            <div className="divide-y divide-border">
              {history.map((h) => (
                <div key={h.id} className="flex items-center justify-between px-4 py-2.5 text-xs">
                  <Badge tone={h.event_type.includes("FAIL") ? "danger" : "success"}>{h.event_type}</Badge>
                  <span className="tabular-nums text-fg-muted">{h.occurred_at.slice(0, 19).replace("T", " ")}</span>
                </div>
              ))}
            </div>
          </Section>
        </div>
      </div>
    </AppShell>
  );
}
