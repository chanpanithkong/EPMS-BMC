"use client";

import React, { useEffect, useState } from "react";
import {
  Building2,
  Database,
  Download,
  FileClock,
  MessageSquare,
  RotateCcw,
  Save,
  Send,
  Settings,
  Shield,
  Users,
} from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { RbacMatrixPanel } from "@/components/settings/rbac-matrix-panel";
import {
  Badge,
  Button,
  Input,
  Modal,
  PageHeader,
  Section,
  Select,
  StatCard,
  statusTone,
} from "@/components/ui";
import { apiFetch, downloadFile } from "@/lib/api";
import { tr } from "@/lib/i18n";

type TabId = "profile" | "rbac" | "integrations" | "system" | "audit";

interface BackupItem {
  filename: string;
  size_bytes: number;
  modified_at: string;
}

export default function SettingsPage() {
  const [tab, setTab] = useState<TabId>("profile");
  const [profile, setProfile] = useState<Record<string, string | number>>({});
  const [health, setHealth] = useState<{
    counts: Record<string, number>;
    integrations: Record<string, { status: string; latest?: string; backup_count?: number }>;
  } | null>(null);
  const [backups, setBackups] = useState<BackupItem[]>([]);
  const [msgIntegrations, setMsgIntegrations] = useState<Record<string, { status: string; webhook_url?: string; from_address?: string; sender_id?: string }>>({});
  const [audits, setAudits] = useState<{ id: string; occurred_at: string; actor_ref: string; event_type: string; source_ref: string; reason?: string }[]>([]);
  const [savedMsg, setSavedMsg] = useState<string | null>(null);

  // Backup/Restore state
  const [bkpMsg, setBkpMsg] = useState<string | null>(null);
  const [restoreTarget, setRestoreTarget] = useState<string | null>(null);
  const [confirmPhrase, setConfirmPhrase] = useState("");
  const [dryRun, setDryRun] = useState(true);

  // Test Messaging Dispatch state
  const [channel, setChannel] = useState("TELEGRAM");
  const [recipient, setRecipient] = useState("");
  const [subject, setSubject] = useState("EPMS-BMC Test Alert");
  const [msgText, setMsgText] = useState("Test notification from EPMS-BMC Settings");
  const [purpose, setPurpose] = useState("SERVICE_UPDATES");
  const [dispatchResult, setDispatchResult] = useState<string | null>(null);

  const loadSystemData = () => {
    apiFetch<typeof health>("/system/health").then(setHealth).catch(() => {});
    apiFetch<{ items: BackupItem[] }>("/system/backups").then((r) => setBackups(r.items || [])).catch(() => {});
    apiFetch<{ integrations: typeof msgIntegrations }>("/integrations/status")
      .then((r) => setMsgIntegrations(r.integrations || {}))
      .catch(() => {});
  };

  useEffect(() => {
    apiFetch<Record<string, string | number>>("/settings/profile").then(setProfile).catch(() => {});
    loadSystemData();
    apiFetch<{ items: typeof audits }>("/audit-events?page_size=40")
      .then((res) => setAudits(res.items || []))
      .catch(() => {});
  }, []);

  const saveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavedMsg(null);
    await apiFetch("/settings/profile", { method: "PATCH", body: JSON.stringify(profile) });
    setSavedMsg("Merchant profile saved");
  };

  const triggerBackup = async () => {
    setBkpMsg(null);
    try {
      const res = await apiFetch<{ filename: string; size_bytes: number }>("/system/backup/trigger", { method: "POST" });
      setBkpMsg(`Backup created: ${res.filename} (${res.size_bytes.toLocaleString()} bytes)`);
      loadSystemData();
    } catch (err) {
      setBkpMsg(err instanceof Error ? err.message : "Backup failed");
    }
  };

  const executeRestore = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!restoreTarget) return;
    setBkpMsg(null);
    try {
      const res = await apiFetch<{ status: string; filename: string }>("/system/backup/restore", {
        method: "POST",
        body: JSON.stringify({ filename: restoreTarget, confirm_phrase: confirmPhrase, dry_run: dryRun }),
      });
      setBkpMsg(`${res.status}: ${res.filename}`);
      setRestoreTarget(null);
      setConfirmPhrase("");
    } catch (err) {
      setBkpMsg(err instanceof Error ? err.message : "Restore failed");
    }
  };

  const sendTestMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    setDispatchResult(null);
    try {
      const res = await apiFetch<{ channel: string; status: string; detail?: string }>("/integrations/send", {
        method: "POST",
        body: JSON.stringify({ channel, recipient, subject, message: msgText, purpose }),
      });
      setDispatchResult(`${res.channel} → ${res.status}${res.detail ? ` (${res.detail})` : ""}`);
    } catch (err) {
      setDispatchResult(err instanceof Error ? err.message : "Dispatch failed");
    }
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <PageHeader
          icon={<Settings className="h-5 w-5" />}
          title="Settings"
          subtitle="Merchant configuration, 3-view RBAC matrix, messaging webhooks, backup & restore, and audit trail"
        />

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <StatCard label="Outlets" value={health?.counts?.outlets ?? 3} icon={<Building2 className="h-4 w-4" />} tone="primary" />
          <StatCard label="Users" value={health?.counts?.users ?? 11} icon={<Users className="h-4 w-4" />} tone="info" />
          <StatCard label="Devices" value={health?.counts?.devices ?? 0} icon={<Database className="h-4 w-4" />} tone="success" />
          <StatCard label="Audit Events" value={health?.counts?.audit_events ?? 0} icon={<FileClock className="h-4 w-4" />} tone="warning" />
        </div>

        <div className="flex flex-wrap gap-2">
          {[
            { id: "profile" as TabId, label: "Profile & Currency", icon: <Building2 className="h-3.5 w-3.5" /> },
            { id: "rbac" as TabId, label: "RBAC Matrix", icon: <Shield className="h-3.5 w-3.5" /> },
            { id: "integrations" as TabId, label: "Messaging & Webhooks", icon: <MessageSquare className="h-3.5 w-3.5" /> },
            { id: "system" as TabId, label: "System & Backup", icon: <Database className="h-3.5 w-3.5" /> },
            { id: "audit" as TabId, label: "Audit Trail", icon: <FileClock className="h-3.5 w-3.5" /> },
          ].map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => setTab(t.id)}
              className={`inline-flex h-9 items-center gap-2 rounded-xl border px-3.5 text-xs font-semibold transition ${
                tab === t.id
                  ? "border-primary bg-accent text-primary"
                  : "border-border bg-surface text-fg-muted hover:text-fg"
              }`}
            >
              {t.icon} {tr(t.label)}
            </button>
          ))}
        </div>

        {tab === "profile" && (
          <Section title="Profile & Currency" description="Store identity, bilingual legal name, timezone, and default tax rate">
            <form onSubmit={saveProfile} className="grid grid-cols-1 gap-4 md:grid-cols-2">
              <div className="space-y-1">
                <label className="text-xs font-semibold text-fg">{tr("Merchant Name (EN)")}</label>
                <Input value={String(profile.name || "")} onChange={(e) => setProfile({ ...profile, name: e.target.value })} />
              </div>
              <div className="space-y-1">
                <label className="text-xs font-semibold text-fg">{tr("Merchant Name (KM)")}</label>
                <Input value={String(profile.name_km || "")} onChange={(e) => setProfile({ ...profile, name_km: e.target.value })} />
              </div>
              <div className="space-y-1">
                <label className="text-xs font-semibold text-fg">{tr("Phone")}</label>
                <Input value={String(profile.phone || "")} onChange={(e) => setProfile({ ...profile, phone: e.target.value })} />
              </div>
              <div className="space-y-1">
                <label className="text-xs font-semibold text-fg">{tr("Email")}</label>
                <Input value={String(profile.email || "")} onChange={(e) => setProfile({ ...profile, email: e.target.value })} />
              </div>
              <div className="space-y-1">
                <label className="text-xs font-semibold text-fg">{tr("Timezone")}</label>
                <Input value={String(profile.timezone || "Asia/Phnom_Penh")} onChange={(e) => setProfile({ ...profile, timezone: e.target.value })} />
              </div>
              <div className="space-y-1">
                <label className="text-xs font-semibold text-fg">{tr("Default Tax Rate (e.g. 0.00 or 0.10)")}</label>
                <Input type="number" step="0.01" value={String(profile.tax_rate ?? 0)} onChange={(e) => setProfile({ ...profile, tax_rate: Number(e.target.value) })} />
              </div>
              <div className="md:col-span-2 flex items-center gap-3">
                <Button type="submit">
                  <Save className="h-3.5 w-3.5" /> {tr("Save Changes")}
                </Button>
                {savedMsg && <span className="text-xs text-success font-medium">{savedMsg}</span>}
              </div>
            </form>
          </Section>
        )}

        {tab === "rbac" && (
          <Section title="RBAC Matrix" description="12 SRS Roles × 16 Modules × 8 Capability Flags">
            <RbacMatrixPanel />
          </Section>
        )}

        {tab === "integrations" && (
          <div className="space-y-5">
            <Section title="Messaging & Webhooks" description="Telegram Bot, Meta Messenger Webhook, SMTP Email, SMS Gateway & Bakong KHQR">
              <div className="grid grid-cols-1 gap-3 md:grid-cols-3 lg:grid-cols-5">
                {Object.entries(msgIntegrations).map(([name, info]) => (
                  <div key={name} className="rounded-xl border border-border bg-surface p-3.5 space-y-1.5">
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-bold text-fg">{name}</span>
                      <Badge tone={info.status === "CONFIGURED" || info.status === "LIVE" ? "success" : "info"} dot>
                        {info.status}
                      </Badge>
                    </div>
                    {info.webhook_url && <div className="font-mono text-[10px] text-fg-muted break-all">{info.webhook_url}</div>}
                    {info.from_address && <div className="text-[11px] text-fg-muted truncate">{info.from_address}</div>}
                    {info.sender_id && <div className="text-[11px] text-fg-muted">Sender: {info.sender_id}</div>}
                  </div>
                ))}
              </div>
            </Section>

            <Section title="Test Notification Dispatch" description="Send a test alert via Telegram, Messenger, Email, or SMS">
              <form onSubmit={sendTestMessage} className="grid grid-cols-1 gap-3 md:grid-cols-2">
                <div className="space-y-1">
                  <label className="text-xs font-semibold text-fg">{tr("Channel")}</label>
                  <Select
                    value={channel}
                    onChange={setChannel}
                    options={[
                      { value: "TELEGRAM", label: "Telegram" },
                      { value: "MESSENGER", label: "Messenger" },
                      { value: "EMAIL", label: "Email" },
                      { value: "SMS", label: "SMS" },
                    ]}
                    className="w-full"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-semibold text-fg">{tr("Purpose")}</label>
                  <Select
                    value={purpose}
                    onChange={setPurpose}
                    options={[
                      { value: "SERVICE_UPDATES", label: "Service Updates" },
                      { value: "MARKETING", label: "Marketing" },
                    ]}
                    className="w-full"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-semibold text-fg">{tr("Recipient")}</label>
                  <Input value={recipient} onChange={(e) => setRecipient(e.target.value)} placeholder={tr("Chat ID, PSID, Email, or Phone")} />
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-semibold text-fg">{tr("Subject")}</label>
                  <Input value={subject} onChange={(e) => setSubject(e.target.value)} placeholder={tr("Notification subject")} />
                </div>
                <div className="md:col-span-2 space-y-1">
                  <label className="text-xs font-semibold text-fg">{tr("Message")}</label>
                  <Input value={msgText} onChange={(e) => setMsgText(e.target.value)} placeholder={tr("Enter message text")} required />
                </div>
                <div className="md:col-span-2 flex items-center gap-3">
                  <Button type="submit">
                    <Send className="h-3.5 w-3.5" /> {tr("Send Test")}
                  </Button>
                  {dispatchResult && <span className="text-xs font-medium text-primary">{dispatchResult}</span>}
                </div>
              </form>
            </Section>
          </div>
        )}

        {tab === "system" && (
          <div className="space-y-5">
            <Section
              title="System & Backup"
              description="Live infrastructure services, on-demand pg_dump backup, export, and safe restore"
              actions={
                <Button onClick={triggerBackup}>
                  <Database className="h-3.5 w-3.5" /> {tr("Backup Now")}
                </Button>
              }
            >
              <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
                {Object.entries(health?.integrations || {}).map(([name, info]) => (
                  <div key={name} className="rounded-xl border border-border bg-surface p-4 space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-bold text-fg">{name}</span>
                      <Badge tone={statusTone(info.status)} dot>
                        {info.status}
                      </Badge>
                    </div>
                    {info.latest && <div className="text-[11px] text-fg-muted truncate">Latest: {info.latest}</div>}
                    {info.backup_count !== undefined && (
                      <div className="text-[11px] text-fg-muted tabular-nums">Archives stored: {info.backup_count}</div>
                    )}
                  </div>
                ))}
              </div>
              {bkpMsg && (
                <div className="mt-4 rounded-xl border border-info/25 bg-info-soft px-3.5 py-2 text-xs font-medium text-info">
                  {bkpMsg}
                </div>
              )}
            </Section>

            <Section title="Backup Archives" description="Download or verify/restore compressed PostgreSQL backups" flush>
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead className="bg-muted-bg text-fg-muted">
                    <tr>
                      <th className="px-4 py-2.5 text-left">{tr("Archive")}</th>
                      <th className="px-4 py-2.5 text-right">{tr("Size")}</th>
                      <th className="px-4 py-2.5 text-left">{tr("Timestamp")}</th>
                      <th className="px-4 py-2.5 text-right">{tr("Actions")}</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {backups.map((b) => (
                      <tr key={b.filename} className="hover:bg-muted-bg/40">
                        <td className="px-4 py-2.5 font-mono text-fg">{b.filename}</td>
                        <td className="px-4 py-2.5 text-right tabular-nums text-fg-muted">{b.size_bytes.toLocaleString()} B</td>
                        <td className="px-4 py-2.5 tabular-nums text-fg-muted">{b.modified_at.slice(0, 19).replace("T", " ")}</td>
                        <td className="px-4 py-2.5 text-right">
                          <div className="inline-flex gap-1.5">
                            <Button
                              variant="secondary"
                              onClick={() => downloadFile(`/system/backup/export?filename=${encodeURIComponent(b.filename)}`, b.filename)}
                              className="h-7 px-2.5 text-[11px]"
                            >
                              <Download className="h-3 w-3" /> {tr("Download")}
                            </Button>
                            <Button
                              variant="danger"
                              onClick={() => {
                                setRestoreTarget(b.filename);
                                setDryRun(true);
                                setConfirmPhrase("");
                              }}
                              className="h-7 px-2.5 text-[11px]"
                            >
                              <RotateCcw className="h-3 w-3" /> {tr("Restore")}
                            </Button>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Section>
          </div>
        )}

        {tab === "audit" && (
          <Section title="Audit Trail" description="Immutable append-only log of privileged actions, overrides, and reveals" flush>
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead className="bg-muted-bg text-fg-muted">
                  <tr>
                    <th className="px-4 py-2.5 text-left">{tr("Timestamp")}</th>
                    <th className="px-4 py-2.5 text-left">{tr("Actor")}</th>
                    <th className="px-4 py-2.5 text-left">{tr("Event")}</th>
                    <th className="px-4 py-2.5 text-left">{tr("Source Ref")}</th>
                    <th className="px-4 py-2.5 text-left">{tr("Reason")}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {audits.map((a) => (
                    <tr key={a.id} className="hover:bg-muted-bg/40">
                      <td className="px-4 py-2 tabular-nums text-fg-muted">{a.occurred_at.slice(0, 19).replace("T", " ")}</td>
                      <td className="px-4 py-2 font-semibold text-fg">{a.actor_ref}</td>
                      <td className="px-4 py-2">
                        <Badge tone="info">{a.event_type}</Badge>
                      </td>
                      <td className="px-4 py-2 font-mono text-[11px] text-fg-muted">{a.source_ref.slice(0, 18)}</td>
                      <td className="px-4 py-2 text-fg-muted">{a.reason || "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Section>
        )}
      </div>

      <Modal open={Boolean(restoreTarget)} onClose={() => setRestoreTarget(null)} title="Restore Backup Archive">
        <form onSubmit={executeRestore} className="space-y-4">
          <div className="rounded-xl border border-warning/30 bg-warning-soft p-3 text-xs text-warning">
            Archive: <strong className="font-mono">{restoreTarget}</strong>
          </div>
          <div className="space-y-1">
            <label className="text-xs font-semibold text-fg">{tr("Restore Mode")}</label>
            <Select
              value={dryRun ? "dry" : "live"}
              onChange={(v) => setDryRun(v === "dry")}
              options={[
                { value: "dry", label: "Dry-Run Verify (pg_restore --list)" },
                { value: "live", label: "Live Database Restore (Overwrites Data)" },
              ]}
              className="w-full"
            />
          </div>
          <div className="space-y-1">
            <label className="text-xs font-semibold text-fg">{tr("Type RESTORE to confirm")}</label>
            <Input value={confirmPhrase} onChange={(e) => setConfirmPhrase(e.target.value)} placeholder={tr("RESTORE")} required />
          </div>
          <div className="flex justify-end gap-2">
            <Button type="button" variant="secondary" onClick={() => setRestoreTarget(null)}>
              {tr("Cancel")}
            </Button>
            <Button type="submit" variant="danger">
              {dryRun ? tr("Verify Archive") : tr("Execute Restore")}
            </Button>
          </div>
        </form>
      </Modal>
    </AppShell>
  );
}
