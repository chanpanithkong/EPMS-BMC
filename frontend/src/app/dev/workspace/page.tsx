"use client";

import React, { useState } from "react";
import { Eye, Search, Smartphone } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Input, PageHeader, Section, statusTone } from "@/components/ui";
import { apiFetch, fmtUsd } from "@/lib/api";
import { tr } from "@/lib/i18n";

interface DeviceLookupRes {
  device: {
    id: string;
    unit_code: string;
    sku: string;
    name_en: string;
    owner_kind: string;
    condition_grade: string;
    status_code: string;
    resale_cleared: boolean;
    cost: number | null;
  };
  identifiers: { id: string; kind: string; slot_no: number; masked_value: string; active: boolean }[];
  events: { id: string; event_type: string; source_ref: string; occurred_at: string; previous_state?: string; new_state?: string }[];
  entitlements: { id: string; starts_on: string; ends_before: string; eligible_today: boolean; status: string }[];
}

export default function UnitHistoryWorkspace() {
  const [query, setQuery] = useState("013948001234569");
  const [data, setData] = useState<DeviceLookupRes | null>(null);
  const [revealed, setRevealed] = useState<{ kind: string; slot_no: number; value: string }[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  const lookup = async (e?: React.FormEvent) => {
    e?.preventDefault();
    setError(null);
    setRevealed(null);
    try {
      const res = await apiFetch<DeviceLookupRes>(`/devices/lookup?q=${encodeURIComponent(query)}`);
      setData(res);
    } catch (err) {
      setData(null);
      setError(err instanceof Error ? err.message : "Not found");
    }
  };

  const revealIds = async () => {
    if (!data) return;
    const res = await apiFetch<{ identifiers: { kind: string; slot_no: number; value: string }[] }>(
      `/devices/${data.device.id}/reveal-identifiers`,
      { method: "POST" }
    );
    setRevealed(res.identifiers);
  };

  return (
    <AppShell>
      <div className="space-y-5">
        <PageHeader
          icon={<Smartphone className="h-5 w-5" />}
          title="Unit History"
          subtitle="Trace any physical handset or laptop across receipt, movements, sale, warranty, return, and repair"
        />

        <Section title="Lookup by IMEI, Serial, or Unit Code">
          <form onSubmit={lookup} className="flex gap-2">
            <Input value={query} onChange={(e) => setQuery(e.target.value)} placeholder={tr("Enter IMEI, serial, or unit code")} />
            <Button type="submit">
              <Search className="h-4 w-4" /> Lookup
            </Button>
          </form>
          {error && <div className="mt-3 text-xs text-danger">{error}</div>}
        </Section>

        {data && (
          <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
            <div className="lg:col-span-5 space-y-4">
              <Section
                title={data.device.unit_code}
                description={`${data.device.sku} · ${data.device.name_en}`}
                actions={
                  <Button variant="secondary" onClick={revealIds}>
                    <Eye className="h-3.5 w-3.5" /> Reveal IMEI (Audited)
                  </Button>
                }
              >
                <div className="space-y-2 text-xs">
                  <div className="flex justify-between">
                    <span className="text-fg-muted">Ownership</span>
                    <Badge tone="info">{data.device.owner_kind}</Badge>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-fg-muted">Condition</span>
                    <span className="font-semibold">{data.device.condition_grade}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-fg-muted">Custody State</span>
                    <Badge tone={statusTone(data.device.status_code)} dot>{data.device.status_code}</Badge>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-fg-muted">Acquisition Cost</span>
                    <span className="font-semibold tabular-nums">
                      {data.device.cost !== null ? fmtUsd(data.device.cost) : "Restricted"}
                    </span>
                  </div>
                  <div className="border-t border-border pt-2 space-y-1">
                    <div className="text-[11px] font-semibold text-fg-muted">Hardware Identifiers</div>
                    {(revealed || data.identifiers).map((i, idx) => (
                      <div key={idx} className="flex justify-between font-mono text-xs">
                        <span>{i.kind} (Slot {i.slot_no})</span>
                        <span>{"value" in i ? i.value : i.masked_value}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </Section>
            </div>

            <div className="lg:col-span-7">
              <Section title="Device Lifecycle Events" flush>
                <div className="divide-y divide-border">
                  {data.events.map((ev) => (
                    <div key={ev.id} className="flex items-center justify-between px-4 py-3 text-xs">
                      <div>
                        <div className="font-semibold text-fg">{ev.event_type}</div>
                        <div className="text-[11px] text-fg-muted">Ref: {ev.source_ref}</div>
                      </div>
                      <div className="text-right tabular-nums text-fg-muted">
                        <div>{ev.occurred_at.slice(0, 19).replace("T", " ")}</div>
                        {ev.new_state && <Badge tone={statusTone(ev.new_state)}>{ev.new_state}</Badge>}
                      </div>
                    </div>
                  ))}
                </div>
              </Section>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
