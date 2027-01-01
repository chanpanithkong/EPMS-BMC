from datetime import datetime, timezone
from io import BytesIO
from typing import Any
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import Principal
from app.core.security import mask_identifier
from app.models import (
    AuditEvent, Balance, Customer, Deposit, Device, Identifier, Outlet,
    PartIssue, PriceOverride, PurchaseOrder, RepairJob, Reservation,
    ReturnInspection, ReturnRecord, Sale, SaleLine, Shift, ShiftClosing,
    Sku, StockCount, StoreCredit, SupplierCase, Tender, TradeAcquisition,
    TradeIntake, TradeOffer, Transfer, WarrantyClaim, WarrantyEntitlement,
)
from app.services.pdf_service import build_report_pdf


REPORT_CATALOG: list[dict[str, str]] = [
    {"code": "RPT-01", "title": "Net Sales by Store", "domain": "Counter Sales", "permission": "POS"},
    {"code": "RPT-02", "title": "Realized Margin", "domain": "Counter Sales", "permission": "POS"},
    {"code": "RPT-03", "title": "Unit Lifecycle", "domain": "Devices", "permission": "DEV"},
    {"code": "RPT-04", "title": "Inventory Value", "domain": "Inventory", "permission": "INV"},
    {"code": "RPT-05", "title": "Accessory Attachment", "domain": "Counter Sales", "permission": "POS"},
    {"code": "RPT-06", "title": "Reorder List", "domain": "Inventory", "permission": "INV"},
    {"code": "RPT-07", "title": "Transit Exceptions", "domain": "Inventory", "permission": "INV"},
    {"code": "RPT-08", "title": "Tender Settlement", "domain": "Payments", "permission": "PAY"},
    {"code": "RPT-09", "title": "Deposit & Credit Liability", "domain": "Customers", "permission": "CRM"},
    {"code": "RPT-10", "title": "Warranty Workload", "domain": "Warranty", "permission": "WAR"},
    {"code": "RPT-11", "title": "Distributor Service Aging", "domain": "Warranty", "permission": "WAR"},
    {"code": "RPT-12", "title": "Returns by Reason", "domain": "Returns", "permission": "RET"},
    {"code": "RPT-13", "title": "Trade-in Pipeline", "domain": "Trade-ins", "permission": "TRD"},
    {"code": "RPT-14", "title": "Repair Desk Backlog", "domain": "Repair Desk", "permission": "REP"},
    {"code": "RPT-15", "title": "Parts Consumption", "domain": "Repair Desk", "permission": "REP"},
    {"code": "RPT-16", "title": "Stocktake Count Results", "domain": "Stocktake", "permission": "CNT"},
    {"code": "RPT-17", "title": "Drawer Close & Variance", "domain": "Daily Finance", "permission": "FIN"},
    {"code": "RPT-18", "title": "Override & Governance History", "domain": "Governance", "permission": "RPT"},
]


