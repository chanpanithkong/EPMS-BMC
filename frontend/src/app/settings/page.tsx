"use client";

import React, { useEffect, useState } from "react";
import { Building2, Database, FileClock, Save, Settings, Shield, Users } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { RbacMatrixPanel } from "@/components/settings/rbac-matrix-panel";
import { Badge, Button, Input, PageHeader, Section, StatCard, statusTone } from "@/components/ui";
import { apiFetch } from "@/lib/api";
import { tr } from "@/lib/i18n";

type TabId = "profile" | "rbac" | "system" | "audit";

export default function SettingsPage() {
  const [tab, setTab] = useState<TabId>("profile");
  const [profile, setProfile] = useState<Record<string, string | number>>({});
  const [health, setHealth] = useState<{
    counts: Record<string, number>;
    integrations: Record<string, { status: string; latest?: string; backup_count?: number }>;
  } | null>(null);
  const [audits, setAudits] = useState<{ id: string; occurred_at: string; actor_ref: string; event_type: string; source_ref: string; reason?: string }[]>([]);
  const [savedMsg, setSavedMsg] = useState<string | null>(null);

  useEffect(() => {
    apiFetch<Record<string, string | number>>("/settings/profile").then(setProfile).catch(() => {});
    apiFetch<typeof health>("/system/health").then(setHealth).catch(() => {});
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

  return (
    <AppShell>
      <div className="space-y-6">
        <PageHeader
          icon={<Settings className="h-5 w-5" />}
          title="Settings"
          subtitle="Merchant configuration, 3-view RBAC matrix, system integrations, and immutable audit trail"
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

        {tab === "system" && (
          <Section title="System & Backup" description="Live infrastructure services and automated pg_backup sidecar status">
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
          </Section>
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
    </AppShell>
  );
}
