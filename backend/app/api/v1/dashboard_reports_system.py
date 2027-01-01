from datetime import datetime, timedelta, timezone
from decimal import Decimal
import glob
import os
from typing import Any
from fastapi import APIRouter, Body, Depends, File, Query, UploadFile
from fastapi.responses import Response
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import Principal, get_current_principal, require_permission
from app.core.exceptions import forbidden, not_found
from app.core.rbac import MODULES, ROLE_DEFINITIONS
from app.models import (
    Attachment, AuditEvent, Balance, Device, DocumentSequence, JournalEntry,
    Merchant, Notification, Outlet, RepairJob, RolePermission, Sale, Shift,
    Sku, Tender, Transfer, User, WarrantyClaim,
)
from app.services.domain_service import record_audit
from app.services.report_service import REPORT_CATALOG, export_report_excel, export_report_pdf, run_report
from app.services.storage_service import (
    check_minio_health,
    generate_presigned_url,
    get_object_bytes,
    put_object_bytes,
    validate_upload,
)

router = APIRouter(tags=["Dashboard, Reports, Settings & System"])


# --- Executive Dashboard Summary (TODAY | 7D | MTD | YTD) ---

@router.get("/dashboard/summary")
async def dashboard_summary(
    period: str = Query(default="YTD", pattern="^(TODAY|7D|MTD|YTD)$"),
    outlet_id: str | None = Query(default=None),
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    mid = principal.merchant_id
    now = datetime.now(timezone.utc)
    if period == "TODAY":
        start_dt = now.replace(hour=0, minute=0, second=0, microsecond=0)
    elif period == "7D":
        start_dt = now - timedelta(days=7)
    elif period == "MTD":
        start_dt = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    else:
        start_dt = now - timedelta(days=365)

    q_sales = select(Sale).where(Sale.merchant_id == mid, Sale.status == "POSTED", Sale.created_at >= start_dt)
    if outlet_id:
        q_sales = q_sales.where(Sale.outlet_id == outlet_id)
    sales = (await db.execute(q_sales.order_by(Sale.created_at.desc()))).scalars().all()

    revenue = sum((float(s.total) for s in sales), 0.0)
    cost = sum((float(s.total_cost) for s in sales), 0.0)
    gross_profit = round(revenue - cost, 2)
    margin_pct = round((gross_profit / revenue) * 100, 1) if revenue > 0 else 0.0
    avg_ticket = round(revenue / len(sales), 2) if sales else 0.0

    # Trend series grouped by month or day
    trend_map: dict[str, dict[str, Any]] = {}
    for s in reversed(sales):
        bucket = s.created_at.strftime("%b %Y") if period == "YTD" else s.created_at.strftime("%d %b")
        entry = trend_map.setdefault(bucket, {"label": bucket, "revenue": 0.0, "profit": 0.0, "orders": 0})
        entry["revenue"] = round(entry["revenue"] + float(s.total), 2)
        entry["profit"] = round(entry["profit"] + float(s.total - s.total_cost), 2)
        entry["orders"] += 1

    # Tender mix for Donut chart
    sale_ids = [s.id for s in sales]
    mix_map: dict[str, float] = {}
    if sale_ids:
        tenders = (await db.execute(select(Tender).where(Tender.sale_id.in_(sale_ids)))).scalars().all()
        for t in tenders:
            mix_map[t.method] = round(mix_map.get(t.method, 0.0) + float(t.base_applied_usd), 2)

    # Operational queues
    avail_devices = (await db.execute(select(func.count(Device.id)).where(Device.merchant_id == mid, Device.status_code == "AVAILABLE"))).scalar_one()
    open_repairs = (await db.execute(select(func.count(RepairJob.id)).where(RepairJob.merchant_id == mid, RepairJob.delivered == False))).scalar_one()  # noqa: E712
    open_warranty = (await db.execute(select(func.count(WarrantyClaim.id)).where(WarrantyClaim.merchant_id == mid, WarrantyClaim.status != "CLOSED"))).scalar_one()
    in_transit = (await db.execute(select(func.count(Transfer.id)).where(Transfer.merchant_id == mid, Transfer.status == "IN_TRANSIT"))).scalar_one()
    open_shifts = (await db.execute(select(func.count(Shift.id)).where(Shift.merchant_id == mid, Shift.status == "OPEN"))).scalar_one()

    return {
        "period": period,
        "kpis": {
            "revenue_usd": round(revenue, 2),
            "gross_profit_usd": gross_profit if principal.can_view_cost else None,
            "margin_pct": margin_pct if principal.can_view_cost else None,
            "invoices_count": len(sales),
            "avg_ticket_usd": avg_ticket,
            "available_devices": avail_devices,
            "open_repairs": open_repairs,
        },
        "trend": list(trend_map.values())[-12:],
        "tender_mix": [{"name": k, "value": v} for k, v in mix_map.items()],
        "queues": [
            {"label": "Available Serialized Devices", "count": avail_devices, "href": "/ops/devices", "tone": "success"},
            {"label": "Active Repair Jobs", "count": open_repairs, "href": "/rep/workspace", "tone": "warning"},
            {"label": "Open Warranty Claims", "count": open_warranty, "href": "/war/workspace", "tone": "info"},
            {"label": "In-Transit Stock Transfers", "count": in_transit, "href": "/ops/transfers", "tone": "warning"},
            {"label": "Open Cash Register Shifts", "count": open_shifts, "href": "/fin/workspace", "tone": "success"},
        ],
        "recent_sales": [
            {
                "id": s.id,
                "invoice_number": s.invoice_number,
                "currency": s.currency,
                "total": float(s.total),
                "discount": float(s.discount),
                "status": s.status,
                "created_at": s.created_at.isoformat(),
            }
            for s in sales[:8]
        ],
    }


# --- Reports & Trial Balance ---

@router.get("/reports/catalog")
async def get_reports_catalog(principal: Principal = Depends(get_current_principal)):
    return {"items": [r for r in REPORT_CATALOG if principal.can(r["permission"], "view")]}


@router.get("/reports/{report_code}/run")
async def execute_report(
    report_code: str,
    outlet_id: str | None = Query(default=None),
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    return await run_report(db, principal, report_code.upper(), outlet_id)


@router.get("/reports/{report_code}/export.xlsx")
async def download_report_excel(
    report_code: str,
    outlet_id: str | None = Query(default=None),
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    data = await run_report(db, principal, report_code.upper(), outlet_id)
    xlsx = export_report_excel(data)
    return Response(
        content=xlsx,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{report_code.upper()}.xlsx"'},
    )


@router.get("/reports/{report_code}/export.pdf")
async def download_report_pdf(
    report_code: str,
    locale: str = Query(default="en"),
    outlet_id: str | None = Query(default=None),
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    data = await run_report(db, principal, report_code.upper(), outlet_id)
    pdf = export_report_pdf(data, locale=locale)
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'inline; filename="{report_code.upper()}_{locale}.pdf"'},
    )


@router.get("/journals/trial-balance")
async def trial_balance(
    principal: Principal = Depends(require_permission("FIN", "view")),
    db: AsyncSession = Depends(get_db),
):
    entries = (
        await db.execute(
            select(JournalEntry)
            .where(JournalEntry.merchant_id == principal.merchant_id)
            .order_by(JournalEntry.posting_date.desc(), JournalEntry.created_at.desc())
            .limit(200)
        )
    ).scalars().all()
    total_dr = sum((Decimal(str(e.debit)) for e in entries), Decimal("0.00"))
    total_cr = sum((Decimal(str(e.credit)) for e in entries), Decimal("0.00"))
    return {
        "total_debit": float(total_dr),
        "total_credit": float(total_cr),
        "balanced": total_dr == total_cr,
        "items": [
            {
                "id": e.id,
                "source_ref": e.source_ref,
                "account_code": e.account_code,
                "account_name": e.account_name,
                "debit": float(e.debit),
                "credit": float(e.credit),
                "currency": e.currency,
                "posting_date": e.posting_date.isoformat(),
            }
            for e in entries
        ],
    }


# --- Settings, Profile & 3-View RBAC Matrix ---

@router.get("/settings/profile")
async def get_merchant_profile(principal: Principal = Depends(get_current_principal), db: AsyncSession = Depends(get_db)):
    m = await db.get(Merchant, principal.merchant_id)
    if not m:
        raise not_found("Merchant")
    return {
        "id": m.id,
        "code": m.code,
        "name": m.name,
        "name_km": m.name_km,
        "base_currency": m.base_currency,
        "secondary_currency": m.secondary_currency,
        "timezone": m.timezone,
        "phone": m.phone,
        "email": m.email,
        "address": m.address,
        "tax_rate": float(m.tax_rate),
    }


@router.patch("/settings/profile")
async def update_merchant_profile(
    payload: dict[str, Any] = Body(...),
    principal: Principal = Depends(require_permission("IAM", "update")),
    db: AsyncSession = Depends(get_db),
):
    m = await db.get(Merchant, principal.merchant_id)
    if not m:
        raise not_found("Merchant")
    for field in ("name", "name_km", "phone", "email", "address", "timezone", "base_currency", "secondary_currency"):
        if field in payload:
            setattr(m, field, payload[field])
    if "tax_rate" in payload:
        m.tax_rate = Decimal(str(payload["tax_rate"]))
    await db.flush()
    await record_audit(db, m.id, principal.outlet_id, principal.login_name, m.id, "MERCHANT_PROFILE_UPDATED")
    return {"status": "updated"}


@router.get("/settings/rbac")
async def get_rbac_matrix(principal: Principal = Depends(require_permission("IAM", "view")), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(RolePermission))).scalars().all()
    matrix: dict[str, dict[str, dict[str, bool]]] = {}
    for r in rows:
        matrix.setdefault(r.role_code, {})[r.module_code] = {
            "view": r.can_view,
            "create": r.can_create,
            "update": r.can_update,
            "delete": r.can_delete,
            "approve": r.can_approve,
            "cancel": r.can_cancel,
            "export": r.can_export,
            "manage": r.can_manage,
        }
    return {"roles": ROLE_DEFINITIONS, "modules": MODULES, "matrix": matrix}


@router.put("/settings/rbac/{role_code}")
async def update_rbac_role(
    role_code: str,
    permissions: dict[str, dict[str, bool]] = Body(...),
    principal: Principal = Depends(require_permission("IAM", "manage")),
    db: AsyncSession = Depends(get_db),
):
    rc = role_code.upper()
    for mod_code, flags in permissions.items():
        row = (
            await db.execute(
                select(RolePermission).where(RolePermission.role_code == rc, RolePermission.module_code == mod_code.upper())
            )
        ).scalar_one_or_none()
        if not row:
            row = RolePermission(role_code=rc, module_code=mod_code.upper())
            db.add(row)
        row.can_view = bool(flags.get("view", False))
        row.can_create = bool(flags.get("create", False))
        row.can_update = bool(flags.get("update", False))
        row.can_delete = bool(flags.get("delete", False))
        row.can_approve = bool(flags.get("approve", False))
        row.can_cancel = bool(flags.get("cancel", False))
        row.can_export = bool(flags.get("export", False))
        row.can_manage = bool(flags.get("manage", False))
    await db.flush()
    await record_audit(db, principal.merchant_id, principal.outlet_id, principal.login_name, rc, "RBAC_ROLE_UPDATED")
    return {"status": "updated", "role_code": rc}


# --- Notifications ---

@router.get("/notifications")
async def list_notifications(principal: Principal = Depends(get_current_principal), db: AsyncSession = Depends(get_db)):
    rows = (
        await db.execute(
            select(Notification)
            .where(Notification.merchant_id == principal.merchant_id)
            .order_by(Notification.created_at.desc())
            .limit(30)
        )
    ).scalars().all()
    return {
        "unread_count": sum(1 for r in rows if not r.is_read),
        "items": [
            {
                "id": r.id,
                "severity": r.severity,
                "title": r.title,
                "message": r.message,
                "link": r.link,
                "is_read": r.is_read,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ],
    }


@router.post("/notifications/mark-all-read")
async def mark_all_notifications_read(principal: Principal = Depends(get_current_principal), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Notification).where(Notification.merchant_id == principal.merchant_id, Notification.is_read == False))).scalars().all()  # noqa: E712
    for r in rows:
        r.is_read = True
    await db.flush()
    return {"status": "ok", "marked": len(rows)}