async def run_report(
    db: AsyncSession,
    principal: Principal,
    report_code: str,
    outlet_id: str | None = None,
) -> dict[str, Any]:
    meta = next((r for r in REPORT_CATALOG if r["code"] == report_code), None)
    if not meta:
        meta = REPORT_CATALOG[0]
        report_code = meta["code"]

    mid = principal.merchant_id
    outlets_map = {
        o.id: f"{o.code} - {o.display_name}"
        for o in (await db.execute(select(Outlet).where(Outlet.merchant_id == mid))).scalars().all()
    }
    skus_map = {
        s.id: s
        for s in (await db.execute(select(Sku).where(Sku.merchant_id == mid))).scalars().all()
    }

    rows: list[dict[str, Any]] = []
    columns: list[str] = []

    if report_code == "RPT-01":
        columns = ["store", "currency", "invoices", "subtotal", "discount", "net_proceeds"]
        q = select(Sale).where(Sale.merchant_id == mid, Sale.status == "POSTED")
        if outlet_id:
            q = q.where(Sale.outlet_id == outlet_id)
        sales = (await db.execute(q)).scalars().all()
        grouped: dict[tuple[str, str], dict[str, Any]] = {}
        for s in sales:
            key = (outlets_map.get(s.outlet_id or "", "Main Store"), s.currency)
            g = grouped.setdefault(key, {"store": key[0], "currency": key[1], "invoices": 0, "subtotal": 0.0, "discount": 0.0, "net_proceeds": 0.0})
            g["invoices"] += 1
            g["subtotal"] = round(g["subtotal"] + float(s.subtotal), 2)
            g["discount"] = round(g["discount"] + float(s.discount), 2)
            g["net_proceeds"] = round(g["net_proceeds"] + float(s.total - s.tax), 2)
        rows = list(grouped.values())

    elif report_code == "RPT-02":
        columns = ["sku", "item", "units", "net_proceeds", "cost", "gross_profit", "margin_pct"]
        lines = (await db.execute(select(SaleLine).where(SaleLine.merchant_id == mid))).scalars().all()
        grouped_m: dict[str, dict[str, Any]] = {}
        for ln in lines:
            sku_obj = skus_map.get(ln.sku_id)
            code = sku_obj.sku if sku_obj else ln.sku_id[:8]
            g = grouped_m.setdefault(code, {"sku": code, "item": ln.description_en, "units": 0, "net_proceeds": 0.0, "cost": 0.0})
            g["units"] += ln.quantity - ln.returned_qty
            g["net_proceeds"] = round(g["net_proceeds"] + float(ln.net - ln.refunded_amount), 2)
            if principal.can_view_cost:
                g["cost"] = round(g["cost"] + float(ln.cost), 2)
        for g in grouped_m.values():
            if principal.can_view_cost:
                gp = round(g["net_proceeds"] - g["cost"], 2)
                g["gross_profit"] = gp
                g["margin_pct"] = f"{round((gp / g['net_proceeds']) * 100, 1)}%" if g["net_proceeds"] > 0 else "N/A"
            else:
                g["cost"] = "RESTRICTED"
                g["gross_profit"] = "RESTRICTED"
                g["margin_pct"] = "RESTRICTED"
            rows.append(g)

    elif report_code == "RPT-03":
        columns = ["unit_code", "sku", "owner_kind", "condition", "status", "masked_identifier"]
        devs = (await db.execute(select(Device).where(Device.merchant_id == mid).limit(100))).scalars().all()
        ids = (await db.execute(select(Identifier).where(Identifier.merchant_id == mid, Identifier.active == True))).scalars().all()  # noqa: E712
        id_map: dict[str, str] = {}
        for i in ids:
            id_map.setdefault(i.device_id, mask_identifier(i.normalized_value))
        for d in devs:
            sku_obj = skus_map.get(d.sku_id)
            rows.append({
                "unit_code": d.unit_code,
                "sku": sku_obj.sku if sku_obj else d.sku_id[:8],
                "owner_kind": d.owner_kind,
                "condition": d.condition_grade,
                "status": d.status_code,
                "masked_identifier": id_map.get(d.id, "-"),
            })

    elif report_code == "RPT-04":
        columns = ["store", "sku", "tracking", "on_hand", "reserved", "carrying_value"]
        bals = (await db.execute(select(Balance).where(Balance.merchant_id == mid))).scalars().all()
        for b in bals:
            sku_obj = skus_map.get(b.sku_id)
            val = round(float(b.on_hand) * float(b.moving_avg_cost or (sku_obj.default_cost_usd if sku_obj else 0)), 2)
            rows.append({
                "store": outlets_map.get(b.outlet_id or "", "Main Store"),
                "sku": sku_obj.sku if sku_obj else b.sku_id[:8],
                "tracking": sku_obj.tracking_mode if sku_obj else "QUANTITY",
                "on_hand": b.on_hand,
                "reserved": b.reserved,
                "carrying_value": val if principal.can_view_cost else "RESTRICTED",
            })

    elif report_code == "RPT-05":
        columns = ["store", "phone_invoices", "attached_accessory_invoices", "attachment_pct"]
        sales = (await db.execute(select(Sale).where(Sale.merchant_id == mid, Sale.status == "POSTED"))).scalars().all()
        lines = (await db.execute(select(SaleLine).where(SaleLine.merchant_id == mid))).scalars().all()
        by_sale: dict[str, list[SaleLine]] = {}
        for ln in lines:
            by_sale.setdefault(ln.sale_id, []).append(ln)
        phone_cnt = 0
        attached_cnt = 0
        for s in sales:
            slines = by_sale.get(s.id, [])
            has_phone = any((skus_map.get(x.sku_id) and skus_map[x.sku_id].tracking_mode == "IMEI") for x in slines)
            has_acc = any((skus_map.get(x.sku_id) and skus_map[x.sku_id].tracking_mode == "QUANTITY") for x in slines)
            if has_phone:
                phone_cnt += 1
                if has_acc:
                    attached_cnt += 1
        rows = [{
            "store": "All Authorized Outlets",
            "phone_invoices": phone_cnt,
            "attached_accessory_invoices": attached_cnt,
            "attachment_pct": f"{round((attached_cnt / phone_cnt) * 100, 1)}%" if phone_cnt else "0.0%",
        }]

    elif report_code == "RPT-06":
        columns = ["sku", "item", "available", "reserved", "reorder_min", "status"]
        bals = (await db.execute(select(Balance).where(Balance.merchant_id == mid))).scalars().all()
        by_sku: dict[str, dict[str, int]] = {}
        for b in bals:
            rec = by_sku.setdefault(b.sku_id, {"on_hand": 0, "reserved": 0})
            rec["on_hand"] += b.on_hand
            rec["reserved"] += b.reserved
        for sid, s in skus_map.items():
            rec = by_sku.get(sid, {"on_hand": 0, "reserved": 0})
            avail = max(0, rec["on_hand"] - rec["reserved"])
            rows.append({
                "sku": s.sku,
                "item": s.name_en,
                "available": avail,
                "reserved": rec["reserved"],
                "reorder_min": s.reorder_min,
                "status": "REORDER" if avail <= s.reorder_min else "OK",
            })

    elif report_code == "RPT-07":
        columns = ["transfer_number", "origin", "target", "status", "dispute_note"]
        trs = (await db.execute(select(Transfer).where(Transfer.merchant_id == mid))).scalars().all()
        for tr in trs:
            rows.append({
                "transfer_number": tr.transfer_number,
                "origin": tr.origin_id[:8],
                "target": tr.target_id[:8],
                "status": tr.status,
                "dispute_note": tr.dispute_note or "-",
            })

    elif report_code == "RPT-08":
        columns = ["method", "currency", "count", "received", "applied", "change_given"]
        tds = (await db.execute(select(Tender).where(Tender.merchant_id == mid))).scalars().all()
        grp_t: dict[tuple[str, str], dict[str, Any]] = {}
        for td in tds:
            k = (td.method, td.currency)
            g = grp_t.setdefault(k, {"method": k[0], "currency": k[1], "count": 0, "received": 0.0, "applied": 0.0, "change_given": 0.0})
            g["count"] += 1
            g["received"] = round(g["received"] + float(td.received), 2)
            g["applied"] = round(g["applied"] + float(td.applied), 2)
            g["change_given"] = round(g["change_given"] + float(td.change_amount), 2)
        rows = list(grp_t.values())

    elif report_code == "RPT-09":
        columns = ["customer", "currency", "deposits_held", "store_credits_remaining"]
        custs = {c.id: c.display_name for c in (await db.execute(select(Customer).where(Customer.merchant_id == mid))).scalars().all()}
        deps = (await db.execute(select(Deposit).where(Deposit.merchant_id == mid, Deposit.entry_type == "COLLECTED"))).scalars().all()
        creds = (await db.execute(select(StoreCredit).where(StoreCredit.merchant_id == mid))).scalars().all()
        resvs = {r.id: r.customer_id for r in (await db.execute(select(Reservation).where(Reservation.merchant_id == mid))).scalars().all()}
        by_c: dict[tuple[str, str], dict[str, Any]] = {}
        for d in deps:
            cid = resvs.get(d.reservation_id, "unknown")
            k = (custs.get(cid, cid[:8]), d.currency)
            g = by_c.setdefault(k, {"customer": k[0], "currency": k[1], "deposits_held": 0.0, "store_credits_remaining": 0.0})
            g["deposits_held"] = round(g["deposits_held"] + float(d.amount), 2)
        for c in creds:
            k = (custs.get(c.customer_id, c.customer_id[:8]), c.currency)
            g = by_c.setdefault(k, {"customer": k[0], "currency": k[1], "deposits_held": 0.0, "store_credits_remaining": 0.0})
            g["store_credits_remaining"] = round(g["store_credits_remaining"] + float(c.remaining), 2)
        rows = list(by_c.values())

    elif report_code == "RPT-10":
        columns = ["claim_no", "symptom", "decision", "status"]
        claims = (await db.execute(select(WarrantyClaim).where(WarrantyClaim.merchant_id == mid))).scalars().all()
        for cl in claims:
            rows.append({"claim_no": cl.claim_no, "symptom": cl.symptom_text[:60], "decision": cl.decision_code or "PENDING", "status": cl.status})

    elif report_code == "RPT-11":
        columns = ["case_ref", "outcome", "status", "shipped_at"]
        cases = (await db.execute(select(SupplierCase).where(SupplierCase.merchant_id == mid))).scalars().all()
        for sc in cases:
            rows.append({"case_ref": sc.case_ref, "outcome": sc.outcome_code or "IN_PROGRESS", "status": sc.status, "shipped_at": sc.shipped_at.isoformat()[:10] if sc.shipped_at else "-"})

    elif report_code == "RPT-12":
        columns = ["return_no", "reason", "quantity", "status"]
        rets = (await db.execute(select(ReturnRecord).where(ReturnRecord.merchant_id == mid))).scalars().all()
        for r in rets:
            rows.append({"return_no": r.return_no, "reason": r.reason, "quantity": r.quantity, "status": r.status})

    elif report_code == "RPT-13":
        columns = ["intake_no", "owner_statement", "status", "offer_amount"]
        intakes = (await db.execute(select(TradeIntake).where(TradeIntake.merchant_id == mid))).scalars().all()
        for i in intakes:
            rows.append({"intake_no": i.intake_no, "owner_statement": i.owner_statement_ref, "status": i.status, "offer_amount": "-"})

    elif report_code == "RPT-14":
        columns = ["job_no", "fault", "due_at", "settled", "delivered", "status"]
        jobs = (await db.execute(select(RepairJob).where(RepairJob.merchant_id == mid))).scalars().all()
        for j in jobs:
            rows.append({
                "job_no": j.job_no,
                "fault": j.fault_note[:60],
                "due_at": j.due_at.isoformat()[:10] if j.due_at else "-",
                "settled": "YES" if j.settled else "NO",
                "delivered": "YES" if j.delivered else "NO",
                "status": j.status,
            })

    elif report_code == "RPT-15":
        columns = ["job_id", "sku", "issued", "returned", "net_cost"]
        parts = (await db.execute(select(PartIssue).where(PartIssue.merchant_id == mid))).scalars().all()
        for p in parts:
            sku_obj = skus_map.get(p.sku_id)
            net_qty = p.quantity - p.returned_qty
            rows.append({
                "job_id": p.job_id[:8],
                "sku": sku_obj.sku if sku_obj else p.sku_id[:8],
                "issued": p.quantity,
                "returned": p.returned_qty,
                "net_cost": round(float(p.cost) * net_qty, 2) if principal.can_view_cost else "RESTRICTED",
            })

    elif report_code == "RPT-16":
        columns = ["count_no", "scope_type", "blind_mode", "status"]
        cnts = (await db.execute(select(StockCount).where(StockCount.merchant_id == mid))).scalars().all()
        for c in cnts:
            rows.append({"count_no": c.count_no, "scope_type": c.scope_type, "blind_mode": "YES" if c.blind_mode else "NO", "status": c.status})

    elif report_code == "RPT-17":
        columns = ["shift_no", "currency", "opening", "expected", "counted", "variance", "status"]
        shifts = (await db.execute(select(Shift).where(Shift.merchant_id == mid))).scalars().all()
        closings = {c.shift_id: c for c in (await db.execute(select(ShiftClosing).where(ShiftClosing.merchant_id == mid))).scalars().all()}
        for sh in shifts:
            cl = closings.get(sh.id)
            rows.append({
                "shift_no": sh.shift_no,
                "currency": sh.currency,
                "opening": float(sh.opening),
                "expected": float(cl.expected) if cl else float(sh.opening),
                "counted": float(cl.counted) if cl else 0.0,
                "variance": float(cl.variance) if cl else 0.0,
                "status": sh.status,
            })

    elif report_code == "RPT-18":
        columns = ["occurred_at", "actor", "event_type", "source_ref", "reason"]
        evs = (await db.execute(select(AuditEvent).where(AuditEvent.merchant_id == mid).order_by(AuditEvent.occurred_at.desc()).limit(100))).scalars().all()
        for ev in evs:
            rows.append({
                "occurred_at": ev.occurred_at.isoformat()[:19],
                "actor": ev.actor_ref,
                "event_type": ev.event_type,
                "source_ref": ev.source_ref,
                "reason": ev.reason or "-",
            })

    return {
        "code": meta["code"],
        "title": meta["title"],
        "domain": meta["domain"],
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "columns": columns,
        "rows": rows,
        "total_rows": len(rows),
    }


def export_report_excel(report_data: dict[str, Any]) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = report_data["code"]
    cols = report_data["columns"]

    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="1E40AF", end_color="1E40AF", fill_type="solid")

    for idx, col in enumerate(cols, start=1):
        cell = ws.cell(row=1, column=idx, value=col.replace("_", " ").title())
        cell.font = header_font
        cell.fill = header_fill

    for r_idx, row in enumerate(report_data["rows"], start=2):
        for c_idx, col in enumerate(cols, start=1):
            ws.cell(row=r_idx, column=c_idx, value=row.get(col, ""))

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def export_report_pdf(report_data: dict[str, Any], locale: str = "en") -> bytes:
    return build_report_pdf(
        report_code=report_data["code"],
        title=report_data["title"],
        columns=report_data["columns"],
        rows=report_data["rows"],
        locale=locale,
    )
