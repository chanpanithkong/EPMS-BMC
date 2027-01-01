"use client";

import React, { useEffect, useState } from "react";
import { Wrench } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, PageHeader, Section, statusTone } from "@/components/ui";
import { apiFetch } from "@/lib/api";

export default function ServiceCollectionWorkspace() {
  const [jobs, setJobs] = useState<Record<string, unknown>[]>([]);
  const [msg, setMsg] = useState<string | null>(null);

  const load = () => {
    apiFetch<{ items: Record<string, unknown>[] }>("/jobs").then((r) => setJobs(r.items || [])).catch(() => {});
  };

  useEffect(() => {
    load();
  }, []);

  const handover = async (jobId: string) => {
    setMsg(null);
    try {
      await apiFetch(`/repairs/${jobId}/handover`, {
        method: "POST",
        body: JSON.stringify({
          recipient_ref: "Customer ID Verified",
          handover_proof: "Signed Repair Collection Slip",
          mark_settled: true,
        }),
      });
      setMsg("Customer handover recorded and locked against duplicate delivery.");
      load();
    } catch (err) {
      setMsg(err instanceof Error ? err.message : "Failed");
    }
  };

  return (
    <AppShell>
      <div className="space-y-5">
        <PageHeader
          icon={<Wrench className="h-5 w-5" />}
          title="Service Collection"
          subtitle="Customer-owned repair desk intake, revisioned estimates, spare parts, and verified handover"
        />
        {msg && <div className="rounded-xl border border-info/25 bg-info-soft px-4 py-2.5 text-xs text-info font-medium">{msg}</div>}

        <Section title="Active & Delivered Repair Jobs" flush>
          <div className="divide-y divide-border">
            {jobs.map((j) => (
              <div key={String(j.id)} className="flex flex-wrap items-center justify-between gap-3 px-4 py-3.5 text-xs">
                <div className="space-y-1">
                  <div className="font-semibold text-fg">{String(j.job_no)}</div>
                  <div className="text-fg-muted">{String(j.fault_note || "")}</div>
                </div>
                <div className="flex items-center gap-2">
                  <Badge tone={statusTone(String(j.status))} dot>{String(j.status)}</Badge>
                  {!j.delivered && (
                    <Button onClick={() => handover(String(j.id))}>Settle & Handover</Button>
                  )}
                </div>
              </div>
            ))}
          </div>
        </Section>
      </div>
    </AppShell>
  );
}
