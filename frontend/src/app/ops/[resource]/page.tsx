"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { Database, Plus, RefreshCw } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { TableSkeleton } from "@/components/skeletons";
import {
  Badge,
  Button,
  Input,
  Modal,
  PageHeader,
  PaginationBar,
  Section,
  Select,
  statusTone,
} from "@/components/ui";
import { apiFetch } from "@/lib/api";
import { tr, tStatus } from "@/lib/i18n";
import { getResourceMeta } from "@/lib/ops-catalog";

export default function OpsResourcePage() {
  const params = useParams<{ resource: string }>();
  const slug = String(params?.resource || "devices");
  const meta = getResourceMeta(slug);

  const [items, setItems] = useState<Record<string, unknown>[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(25);
  const [totalPages, setTotalPages] = useState(1);
  const [q, setQ] = useState("");
  const [loading, setLoading] = useState(true);
  const [createOpen, setCreateOpen] = useState(false);
  const [formState, setFormState] = useState<Record<string, string>>({});
  const [feedback, setFeedback] = useState<string | null>(null);

  const fetchRows = useCallback(async () => {
    setLoading(true);
    try {
      const qs = new URLSearchParams({
        page: String(page),
        page_size: String(pageSize),
      });
      if (q.trim()) qs.set("q", q.trim());
      const res = await apiFetch<{
        items: Record<string, unknown>[];
        total: number;
        total_pages: number;
      }>(`/${slug}?${qs.toString()}`);
      setItems(res.items || []);
      setTotal(res.total || 0);
      setTotalPages(res.total_pages || 1);
    } catch (err) {
      setFeedback(err instanceof Error ? err.message : "Failed to load");
    } finally {
      setLoading(false);
    }
  }, [slug, page, pageSize, q]);

  useEffect(() => {
    fetchRows();
  }, [fetchRows]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setFeedback(null);
    try {
      await apiFetch(`/${slug}`, { method: "POST", body: JSON.stringify(formState) });
      setCreateOpen(false);
      setFormState({});
      fetchRows();
    } catch (err) {
      setFeedback(err instanceof Error ? err.message : "Create failed");
    }
  };

  const runAction = async (id: string, action: string) => {
    setFeedback(null);
    try {
      await apiFetch(`/${slug}/${id}/${action}`, { method: "POST", body: JSON.stringify({}) });
      fetchRows();
    } catch (err) {
      setFeedback(err instanceof Error ? err.message : "Action failed");
    }
  };

  const columns =
    meta.columns.length > 0
      ? meta.columns
      : items[0]
      ? Object.keys(items[0]).filter((k) => !["id", "merchant_id", "outlet_id", "created_by", "updated_by", "row_version"].includes(k)).slice(0, 7)
      : ["id", "status"];

  return (
    <AppShell>
      <div className="space-y-5">
        <PageHeader
          icon={<Database className="h-5 w-5" />}
          title={meta.title}
          subtitle={meta.moduleLabel}
          action={
            <div className="flex items-center gap-2">
              <Button variant="secondary" onClick={fetchRows}>
                <RefreshCw className="h-3.5 w-3.5" /> {tr("Refresh")}
              </Button>
              {meta.createFields.length > 0 && (
                <Button onClick={() => setCreateOpen(true)}>
                  <Plus className="h-3.5 w-3.5" /> {tr("Create")}
                </Button>
              )}
            </div>
          }
        />

        {feedback && (
          <div className="rounded-xl border border-danger/25 bg-danger-soft px-4 py-2.5 text-xs text-danger">
            {feedback}
          </div>
        )}

        <Section
          title={meta.title}
          description={`${total} total records`}
          actions={
            <div className="w-64">
              <Input
                value={q}
                onChange={(e) => {
                  setQ(e.target.value);
                  setPage(1);
                }}
                placeholder="Search"
                className="h-8"
              />
            </div>
          }
          flush
        >
          {loading ? (
            <TableSkeleton rows={6} />
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead className="bg-muted-bg text-fg-muted">
                  <tr>
                    {columns.map((c) => (
                      <th key={c} className="px-4 py-2.5 text-left uppercase tracking-wider text-[10px]">
                        {c.replace(/_/g, " ")}
                      </th>
                    ))}
                    {meta.actions.length > 0 && <th className="px-4 py-2.5 text-right uppercase text-[10px]">{tr("Actions")}</th>}
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {items.map((row) => (
                    <tr key={String(row.id)} className="hover:bg-muted-bg/40">
                      {columns.map((c) => {
                        const val = row[c];
                        if (c === "status" || c === "status_code") {
                          return (
                            <td key={c} className="px-4 py-2.5">
                              <Badge tone={statusTone(String(val))} dot>
                                {tStatus(String(val))}
                              </Badge>
                            </td>
                          );
                        }
                        if (typeof val === "boolean") {
                          return (
                            <td key={c} className="px-4 py-2.5">
                              <Badge tone={val ? "success" : "neutral"}>{val ? "Yes" : "No"}</Badge>
                            </td>
                          );
                        }
                        return (
                          <td key={c} className="px-4 py-2.5 tabular-nums text-fg max-w-[240px] truncate">
                            {val === null || val === undefined ? "—" : String(val)}
                          </td>
                        );
                      })}
                      {meta.actions.length > 0 && (
                        <td className="px-4 py-2.5 text-right whitespace-nowrap">
                          <div className="inline-flex gap-1">
                            {meta.actions.map((act) => (
                              <button
                                key={act}
                                type="button"
                                onClick={() => runAction(String(row.id), act)}
                                className="rounded-md border border-border bg-surface px-2 py-1 text-[10px] font-semibold uppercase text-fg-muted hover:border-primary hover:text-primary transition"
                              >
                                {act}
                              </button>
                            ))}
                          </div>
                        </td>
                      )}
                    </tr>
                  ))}
                  {items.length === 0 && (
                    <tr>
                      <td colSpan={columns.length + 1} className="px-4 py-8 text-center text-fg-muted">
                        No records found
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          )}
          <PaginationBar
            page={page}
            totalPages={totalPages}
            total={total}
            pageSize={pageSize}
            onPageChange={setPage}
            onPageSizeChange={(ps) => {
              setPageSize(ps);
              setPage(1);
            }}
          />
        </Section>
      </div>

      <Modal open={createOpen} onClose={() => setCreateOpen(false)} title={`Create ${meta.title}`}>
        <form onSubmit={handleCreate} className="space-y-3">
          {meta.createFields.map((f) => (
            <div key={f.name} className="space-y-1">
              <label className="text-xs font-semibold text-fg">{f.label}</label>
              {f.type === "select" && f.options ? (
                <Select
                  value={formState[f.name] || f.options[0]}
                  onChange={(v) => setFormState((p) => ({ ...p, [f.name]: v }))}
                  options={f.options.map((o) => ({ value: o, label: o }))}
                  className="w-full"
                />
              ) : (
                <Input
                  type={f.type || "text"}
                  required={f.required}
                  value={formState[f.name] || ""}
                  onChange={(e) => setFormState((p) => ({ ...p, [f.name]: e.target.value }))}
                />
              )}
            </div>
          ))}
          <div className="flex justify-end gap-2 pt-2">
            <Button type="button" variant="secondary" onClick={() => setCreateOpen(false)}>
              {tr("Cancel")}
            </Button>
            <Button type="submit">{tr("Create")}</Button>
          </div>
        </form>
      </Modal>
    </AppShell>
  );
}
