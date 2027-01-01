"use client";

import React, { useEffect, useState } from "react";
import { Wallet } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Input, PageHeader, Section, statusTone } from "@/components/ui";
import { apiFetch, fmtUsd } from "@/lib/api";
import { tr } from "@/lib/i18n";

export default function ShiftReviewWorkspace() {
  const [shifts, setShifts] = useState<Record<string, unknown>[]>([]);
  const [countedMap, setCountedMap] = useState<Record<string, string>>({});
  const [msg, setMsg] = useState<string | null>(null);

  const load = () => {
    apiFetch<{ items: Record<string, unknown>[] }>("/shifts").then((r) => setShifts(r.items || [])).catch(() => {});
  };

  useEffect(() => {
    load();
  }, []);

  const closeShift = async (shiftId: string) => {
    setMsg(null);
    const counted = Number(countedMap[shiftId] ?? 0);
    try {
      const res = await apiFetch<{ expected: number; counted: number; variance: number; status: string }>(
        `/shifts/${shiftId}/close`,
        { method: "POST", body: JSON.stringify({ counted }) }
      );
      setMsg(`Shift closed · Expected ${fmtUsd(res.expected)} | Counted ${fmtUsd(res.counted)} | Variance ${fmtUsd(res.variance)} (${res.status})`);
      load();
    } catch (err) {
      setMsg(err instanceof Error ? err.message : "Failed to close shift");
    }
  };

  return (
    <AppShell>
      <div className="space-y-5">
        <PageHeader
          icon={<Wallet className="h-5 w-5" />}
          title="Shift Review"
          subtitle="Dual-currency drawer reconciliation, signed cash entries (excluding KHQR), and variance disposition"
        />
        {msg && <div className="rounded-xl border border-info/25 bg-info-soft px-4 py-2.5 text-xs text-info font-medium">{msg}</div>}

        <Section title="Register Shifts" flush>
          <div className="divide-y divide-border">
            {shifts.map((s) => {
              const sid = String(s.id);
              return (
                <div key={sid} className="flex flex-wrap items-center justify-between gap-3 px-4 py-3.5 text-xs">
                  <div>
                    <div className="font-semibold text-fg">
                      {String(s.shift_no)} · <span className="text-primary">{String(s.currency)}</span>
                    </div>
                    <div className="text-fg-muted tabular-nums">Opening Float: {fmtUsd(Number(s.opening))}</div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge tone={statusTone(String(s.status))} dot>{String(s.status)}</Badge>
                    {String(s.status) === "OPEN" && (
                      <>
                        <Input
                          type="number"
                          step="0.01"
                          value={countedMap[sid] || ""}
                          onChange={(e) => setCountedMap((p) => ({ ...p, [sid]: e.target.value }))}
                          placeholder={tr("Counted cash")}
                          className="w-32 h-8"
                        />
                        <Button onClick={() => closeShift(sid)}>Close Drawer</Button>
                      </>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </Section>
      </div>
    </AppShell>
  );
}
