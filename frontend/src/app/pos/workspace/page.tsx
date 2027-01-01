"use client";

import React, { useState } from "react";
import { CheckCircle2, Printer, ScanBarcode, ShoppingCart, Trash2 } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { useAuth } from "@/components/auth-provider";
import { Badge, Button, Input, PageHeader, Section, Select } from "@/components/ui";
import { apiFetch, downloadFile, fmtKhr, fmtUsd } from "@/lib/api";
import { tr } from "@/lib/i18n";
import { useBarcodeScanner } from "@/lib/use-barcode-scanner";

interface ScanResult {
  match_type: string;
  eligible: boolean;
  block_reason?: string | null;
  device_id?: string | null;
  unit_code?: string;
  sku_id: string;
  sku: string;
  name_en: string;
  name_km?: string | null;
  tracking_mode: string;
  identifier_masked?: string;
  unit_price: number;
  quantity: number;
}

interface BasketLine {
  key: string;
  sku_id: string;
  sku: string;
  device_id?: string | null;
  name_en: string;
  tracking_mode: string;
  identifier_masked?: string;
  unit_price: number;
  quantity: number;
  highlighted?: boolean;
}

interface TenderRow {
  method: string;
  currency: string;
  received: string;
  provider_ref: string;
}

export default function CounterCheckoutPage() {
  const { activeOutlet, fxUsdKhr, locale } = useAuth();
  const [scanInput, setScanInput] = useState("");
  const [basket, setBasket] = useState<BasketLine[]>([]);
  const [discount, setDiscount] = useState("0");
  const [tenders, setTenders] = useState<TenderRow[]>([
    { method: "CASH", currency: "USD", received: "", provider_ref: "" },
  ]);
  const [feedback, setFeedback] = useState<{ tone: "info" | "warning" | "danger" | "success"; text: string } | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [lastSale, setLastSale] = useState<{ sale_id: string; invoice_number: string; total: number } | null>(null);

  const handleScan = async (rawCode: string) => {
    const code = rawCode.trim();
    if (!code) return;
    setFeedback(null);
    try {
      const res = await apiFetch<ScanResult>(`/pos/scan?code=${encodeURIComponent(code)}`);
      if (!res.eligible) {
        setFeedback({ tone: "danger", text: res.block_reason || "Item is not eligible for retail sale" });
        return;
      }

      // Dual-IMEI / Duplicate Device Highlight (SRS Section 14.1 / BR-POS-02)
      if (res.device_id) {
        const exists = basket.find((b) => b.device_id === res.device_id);
        if (exists) {
          setBasket((prev) =>
            prev.map((b) => ({ ...b, highlighted: b.device_id === res.device_id }))
          );
          setFeedback({
            tone: "info",
            text: `Device ${res.unit_code} is already in basket (dual-IMEI deduplicated). Highlighted existing line.`,
          });
          return;
        }
        setBasket((prev) => [
          ...prev.map((b) => ({ ...b, highlighted: false })),
          {
            key: `dev-${res.device_id}`,
            sku_id: res.sku_id,
            sku: res.sku,
            device_id: res.device_id,
            name_en: res.name_en,
            tracking_mode: res.tracking_mode,
            identifier_masked: res.identifier_masked,
            unit_price: res.unit_price,
            quantity: 1,
            highlighted: true,
          },
        ]);
      } else {
        setBasket((prev) => {
          const idx = prev.findIndex((b) => !b.device_id && b.sku_id === res.sku_id);
          if (idx >= 0) {
            return prev.map((b, i) => (i === idx ? { ...b, quantity: b.quantity + res.quantity } : b));
          }
          return [
            ...prev,
            {
              key: `sku-${res.sku_id}`,
              sku_id: res.sku_id,
              sku: res.sku,
              device_id: null,
              name_en: res.name_en,
              tracking_mode: res.tracking_mode,
              unit_price: res.unit_price,
              quantity: res.quantity,
            },
          ];
        });
      }
      setScanInput("");
    } catch (err) {
      setFeedback({ tone: "danger", text: err instanceof Error ? err.message : "Scan lookup failed" });
    }
  };

  useBarcodeScanner((code) => handleScan(code), true);

  const subtotal = basket.reduce((s, l) => s + l.unit_price * l.quantity, 0);
  const discNum = Math.max(0, Number(discount) || 0);
  const totalDue = Math.max(0, Math.round((subtotal - discNum) * 100) / 100);

  const totalTenderUsd = tenders.reduce((s, t) => {
    const val = Number(t.received) || 0;
    return s + (t.currency === "KHR" ? val / fxUsdKhr : val);
  }, 0);
  const changeUsd = Math.max(0, Math.round((totalTenderUsd - totalDue) * 100) / 100);

  const completeCheckout = async () => {
    if (basket.length === 0) return;
    setSubmitting(true);
    setFeedback(null);
    const idempotencyKey = `pos-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
    try {
      const payload = {
        outlet_id: activeOutlet?.id,
        discount_amount: discNum,
        lines: basket.map((b) => ({
          sku_id: b.sku_id,
          device_id: b.device_id || null,
          quantity: b.quantity,
        })),
        tenders: tenders.map((t) => ({
          method: t.method,
          currency: t.currency,
          received: Number(t.received) || totalDue,
          provider_ref: t.provider_ref || null,
        })),
      };
      const res = await apiFetch<{ sale_id: string; invoice_number: string; total: number }>("/pos/checkout", {
        method: "POST",
        headers: { "Idempotency-Key": idempotencyKey },
        body: JSON.stringify(payload),
      });
      setLastSale(res);
      setBasket([]);
      setDiscount("0");
      setTenders([{ method: "CASH", currency: "USD", received: "", provider_ref: "" }]);
      setFeedback({ tone: "success", text: `Invoice ${res.invoice_number} posted atomically (${fmtUsd(res.total)}).` });
    } catch (err) {
      setFeedback({ tone: "danger", text: err instanceof Error ? err.message : "Checkout failed" });
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AppShell>
      <div className="space-y-5">
        <PageHeader
          icon={<ShoppingCart className="h-5 w-5" />}
          title="Counter Checkout"
          subtitle="HID Barcode & Dual-IMEI Scanner · Mixed Basket · Split USD/KHR & KHQR Settlement"
        />

        <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
          {/* Left: Scanner + Basket */}
          <div className="lg:col-span-7 space-y-4">
            <Section title="Scan IMEI, Serial, or Barcode" description="Supports USB HID wedge scanners (<50ms) and manual entry">
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  handleScan(scanInput);
                }}
                className="flex gap-2"
              >
                <Input
                  value={scanInput}
                  onChange={(e) => setScanInput(e.target.value)}
                  placeholder="Scan IMEI, Serial, or Barcode"
                  autoFocus
                />
                <Button type="submit">
                  <ScanBarcode className="h-4 w-4" /> Scan
                </Button>
              </form>
              <div className="mt-3 flex flex-wrap gap-1.5 text-[11px]">
                <span className="text-fg-muted self-center mr-1">Test Scans:</span>
                {[
                  { label: "iPhone 16 Pro (IMEI1)", code: "013948001234569" },
                  { label: "Same Phone (IMEI2)", code: "013948001234577" },
                  { label: "MacBook Serial", code: "C02M4KH88101" },
                  { label: "MagSafe Case", code: "8801643000101" },
                  { label: "USB-C Cable", code: "8801643000202" },
                  { label: "Demo Phone (Blocked)", code: "358240051111110" },
                ].map((s) => (
                  <button
                    key={s.code}
                    type="button"
                    onClick={() => handleScan(s.code)}
                    className="rounded-full border border-border bg-muted-bg px-2.5 py-1 text-fg hover:border-primary hover:text-primary transition"
                  >
                    {s.label}
                  </button>
                ))}
              </div>
              {feedback && (
                <div
                  className={`mt-3 rounded-xl border px-3.5 py-2.5 text-xs font-medium ${
                    feedback.tone === "danger"
                      ? "border-danger/25 bg-danger-soft text-danger"
                      : feedback.tone === "success"
                      ? "border-success/25 bg-success-soft text-success"
                      : "border-info/25 bg-info-soft text-info"
                  }`}
                >
                  {feedback.text}
                </div>
              )}
            </Section>

            <Section title="Active Basket" description={`${basket.length} line item(s)`} flush>
              <div className="divide-y divide-border">
                {basket.map((line) => (
                  <div
                    key={line.key}
                    className={`flex items-center justify-between gap-3 px-4 py-3 text-xs transition ${
                      line.highlighted ? "bg-accent/50" : ""
                    }`}
                  >
                    <div className="min-w-0">
                      <div className="font-semibold text-fg truncate">{line.name_en}</div>
                      <div className="mt-0.5 flex items-center gap-2 text-[11px] text-fg-muted">
                        <Badge tone={line.device_id ? "primary" : "neutral"}>{line.tracking_mode}</Badge>
                        {line.identifier_masked && <span className="font-mono">{line.identifier_masked}</span>}
                        <span>{fmtUsd(line.unit_price)} ea</span>
                      </div>
                    </div>
                    <div className="flex items-center gap-2 shrink-0">
                      {!line.device_id ? (
                        <input
                          type="number"
                          min={1}
                          step={1}
                          value={line.quantity}
                          onChange={(e) => {
                            const q = Math.max(1, Math.floor(Number(e.target.value) || 1));
                            setBasket((prev) => prev.map((b) => (b.key === line.key ? { ...b, quantity: q } : b)));
                          }}
                          className="h-8 w-16 rounded-lg border border-border bg-surface px-2 text-center tabular-nums"
                        />
                      ) : (
                        <span className="px-2 font-semibold tabular-nums">×1</span>
                      )}
                      <span className="w-20 text-right font-bold tabular-nums">{fmtUsd(line.unit_price * line.quantity)}</span>
                      <button
                        type="button"
                        onClick={() => setBasket((prev) => prev.filter((b) => b.key !== line.key))}
                        className="rounded p-1 text-fg-muted hover:text-danger"
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  </div>
                ))}
                {basket.length === 0 && (
                  <div className="p-8 text-center text-xs text-fg-muted">
                    Scan a serialized handset IMEI, laptop serial, or accessory barcode to start checkout.
                  </div>
                )}
              </div>
            </Section>
          </div>

          {/* Right: Totals & Split Tender */}
          <div className="lg:col-span-5 space-y-4">
            <Section title="Settlement & Split Tender" description="Dual-currency USD / KHR and KHQR">
              <div className="space-y-4">
                <div className="space-y-1.5 rounded-xl bg-muted-bg p-3.5 text-xs tabular-nums">
                  <div className="flex justify-between">
                    <span className="text-fg-muted">Subtotal</span>
                    <span className="font-semibold">{fmtUsd(subtotal)}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-fg-muted">Discount (Proportional)</span>
                    <input
                      type="number"
                      min={0}
                      step="1"
                      value={discount}
                      onChange={(e) => setDiscount(e.target.value)}
                      className="h-7 w-24 rounded border border-border bg-surface px-2 text-right font-semibold"
                    />
                  </div>
                  <div className="flex justify-between border-t border-border pt-2 text-base font-bold text-fg">
                    <span>Total Due</span>
                    <span>{fmtUsd(totalDue)}</span>
                  </div>
                  <div className="flex justify-between text-[11px] text-fg-muted">
                    <span>KHR Equivalent ($1 = ៛{Math.round(fxUsdKhr)})</span>
                    <span>{fmtKhr(totalDue * fxUsdKhr)}</span>
                  </div>
                </div>

                <div className="space-y-2.5">
                  {tenders.map((td, idx) => (
                    <div key={idx} className="grid grid-cols-12 gap-2 items-center">
                      <div className="col-span-4">
                        <Select
                          compact
                          value={td.method}
                          onChange={(v) =>
                            setTenders((prev) => prev.map((x, i) => (i === idx ? { ...x, method: v } : x)))
                          }
                          options={[
                            { value: "CASH", label: "Cash" },
                            { value: "KHQR", label: "KHQR" },
                            { value: "CARD", label: "Card" },
                          ]}
                          className="w-full"
                        />
                      </div>
                      <div className="col-span-3">
                        <Select
                          compact
                          value={td.currency}
                          onChange={(v) =>
                            setTenders((prev) => prev.map((x, i) => (i === idx ? { ...x, currency: v } : x)))
                          }
                          options={[
                            { value: "USD", label: "USD" },
                            { value: "KHR", label: "KHR" },
                          ]}
                          className="w-full"
                        />
                      </div>
                      <div className="col-span-5">
                        <Input
                          type="number"
                          step="0.01"
                          value={td.received}
                          onChange={(e) =>
                            setTenders((prev) => prev.map((x, i) => (i === idx ? { ...x, received: e.target.value } : x)))
                          }
                          placeholder={td.currency === "USD" ? String(totalDue) : String(Math.round(totalDue * fxUsdKhr))}
                          className="h-8 text-right tabular-nums"
                        />
                      </div>
                    </div>
                  ))}
                  <Button
                    variant="secondary"
                    onClick={() =>
                      setTenders((prev) => [...prev, { method: "KHQR", currency: "USD", received: "", provider_ref: "" }])
                    }
                    className="w-full h-8"
                  >
                    + Add Split Tender
                  </Button>
                </div>

                {changeUsd > 0 && (
                  <div className="flex items-center justify-between rounded-xl border border-success/25 bg-success-soft px-3.5 py-2 text-xs font-bold text-success tabular-nums">
                    <span>Cash Change Due</span>
                    <span>
                      {fmtUsd(changeUsd)} ({fmtKhr(changeUsd * fxUsdKhr)})
                    </span>
                  </div>
                )}

                <Button
                  disabled={basket.length === 0 || submitting}
                  onClick={completeCheckout}
                  className="w-full h-11 text-sm"
                >
                  <CheckCircle2 className="h-4 w-4" /> {submitting ? "Posting..." : tr("Complete Sale")}
                </Button>

                {lastSale && (
                  <Button
                    variant="secondary"
                    onClick={() =>
                      downloadFile(
                        `/sales/${lastSale.sale_id}/receipt.pdf?locale=${locale}`,
                        `${lastSale.invoice_number}_${locale}.pdf`
                      )
                    }
                    className="w-full"
                  >
                    <Printer className="h-4 w-4" /> {tr("Print Receipt PDF")} ({lastSale.invoice_number})
                  </Button>
                )}
              </div>
            </Section>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
