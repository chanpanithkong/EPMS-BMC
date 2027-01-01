"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  DollarSign,
  LayoutDashboard,
  Receipt,
  ShoppingCart,
  Smartphone,
  TrendingUp,
  Wrench,
} from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { useAuth } from "@/components/auth-provider";
import { Donut, TrendChart } from "@/components/charts";
import { PageSkeleton } from "@/components/skeletons";
import { Badge, Button, PageHeader, Section, StatCard, statusTone } from "@/components/ui";
import { apiFetch, fmtUsd } from "@/lib/api";
import { tr, tStatus } from "@/lib/i18n";

interface DashboardData {
  period: string;
  kpis: {
    revenue_usd: number;
    gross_profit_usd: number | null;
    margin_pct: number | null;
    invoices_count: number;
    avg_ticket_usd: number;
    available_devices: number;
    open_repairs: number;
  };
  trend: { label: string; revenue: number; profit: number; orders: number }[];
  tender_mix: { name: string; value: number }[];
  queues: { label: string; count: number; href: string; tone: "success" | "warning" | "info" }[];
  recent_sales: {
    id: string;
    invoice_number: string;
    currency: string;
    total: number;
    discount: number;
    status: string;
    created_at: string;
  }[];
}

const PERIODS = [
  { id: "TODAY", label: "Today" },
  { id: "7D", label: "7 Days" },
  { id: "MTD", label: "Month to Date" },
  { id: "YTD", label: "Year to Date" },
];

export default function DashboardPage() {
  const { user, activeOutlet } = useAuth();
  const [period, setPeriod] = useState("YTD");
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!user) return;
    setLoading(true);
    const qs = new URLSearchParams({ period });
    apiFetch<DashboardData>(`/dashboard/summary?${qs.toString()}`)
      .then(setData)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [user, period, activeOutlet?.id]);

  return (
    <AppShell>
      {loading && !data ? (
        <PageSkeleton />
      ) : (
        <div className="space-y-6">
          <PageHeader
            icon={<LayoutDashboard className="h-5 w-5" />}
            title="Executive Dashboard"
            subtitle={`Welcome back, ${user?.full_name || "Operator"} · ${activeOutlet?.display_name || "All Outlets"}`}
            action={
              <div className="flex flex-wrap items-center gap-2">
                <div className="inline-flex h-9 items-center rounded-lg border border-border bg-surface p-0.5">
                  {PERIODS.map((p) => (
                    <button
                      key={p.id}
                      type="button"
                      onClick={() => setPeriod(p.id)}
                      className={`h-8 rounded-md px-2.5 text-xs font-semibold transition whitespace-nowrap ${
                        period === p.id ? "bg-primary text-primary-fg" : "text-fg-muted hover:text-fg"
                      }`}
                    >
                      {tr(p.label)}
                    </button>
                  ))}
                </div>
                <Link href="/pos/workspace">
                  <Button>
                    <ShoppingCart className="h-3.5 w-3.5" /> {tr("Counter Checkout")}
                  </Button>
                </Link>
              </div>
            }
          />

          {/* KPI Strip */}
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
            <StatCard
              label="Revenue"
              value={fmtUsd(data?.kpis.revenue_usd)}
              subvalue={`${data?.kpis.invoices_count || 0} posted invoices`}
              icon={<DollarSign className="h-4 w-4" />}
              tone="primary"
            />
            <StatCard
              label="Gross Profit"
              value={data?.kpis.gross_profit_usd !== null && data?.kpis.gross_profit_usd !== undefined ? fmtUsd(data.kpis.gross_profit_usd) : "Restricted"}
              subvalue={data?.kpis.margin_pct !== null && data?.kpis.margin_pct !== undefined ? `${data.kpis.margin_pct}% realized margin` : "Role cost scope"}
              icon={<TrendingUp className="h-4 w-4" />}
              tone="success"
            />
            <StatCard
              label="Average Ticket"
              value={fmtUsd(data?.kpis.avg_ticket_usd)}
              subvalue="Per posted checkout"
              icon={<Receipt className="h-4 w-4" />}
              tone="info"
            />
            <StatCard
              label="Available Devices"
              value={data?.kpis.available_devices ?? 0}
              subvalue="IMEI & Serialized ready"
              icon={<Smartphone className="h-4 w-4" />}
              tone="success"
            />
            <StatCard
              label="Open Repairs"
              value={data?.kpis.open_repairs ?? 0}
              subvalue="Workshop & service desk"
              icon={<Wrench className="h-4 w-4" />}
              tone="warning"
            />
          </div>

          {/* Recharts Analytics */}
          <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
            <div className="lg:col-span-8">
              <Section title="Revenue & Profit Trend" description="Realized net proceeds vs historical cost">
                <TrendChart data={data?.trend || []} />
              </Section>
            </div>
            <div className="lg:col-span-4">
              <Section title="Tender Mix" description="Split settlement distribution (USD eq.)">
                <Donut data={data?.tender_mix || []} />
              </Section>
            </div>
          </div>

          {/* Operational Queues & Recent Sales */}
          <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
            <div className="lg:col-span-5">
              <Section title="Operational Queues" description="Live store custody & service counters">
                <div className="space-y-2.5">
                  {(data?.queues || []).map((q) => (
                    <Link
                      key={q.label}
                      href={q.href}
                      className="flex items-center justify-between rounded-xl border border-border bg-surface px-3.5 py-2.5 hover:border-primary/40 transition"
                    >
                      <span className="text-xs font-medium text-fg">{q.label}</span>
                      <Badge tone={q.tone} dot>
                        {String(q.count)}
                      </Badge>
                    </Link>
                  ))}
                </div>
              </Section>
            </div>

            <div className="lg:col-span-7">
              <Section title="Recent Sales" description="Latest posted counter invoices" flush>
                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead className="bg-muted-bg text-fg-muted">
                      <tr>
                        <th className="px-4 py-2.5 text-left">{tr("Invoice")}</th>
                        <th className="px-4 py-2.5 text-left">{tr("Date")}</th>
                        <th className="px-4 py-2.5 text-right">{tr("Discount")}</th>
                        <th className="px-4 py-2.5 text-right">{tr("Total")}</th>
                        <th className="px-4 py-2.5 text-right">{tr("Status")}</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-border">
                      {(data?.recent_sales || []).map((s) => (
                        <tr key={s.id} className="hover:bg-muted-bg/40">
                          <td className="px-4 py-2.5 font-semibold text-primary tabular-nums">{s.invoice_number}</td>
                          <td className="px-4 py-2.5 text-fg-muted tabular-nums">{s.created_at.slice(0, 16).replace("T", " ")}</td>
                          <td className="px-4 py-2.5 text-right tabular-nums text-fg-muted">{fmtUsd(s.discount)}</td>
                          <td className="px-4 py-2.5 text-right font-semibold tabular-nums text-fg">{fmtUsd(s.total)}</td>
                          <td className="px-4 py-2.5 text-right">
                            <Badge tone={statusTone(s.status)} dot>
                              {tStatus(s.status)}
                            </Badge>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </Section>
            </div>
          </div>
        </div>
      )}
    </AppShell>
  );
}