# --- Private Evidence Attachments (Magic-Byte Validation + 15-min Presigned URL) ---

@router.post("/attachments/upload", status_code=201)
async def upload_attachment(
    entity_type: str = Query(...),
    entity_id: str = Query(...),
    file: UploadFile = File(...),
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    data = await file.read()
    ext, digest = validate_upload(file.filename or "upload.bin", data)
    obj_key = f"{principal.merchant_id}/{entity_type}/{entity_id}/{digest[:12]}{ext}"
    put_object_bytes(obj_key, data, file.content_type or "application/octet-stream")

    att = Attachment(
        merchant_id=principal.merchant_id,
        outlet_id=principal.outlet_id,
        entity_type=entity_type,
        entity_id=entity_id,
        filename=file.filename or f"evidence{ext}",
        content_type=file.content_type or "application/octet-stream",
        size_bytes=len(data),
        sha256=digest,
        object_key=obj_key,
        uploaded_by=principal.user_id,
    )
    db.add(att)
    await db.flush()
    await record_audit(db, principal.merchant_id, principal.outlet_id, principal.login_name, att.id, "ATTACHMENT_UPLOADED")
    return {
        "id": att.id,
        "filename": att.filename,
        "size_bytes": att.size_bytes,
        "sha256": att.sha256,
        "presigned_url": generate_presigned_url(att.object_key, expires_seconds=900),
    }


@router.get("/attachments/{attachment_id}/presigned")
async def get_attachment_presigned(
    attachment_id: str,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    att = await db.get(Attachment, attachment_id)
    if not att or att.merchant_id != principal.merchant_id:
        raise not_found("Attachment")
    await record_audit(db, principal.merchant_id, principal.outlet_id, principal.login_name, att.id, "ATTACHMENT_PRESIGNED_ISSUED")
    return {
        "id": att.id,
        "expires_seconds": 900,
        "url": generate_presigned_url(att.object_key, expires_seconds=900),
    }


@router.get("/attachments/{attachment_id}/download")
async def download_attachment(
    attachment_id: str,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    att = await db.get(Attachment, attachment_id)
    if not att or att.merchant_id != principal.merchant_id:
        raise not_found("Attachment")
    raw = get_object_bytes(att.object_key)
    if raw is None:
        raise not_found("Attachment object")
    return Response(content=raw, media_type=att.content_type)


# --- System Health & Backup Sidecar Inspection ---

@router.get("/system/health")
async def system_health(principal: Principal = Depends(get_current_principal), db: AsyncSession = Depends(get_db)):
    mid = principal.merchant_id
    counts = {
        "outlets": (await db.execute(select(func.count(Outlet.id)).where(Outlet.merchant_id == mid))).scalar_one(),
        "users": (await db.execute(select(func.count(User.id)).where(User.merchant_id == mid))).scalar_one(),
        "skus": (await db.execute(select(func.count(Sku.id)).where(Sku.merchant_id == mid))).scalar_one(),
        "devices": (await db.execute(select(func.count(Device.id)).where(Device.merchant_id == mid))).scalar_one(),
        "sales": (await db.execute(select(func.count(Sale.id)).where(Sale.merchant_id == mid))).scalar_one(),
        "audit_events": (await db.execute(select(func.count(AuditEvent.id)).where(AuditEvent.merchant_id == mid))).scalar_one(),
    }
    seqs = (await db.execute(select(DocumentSequence).where(DocumentSequence.merchant_id == mid))).scalars().all()
    backups = sorted(glob.glob(os.path.join(settings.BACKUP_DIR, "*.dump.gz")), reverse=True)
    return {
        "status": "HEALTHY",
        "counts": counts,
        "sequences": [{"doc_type": s.doc_type, "year": s.year, "last_number": s.last_number} for s in seqs],
        "integrations": {
            "POSTGRES": {"status": "UP"},
            "MINIO": check_minio_health(),
            "PG_BACKUP": {
                "status": "UP" if backups else "PENDING",
                "backup_count": len(backups),
                "latest": os.path.basename(backups[0]) if backups else None,
            },
        },
    }
