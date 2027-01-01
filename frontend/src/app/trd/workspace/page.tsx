"use client";

import React, { useEffect, useState } from "react";
import { Repeat } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, PageHeader, Section, statusTone } from "@/components/ui";
import { apiFetch, fmtUsd } from "@/lib/api";

export default function TradeInWorkspace() {
  const [offers, setOffers] = useState<Record<string, unknown>[]>([]);
  const [acquisitions, setAcquisitions] = useState<Record<string, unknown>[]>([]);
  const [msg, setMsg] = useState<string | null>(null);

  const load = () => {
    apiFetch<{ items: Record<string, unknown>[] }>("/trade-offers").then((r) => setOffers(r.items || [])).catch(() => {});
    apiFetch<{ items: Record<string, unknown>[] }>("/acquisitions").then((r) => setAcquisitions(r.items || [])).catch(() => {});
  };

  useEffect(() => {
    load();
  }, []);

  const acquire = async (offerId: string) => {
    setMsg(null);
    try {
      await apiFetch("/trade-ins/acquire", {
        method: "POST",
        body: JSON.stringify({ offer_id: offerId, settlement_ref: `TRD-SET-${Date.now()}` }),
      });
      setMsg("Used device acquired into store custody (resale gated pending data clearance).");
      load();
    } catch (err) {
      setMsg(err instanceof Error ? err.message : "Failed");
    }
  };

  const releaseResale = async (acqId: string) => {
    setMsg(null);
    try {
      await apiFetch(`/trade-ins/${acqId}/release-resale`, { method: "POST" });
      setMsg("Data clearance verified; device released for POS resale.");
      load();
    } catch (err) {
      setMsg(err instanceof Error ? err.message : "Failed");
    }
  };

  return (
    <AppShell>
      <div className="space-y-5">
        <PageHeader
          icon={<Repeat className="h-5 w-5" />}
          title="Trade-in Settlement"
          subtitle="Customer trade offers, one-time carrying-cost acquisition, and data-clearance resale gate"
        />
        {msg && <div className="rounded-xl border border-info/25 bg-info-soft px-4 py-2.5 text-xs text-info font-medium">{msg}</div>}

        <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
          <Section title="Pending & Accepted Trade Offers" flush>
            <div className="divide-y divide-border">
              {offers.map((o) => (
                <div key={String(o.id)} className="flex items-center justify-between px-4 py-3 text-xs">
                  <div>
                    <div className="font-semibold tabular-nums">{fmtUsd(Number(o.amount))} ({String(o.currency)})</div>
                    <Badge tone={statusTone(String(o.status))} dot>{String(o.status)}</Badge>
                  </div>
                  {String(o.status) === "PENDING" && (
                    <Button onClick={() => acquire(String(o.id))}>Accept & Acquire</Button>
                  )}
                </div>
              ))}
            </div>
          </Section>

          <Section title="Acquired Used Units & Resale Gate" flush>
            <div className="divide-y divide-border">
              {acquisitions.map((a) => (
                <div key={String(a.id)} className="flex items-center justify-between px-4 py-3 text-xs">
                  <div>
                    <div className="font-semibold tabular-nums">{String(a.settlement_ref)} · {fmtUsd(Number(a.cost))}</div>
                    <Badge tone={a.data_cleared ? "success" : "warning"} dot>
                      {a.data_cleared ? "Resale Cleared" : "Pending Data Clearance"}
                    </Badge>
                  </div>
                  {!a.data_cleared && (
                    <Button variant="secondary" onClick={() => releaseResale(String(a.id))}>
                      Approve & Release
                    </Button>
                  )}
                </div>
              ))}
              {acquisitions.length === 0 && <div className="p-6 text-center text-xs text-fg-muted">No acquisitions yet</div>}
            </div>
          </Section>
        </div>
      </div>
    </AppShell>
  );
}
