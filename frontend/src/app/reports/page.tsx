"use client";

import React, { useEffect, useState } from "react";
import { BarChart3, Download, FileSpreadsheet, FileText } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { useAuth } from "@/components/auth-provider";
import { Badge, Button, Input, PageHeader, Section } from "@/components/ui";
import { apiFetch, downloadFile, fmtUsd } from "@/lib/api";
import { tr } from "@/lib/i18n";

interface ReportItem {
  code: string;
  title: string;
  domain: string;
}

interface ReportResult {
  code: string;
  title: string;
  columns: string[];
  rows: Record<string, unknown>[];
  total_rows: number;
}

interface TrialBalance {
  total_debit: number;
  total_credit: number;
  balanced: boolean;
  items: {
    id: string;
    source_ref: string;
    account_code: string;
    account_name: string;
    debit: number;
    credit: number;
    currency: string;
    posting_date: string;
  }[];
}

export default function ReportsPage() {
  const { locale } = useAuth();
  const [mode, setMode] = useState<"explorer" | "journal">("explorer");
  const [catalog, setCatalog] = useState<ReportItem[]>([]);
  const [query, setQuery] = useState("");
  const [selectedCode, setSelectedCode] = useState("RPT-01");
  const [reportData, setReportData] = useState<ReportResult | null>(null);
  const [trial, setTrial] = useState<TrialBalance | null>(null);

  useEffect(() => {
    apiFetch<{ items: ReportItem[] }>("/reports/catalog")
      .then((res) => setCatalog(res.items || []))
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (mode === "explorer") {
      apiFetch<ReportResult>(`/reports/${selectedCode}/run`).then(setReportData).catch(() => {});
    } else {
      apiFetch<TrialBalance>("/journals/trial-balance").then(setTrial).catch(() => {});
    }
  }, [mode, selectedCode]);

  const filtered = catalog.filter(
    (c) =>
      c.title.toLowerCase().includes(query.toLowerCase()) ||
      c.domain.toLowerCase().includes(query.toLowerCase()) ||
      c.code.toLowerCase().includes(query.toLowerCase())
  );

  return (
    <AppShell>
      <div className="space-y-6">
        <PageHeader
          icon={<BarChart3 className="h-5 w-5" />}
          title="Reports"
          subtitle="Operational analytics, Excel & localized A4 PDF exports, and balanced double-entry journals"
          action={
            <div className="inline-flex h-9 items-center rounded-lg border border-border bg-surface p-0.5">
              <button
                type="button"
                onClick={() => setMode("explorer")}
                className={`h-8 rounded-md px-3 text-xs font-semibold transition ${
                  mode === "explorer" ? "bg-primary text-primary-fg" : "text-fg-muted hover:text-fg"
                }`}
              >
                {tr("Report Explorer")}
              </button>
              <button
                type="button"
                onClick={() => setMode("journal")}
                className={`h-8 rounded-md px-3 text-xs font-semibold transition ${
                  mode === "journal" ? "bg-primary text-primary-fg" : "text-fg-muted hover:text-fg"
                }`}
              >
                {tr("Double-Entry Journal")}
              </button>
            </div>
          }
        />

        {mode === "explorer" ? (
          <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
            <div className="lg:col-span-4 space-y-3">
              <Input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search" />
              <div className="max-h-[600px] overflow-y-auto space-y-1.5 pr-1">
                {filtered.map((item) => (
                  <button
                    key={item.code}
                    type="button"
                    onClick={() => setSelectedCode(item.code)}
                    className={`w-full rounded-xl border p-3 text-left transition ${
                      selectedCode === item.code
                        ? "border-primary bg-accent text-primary"
                        : "border-border bg-card text-fg hover:bg-muted-bg"
                    }`}
                  >
                    <div className="flex items-center justify-between text-xs font-semibold">
                      <span>{item.title}</span>
                      <span className="text-[10px] opacity-75">{item.domain}</span>
                    </div>
                  </button>
                ))}
              </div>
            </div>

            <div className="lg:col-span-8">
              <Section
                title={reportData?.title || "Report Output"}
                description={`${reportData?.total_rows ?? 0} rows · Scoped to authorized outlets`}
                actions={
                  <>
                    <Button
                      variant="secondary"
                      onClick={() => downloadFile(`/reports/${selectedCode}/export.xlsx`, `${selectedCode}.xlsx`)}
                    >
                      <FileSpreadsheet className="h-3.5 w-3.5" /> {tr("Export Excel")}
                    </Button>
                    <Button
                      onClick={() =>
                        downloadFile(`/reports/${selectedCode}/export.pdf?locale=${locale}`, `${selectedCode}_${locale}.pdf`)
                      }
                    >
                      <FileText className="h-3.5 w-3.5" /> {tr("Export PDF")}
                    </Button>
                  </>
                }
                flush
              >
                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead className="bg-muted-bg text-fg-muted">
                      <tr>
                        {(reportData?.columns || []).map((c) => (
                          <th key={c} className="px-4 py-2.5 text-left uppercase tracking-wider text-[10px]">
                            {c.replace(/_/g, " ")}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-border">
                      {(reportData?.rows || []).map((row, idx) => (
                        <tr key={idx} className="hover:bg-muted-bg/40">
                          {(reportData?.columns || []).map((c) => (
                            <td key={c} className="px-4 py-2.5 tabular-nums text-fg">
                              {String(row[c] ?? "—")}
                            </td>
                          ))}
                        </tr>
                      ))}
                      {(reportData?.rows || []).length === 0 && (
                        <tr>
                          <td colSpan={Math.max(1, reportData?.columns.length || 1)} className="px-4 py-8 text-center text-fg-muted">
                            No rows matched for this report
                          </td>
                        </tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </Section>
            </div>
          </div>
        ) : (
          <Section
            title="Double-Entry Journal"
            description="Currency-balanced retail revenue, tender clearing, and COGS entries"
            actions={
              <div className="flex items-center gap-3 text-xs tabular-nums">
                <span>
                  DR: <strong>{fmtUsd(trial?.total_debit)}</strong>
                </span>
                <span>
                  CR: <strong>{fmtUsd(trial?.total_credit)}</strong>
                </span>
                <Badge tone={trial?.balanced ? "success" : "danger"} dot>
                  {trial?.balanced ? "Balanced" : "Unbalanced"}
                </Badge>
              </div>
            }
            flush
          >
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead className="bg-muted-bg text-fg-muted">
                  <tr>
                    <th className="px-4 py-2.5 text-left">{tr("Date")}</th>
                    <th className="px-4 py-2.5 text-left">{tr("Source Ref")}</th>
                    <th className="px-4 py-2.5 text-left">{tr("Account")}</th>
                    <th className="px-4 py-2.5 text-right">{tr("Debit")}</th>
                    <th className="px-4 py-2.5 text-right">{tr("Credit")}</th>
                    <th className="px-4 py-2.5 text-right">{tr("Currency")}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {(trial?.items || []).map((e) => (
                    <tr key={e.id} className="hover:bg-muted-bg/40">
                      <td className="px-4 py-2 tabular-nums text-fg-muted">{e.posting_date}</td>
                      <td className="px-4 py-2 font-semibold text-primary tabular-nums">{e.source_ref}</td>
                      <td className="px-4 py-2 text-fg">
                        <span className="font-mono text-fg-muted mr-1.5">{e.account_code}</span>
                        {e.account_name}
                      </td>
                      <td className="px-4 py-2 text-right tabular-nums">{e.debit > 0 ? fmtUsd(e.debit) : "—"}</td>
                      <td className="px-4 py-2 text-right tabular-nums">{e.credit > 0 ? fmtUsd(e.credit) : "—"}</td>
                      <td className="px-4 py-2 text-right">{e.currency}</td>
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
