"use client";

import React, { useEffect, useState } from "react";
import { ShieldCheck } from "lucide-react";
import { Badge, Button, Tooltip } from "@/components/ui";
import { apiFetch } from "@/lib/api";
import { tr } from "@/lib/i18n";

interface RoleDef {
  code: string;
  name: string;
  description: string;
}

interface ModDef {
  code: string;
  name: string;
  group: string;
}

type Flags = Record<string, boolean>;
const ALL_FLAGS = ["view", "create", "update", "delete", "approve", "cancel", "export", "manage"];

function accessTier(f?: Flags): { code: string; tone: "primary" | "success" | "warning" | "info" | "neutral"; tip: string } {
  if (!f) return { code: "—", tone: "neutral", tip: "No access" };
  const active = ALL_FLAGS.filter((k) => f[k]);
  if (active.length === 0) return { code: "—", tone: "neutral", tip: "No access" };
  const tip = active.join(", ");
  if (f.manage || f.delete) return { code: "M", tone: "primary", tip };
  if (f.approve || f.cancel) return { code: "A", tone: "warning", tip };
  if (f.create || f.update) return { code: "W", tone: "success", tip };
  return { code: "V", tone: "info", tip };
}

export function RbacMatrixPanel() {
  const [view, setView] = useState<"matrix" | "editor" | "directory">("matrix");
  const [roles, setRoles] = useState<RoleDef[]>([]);
  const [modules, setModules] = useState<ModDef[]>([]);
  const [matrix, setMatrix] = useState<Record<string, Record<string, Flags>>>({});
  const [selectedRole, setSelectedRole] = useState<string>("CASH");
  const [dirty, setDirty] = useState(false);
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);

  useEffect(() => {
    apiFetch<{ roles: RoleDef[]; modules: ModDef[]; matrix: Record<string, Record<string, Flags>> }>("/settings/rbac")
      .then((res) => {
        setRoles(res.roles);
        setModules(res.modules);
        setMatrix(res.matrix);
        if (res.roles.length > 0) setSelectedRole(res.roles[0].code);
      })
      .catch(() => {});
  }, []);

  const toggleFlag = (roleCode: string, modCode: string, flag: string) => {
    setMatrix((prev) => {
      const cur = prev[roleCode]?.[modCode] || {};
      return {
        ...prev,
        [roleCode]: {
          ...(prev[roleCode] || {}),
          [modCode]: { ...cur, [flag]: !cur[flag] },
        },
      };
    });
    setDirty(true);
  };

  const applyPreset = (roleCode: string, modCode: string, preset: "none" | "view" | "edit" | "full") => {
    const flags: Flags = Object.fromEntries(ALL_FLAGS.map((k) => [k, false]));
    if (preset === "view") flags.view = true;
    if (preset === "edit") {
      flags.view = true;
      flags.create = true;
      flags.update = true;
    }
    if (preset === "full") {
      ALL_FLAGS.forEach((k) => {
        flags[k] = true;
      });
    }
    setMatrix((prev) => ({
      ...prev,
      [roleCode]: { ...(prev[roleCode] || {}), [modCode]: flags },
    }));
    setDirty(true);
  };

  const saveRole = async () => {
    setSaving(true);
    setMsg(null);
    try {
      await apiFetch(`/settings/rbac/${selectedRole}`, {
        method: "PUT",
        body: JSON.stringify(matrix[selectedRole] || {}),
      });
      setDirty(false);
      setMsg(`Saved permissions for ${selectedRole}`);
    } catch (e) {
      setMsg(e instanceof Error ? e.message : "Failed to save");
    } finally {
      setSaving(false);
    }
  };

  const roleCoverage = (rc: string) => {
    const mods = matrix[rc] || {};
    const activeCount = modules.filter((m) => ALL_FLAGS.some((k) => mods[m.code]?.[k])).length;
    return modules.length ? Math.round((activeCount / modules.length) * 100) : 0;
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="inline-flex rounded-xl border border-border bg-muted-bg p-1">
          {(["matrix", "editor", "directory"] as const).map((v) => (
            <button
              key={v}
              type="button"
              onClick={() => setView(v)}
              className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                view === v ? "bg-surface text-primary shadow-xs" : "text-fg-muted hover:text-fg"
              }`}
            >
              {tr(v === "matrix" ? "Cross-Role Matrix" : v === "editor" ? "Role Editor" : "Role Directory")}
            </button>
          ))}
        </div>
        {msg && <span className="text-xs font-medium text-success">{msg}</span>}
      </div>

      {/* View 1: Cross-Role Matrix Grid */}
      {view === "matrix" && (
        <div className="overflow-x-auto rounded-xl border border-border">
          <table className="w-full text-xs">
            <thead className="bg-muted-bg text-fg-muted">
              <tr>
                <th className="sticky left-0 z-10 bg-muted-bg px-3 py-2.5 text-left font-semibold">{tr("Module")}</th>
                {roles.map((r) => (
                  <th key={r.code} className="px-2 py-2.5 text-center font-semibold">
                    {r.code}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {modules.map((m) => (
                <tr key={m.code} className="hover:bg-muted-bg/40">
                  <td className="sticky left-0 bg-card px-3 py-2 font-medium text-fg whitespace-nowrap khmer-safe">
                    {tr(m.name)}
                  </td>
                  {roles.map((r) => {
                    const t = accessTier(matrix[r.code]?.[m.code]);
                    return (
                      <td key={r.code} className="px-2 py-2 text-center">
                        <Tooltip content={`${r.name}: ${t.tip}`}>
                          <span className="inline-flex">
                            <Badge tone={t.tone}>{t.code}</Badge>
                          </span>
                        </Tooltip>
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* View 2: Inline 2-Pane Role Editor */}
      {view === "editor" && (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
          <div className="lg:col-span-3 space-y-1.5 rounded-xl border border-border bg-surface p-2.5">
            {roles.map((r) => {
              const cov = roleCoverage(r.code);
              return (
                <button
                  key={r.code}
                  type="button"
                  onClick={() => setSelectedRole(r.code)}
                  className={`w-full rounded-lg p-2.5 text-left transition ${
                    selectedRole === r.code ? "bg-accent text-primary" : "hover:bg-muted-bg text-fg"
                  }`}
                >
                  <div className="flex items-center justify-between text-xs font-semibold">
                    <span>{r.name}</span>
                    <span className="tabular-nums text-[10px]">{cov}%</span>
                  </div>
                  <div className="mt-1.5 h-1.5 w-full rounded-full bg-muted-bg overflow-hidden">
                    <div className="h-full bg-primary rounded-full" style={{ width: `${cov}%` }} />
                  </div>
                </button>
              );
            })}
          </div>
          <div className="lg:col-span-9 space-y-3">
            <div className="flex items-center justify-between">
              <div className="text-sm font-semibold text-fg">
                Editing: <span className="text-primary">{selectedRole}</span>
              </div>
              <Button disabled={!dirty || saving} onClick={saveRole}>
                <ShieldCheck className="h-3.5 w-3.5" /> {tr("Save Changes")}
              </Button>
            </div>
            <div className="overflow-x-auto rounded-xl border border-border">
              <table className="w-full text-xs">
                <thead className="bg-muted-bg text-fg-muted">
                  <tr>
                    <th className="px-3 py-2 text-left">{tr("Module")}</th>
                    <th className="px-3 py-2 text-left">{tr("Capabilities")}</th>
                    <th className="px-3 py-2 text-right">{tr("Presets")}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {modules.map((m) => {
                    const flags = matrix[selectedRole]?.[m.code] || {};
                    return (
                      <tr key={m.code} className="hover:bg-muted-bg/40">
                        <td className="px-3 py-2 font-medium text-fg whitespace-nowrap">{tr(m.name)}</td>
                        <td className="px-3 py-2">
                          <div className="flex flex-wrap gap-1">
                            {ALL_FLAGS.map((f) => (
                              <button
                                key={f}
                                type="button"
                                onClick={() => toggleFlag(selectedRole, m.code, f)}
                                className={`rounded-md border px-2 py-0.5 text-[10px] font-semibold uppercase transition ${
                                  flags[f]
                                    ? "border-primary bg-accent text-primary"
                                    : "border-border bg-surface text-fg-muted hover:text-fg"
                                }`}
                              >
                                {f}
                              </button>
                            ))}
                          </div>
                        </td>
                        <td className="px-3 py-2 text-right whitespace-nowrap">
                          <div className="inline-flex gap-1">
                            {(["none", "view", "edit", "full"] as const).map((p) => (
                              <button
                                key={p}
                                type="button"
                                onClick={() => applyPreset(selectedRole, m.code, p)}
                                className="rounded bg-muted-bg px-1.5 py-0.5 text-[10px] text-fg-muted hover:text-fg"
                              >
                                {p}
                              </button>
                            ))}
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* View 3: Role Directory */}
      {view === "directory" && (
        <div className="grid grid-cols-1 gap-3 md:grid-cols-2 lg:grid-cols-3">
          {roles.map((r) => {
            const cov = roleCoverage(r.code);
            return (
              <div key={r.code} className="rounded-xl border border-border bg-surface p-4 space-y-2.5">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-semibold text-fg">{r.name}</span>
                  <Badge tone="primary">{r.code}</Badge>
                </div>
                <p className="text-xs text-fg-muted">{r.description}</p>
                <div className="space-y-1">
                  <div className="flex justify-between text-[11px] text-fg-muted tabular-nums">
                    <span>Module Coverage</span>
                    <span className="font-semibold text-fg">{cov}%</span>
                  </div>
                  <div className="h-2 w-full rounded-full bg-muted-bg overflow-hidden">
                    <div className="h-full bg-primary rounded-full" style={{ width: `${cov}%` }} />
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
