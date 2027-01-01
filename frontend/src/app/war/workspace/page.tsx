"use client";

import React, { useEffect, useState } from "react";
import { ShieldCheck } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Input, PageHeader, Section, statusTone } from "@/components/ui";
import { apiFetch } from "@/lib/api";
import { tr } from "@/lib/i18n";

export default function CoverageReviewWorkspace() {
  const [imei, setImei] = useState("359900001000001");
  const [checkRes, setCheckRes] = useState<{
    entitlement_id: string;
    starts_on: string;
    ends_before: string;
    eligible: boolean;
    status: string;
  } | null>(null);
  const [claims, setClaims] = useState<Record<string, unknown>[]>([]);
  const [cases, setCases] = useState<Record<string, unknown>[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiFetch<{ items: Record<string, unknown>[] }>("/claims").then((r) => setClaims(r.items || [])).catch(() => {});
    apiFetch<{ items: Record<string, unknown>[] }>("/supplier-cases").then((r) => setCases(r.items || [])).catch(() => {});
  }, []);

  const checkCoverage = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      const res = await apiFetch<NonNullable<typeof checkRes>>(`/warranty/check?identifier=${encodeURIComponent(imei)}`);
      setCheckRes(res);
    } catch (err) {
      setCheckRes(null);
      setError(err instanceof Error ? err.message : "No entitlement found");
    }
  };

  return (
    <AppShell>
      <div className="space-y-5">
        <PageHeader
          icon={<ShieldCheck className="h-5 w-5" />}
          title="Coverage Review"
          subtitle="Inclusive-start / exclusive-end warranty verification, claims, and distributor RMA cases"
        />

        <Section title="Verify Device Warranty Entitlement">
          <form onSubmit={checkCoverage} className="flex gap-2">
            <Input value={imei} onChange={(e) => setImei(e.target.value)} placeholder={tr("Scan or enter IMEI / Serial")} />
            <Button type="submit">Check Coverage</Button>
          </form>
          {error && <div className="mt-2 text-xs text-danger">{error}</div>}
          {checkRes && (
            <div className="mt-3 flex flex-wrap items-center gap-4 rounded-xl border border-border bg-muted-bg p-3 text-xs tabular-nums">
              <Badge tone={checkRes.eligible ? "success" : "danger"} dot>
                {checkRes.eligible ? "Eligible for Coverage" : "Expired"}
              </Badge>
              <span>Starts On: <strong>{checkRes.starts_on}</strong></span>
              <span>Ends Before (Exclusive): <strong>{checkRes.ends_before}</strong></span>
            </div>
          )}
        </Section>

        <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
          <Section title="Warranty Claims" flush>
            <div className="divide-y divide-border">
              {claims.map((c) => (
                <div key={String(c.id)} className="flex items-center justify-between px-4 py-3 text-xs">
                  <div>
                    <div className="font-semibold text-fg">{String(c.claim_no)}</div>
                    <div className="text-[11px] text-fg-muted">{String(c.symptom_text || "")}</div>
                  </div>
                  <Badge tone={statusTone(String(c.status))} dot>{String(c.status)}</Badge>
                </div>
              ))}
            </div>
          </Section>

          <Section title="Supplier RMA Cases" flush>
            <div className="divide-y divide-border">
              {cases.map((sc) => (
                <div key={String(sc.id)} className="flex items-center justify-between px-4 py-3 text-xs">
                  <div>
                    <div className="font-semibold text-fg">{String(sc.case_ref)}</div>
                    <div className="text-[11px] text-fg-muted">Outcome: {String(sc.outcome_code || "In Progress")}</div>
                  </div>
                  <Badge tone={statusTone(String(sc.status))} dot>{String(sc.status)}</Badge>
                </div>
              ))}
            </div>
          </Section>
        </div>
      </div>
    </AppShell>
  );
}
