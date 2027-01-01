"""
Metadata-driven RESTful CRUD + Named Command + History router for all 64 SRS resources.
Enforces RBAC, tenant isolation, row_version optimistic concurrency, field-level masking (SEC-03),
separation of duties on approvals (SEC-05), and immutable append-only audit logs.
"""

from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any
from fastapi import APIRouter, Body, Depends, Query
from sqlalchemy import asc, desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import Principal, get_current_principal
from app.core.exceptions import bad_request, conflict, forbidden, not_found
from app.core.security import hash_password, mask_identifier, validate_imei_luhn
from app.models import (
    AuditEvent, Balance, Barcode, Bundle, Cart, CartLine, CashEntry,
    Compatibility, ConditionCheck, Consent, CountDiscrepancy, CountObservation,
    Customer, Deposit, Device, DeviceEvent, Exchange, FxRate, GeneratedDocument,
    Grant, Identifier, ImportBatch, JobEvent, JournalEntry, Location, Movement,
    Outlet, PartIssue, Price, PriceOverride, ProductModel, Promotion,
    ProviderEvent, PurchaseOrder, Receipt, ReceiptLine, Refund, RepairEstimate,
    RepairJob, ReportRun, Reservation, ReturnInspection, ReturnRecord, Sale,
    SaleLine, Shift, ShiftClosing, Sku, StockAdjustment, StockCount, StoreCredit,
    Supplier, SupplierCase, Tender, Terminal, TradeAcquisition, TradeAppraisal,
    TradeIntake, TradeOffer, Transfer, User, UserSession, WarrantyClaim,
    WarrantyEntitlement, WarrantyPolicy,
)
from app.services.domain_service import record_audit

router = APIRouter(tags=["SRS Resources"])

# Registry: slug -> (SQLAlchemy Model, Module Code, Immutable flag, Searchable columns)
RESOURCE_REGISTRY: dict[str, tuple[type, str, bool, list[str]]] = {
    "outlets": (Outlet, "IAM", False, ["code", "display_name", "display_name_km"]),
    "terminals": (Terminal, "IAM", False, ["register_no", "printer_profile"]),
    "users": (User, "IAM", False, ["login_name", "full_name", "email", "role_code"]),
    "grants": (Grant, "IAM", False, ["role_code", "reason"]),
    "models": (ProductModel, "CAT", False, ["brand", "model_code", "category", "name_en", "name_km"]),
    "skus": (Sku, "CAT", False, ["sku", "name_en", "name_km", "tracking_mode", "colour"]),
    "barcodes": (Barcode, "CAT", False, ["barcode"]),
    "compatibility": (Compatibility, "CAT", False, ["fit_code", "note"]),
    "devices": (Device, "DEV", False, ["unit_code", "owner_kind", "condition_grade", "status_code"]),
    "identifiers": (Identifier, "DEV", False, ["kind", "normalized_value"]),
    "condition-checks": (ConditionCheck, "DEV", False, ["grade"]),
    "device-events": (DeviceEvent, "DEV", True, ["event_type", "source_ref"]),
    "suppliers": (Supplier, "PUR", False, ["supplier_code", "trading_name", "contact_name"]),
    "purchase-orders": (PurchaseOrder, "PUR", False, ["po_number", "status"]),
    "receipts": (Receipt, "PUR", False, ["receipt_number", "delivery_ref"]),
    "receipt-lines": (ReceiptLine, "PUR", False, ["supplier_serial_ref"]),
    "locations": (Location, "INV", False, ["code", "label", "purpose"]),
    "balances": (Balance, "INV", False, ["claim_ref", "currency"]),
    "movements": (Movement, "INV", True, ["movement_type", "event_ref"]),
    "transfers": (Transfer, "INV", False, ["transfer_number", "status", "dispute_note"]),
    "prices": (Price, "PRC", False, ["channel", "currency"]),
    "bundles": (Bundle, "PRC", False, ["code", "name_en", "name_km"]),
    "promotions": (Promotion, "PRC", False, ["code", "name"]),
    "overrides": (PriceOverride, "PRC", False, ["reason", "status"]),
    "carts": (Cart, "POS", False, ["cart_number", "channel", "customer_ref"]),
    "cart-lines": (CartLine, "POS", False, ["status"]),
    "sales": (Sale, "POS", True, ["invoice_number", "currency", "status"]),
    "sale-lines": (SaleLine, "POS", True, ["description_en", "serial_snapshot"]),
    "tenders": (Tender, "PAY", False, ["method", "currency", "provider_ref"]),
    "provider-events": (ProviderEvent, "PAY", False, ["provider_ref", "event_key", "outcome"]),
    "fx-rates": (FxRate, "PAY", False, ["source_currency", "target_currency"]),
    "store-credits": (StoreCredit, "PAY", False, ["source_ref", "currency"]),
    "customers": (Customer, "CRM", False, ["customer_no", "display_name", "phone", "email"]),
    "consents": (Consent, "CRM", False, ["purpose", "channel"]),
    "reservations": (Reservation, "CRM", False, ["reservation_no", "status"]),
    "deposits": (Deposit, "CRM", False, ["event_ref", "entry_type"]),
    "policies": (WarrantyPolicy, "WAR", False, ["provider_type", "coverage"]),
    "entitlements": (WarrantyEntitlement, "WAR", False, ["status", "term_decision"]),
    "claims": (WarrantyClaim, "WAR", False, ["claim_no", "symptom_text", "decision_code"]),
    "supplier-cases": (SupplierCase, "WAR", False, ["case_ref", "outcome_code"]),
    "returns": (ReturnRecord, "RET", False, ["return_no", "reason", "status"]),
    "inspections": (ReturnInspection, "RET", False, ["grade", "disposition"]),
    "refunds": (Refund, "RET", False, ["currency", "provider_ref", "status"]),
    "exchanges": (Exchange, "RET", False, ["currency", "status"]),
    "intakes": (TradeIntake, "TRD", False, ["intake_no", "owner_statement_ref", "status"]),
    "appraisals": (TradeAppraisal, "TRD", False, ["condition_grade", "status"]),
    "trade-offers": (TradeOffer, "TRD", False, ["currency", "status"]),
    "acquisitions": (TradeAcquisition, "TRD", False, ["settlement_ref", "status"]),
    "jobs": (RepairJob, "REP", False, ["job_no", "fault_note", "status"]),
    "estimates": (RepairEstimate, "REP", False, ["decision_ref", "status"]),
    "part-issues": (PartIssue, "REP", False, ["source_ref", "status"]),
    "job-events": (JobEvent, "REP", True, ["event_code", "recipient_ref"]),
    "counts": (StockCount, "CNT", False, ["count_no", "scope_type", "status"]),
    "observations": (CountObservation, "CNT", False, ["status"]),
    "discrepancies": (CountDiscrepancy, "CNT", False, ["source_ref", "discrepancy_type"]),
    "adjustments": (StockAdjustment, "CNT", False, ["reason", "status"]),
    "shifts": (Shift, "FIN", False, ["shift_no", "currency", "status"]),
    "cash-entries": (CashEntry, "FIN", True, ["reason_code", "event_ref"]),
    "closings": (ShiftClosing, "FIN", False, ["status", "disposition_note"]),
    "journals": (JournalEntry, "FIN", True, ["source_ref", "account_code", "account_name"]),
    "report-runs": (ReportRun, "RPT", True, ["report_code"]),
    "audit-events": (AuditEvent, "RPT", True, ["actor_ref", "source_ref", "event_type", "reason"]),
    "imports": (ImportBatch, "RPT", False, ["batch_type", "source_digest"]),
    "documents": (GeneratedDocument, "RPT", True, ["source_ref", "document_type", "locale"]),
}

ACTION_STATUS_TRANSITIONS: dict[str, str] = {
    "activate": "ACTIVE",
    "retire": "RETIRED",
    "pair": "PAIRED",
    "revoke": "REVOKED",
    "disable": "DISABLED",
    "assign": "ACTIVE",
    "publish": "PUBLISHED",
    "approve": "APPROVED",
    "reject": "REJECTED",
    "suspend": "SUSPENDED",
    "quarantine": "QUARANTINED",
    "register": "AVAILABLE",
    "bind": "ACTIVE",
    "record": "RECORDED",
    "submit": "SUBMITTED",
    "close": "CLOSED",
    "post": "POSTED",
    "reverse": "REVERSED",
    "inspect": "INSPECTED",
    "reserve": "RESERVED",
    "release": "RELEASED",
    "dispatch": "IN_TRANSIT",
    "receive": "RECEIVED",
    "dispute": "DISPUTED",
    "pause": "PAUSED",
    "open": "OPEN",
    "hold": "HELD",
    "resume": "OPEN",
    "void": "VOIDED",
    "authorize": "AUTHORIZED",
    "ingest": "INGESTED",
    "reconcile": "RECONCILED",
    "issue": "ISSUED",
    "apply": "APPLIED",
    "merge": "MERGED",
    "withdraw": "WITHDRAWN",
    "convert": "CONVERTED",
    "cancel": "CANCELLED",
    "refund": "REFUNDED",
    "supersede": "SUPERSEDED",
    "decide": "DECIDED",
    "commit": "COMMITTED",
    "abort": "ABORTED",
    "acknowledge": "ACKNOWLEDGED",
    "accept": "ACCEPTED",
    "decline": "DECLINED",
    "deliver": "DELIVERED",
    "revise": "REVISED",
    "return": "RETURNED",
    "freeze": "FROZEN",
    "scan": "SCANNED",
    "recount": "RECOUNTED",
    "investigate": "INVESTIGATING",
    "start": "OPEN",
    "review": "REVIEWED",
    "validate": "VALIDATED",
    "generate": "GENERATED",
}

SENSITIVE_COST_FIELDS = {"cost", "default_cost_usd", "unit_cost", "landed_cost", "moving_avg_cost", "total_cost"}
HIDDEN_FIELDS = {"password_hash", "totp_secret"}


def _serialize_row(obj: Any, principal: Principal, resource_slug: str, reveal_ids: bool = False) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for col in obj.__table__.columns:
        name = col.name
        if name in HIDDEN_FIELDS:
            continue
        val = getattr(obj, name)
        if isinstance(val, Decimal):
            val = float(val)
        elif isinstance(val, (datetime, date)):
            val = val.isoformat()

        # SEC-03 / FR-052: Hide procurement cost from unauthorized roles
        if name in SENSITIVE_COST_FIELDS and not principal.can_view_cost:
            val = None

        # SEC-03 / NFR-34 / FR-088: Mask full hardware identifiers in list views by default
        if not reveal_ids and name in ("normalized_value", "serial_snapshot", "supplier_serial_ref") and val:
            val = mask_identifier(str(val))

        out[name] = val
    return out


def _coerce_value(col, val: Any) -> Any:
    if val is None:
        return None
    py_type = col.type.python_type
    if py_type is Decimal:
        return Decimal(str(val))
    if py_type is int:
        return int(val)
    if py_type is bool:
        return bool(val)
    if py_type is datetime and isinstance(val, str):
        return datetime.fromisoformat(val.replace("Z", "+00:00"))
    if py_type is date and isinstance(val, str):
        return date.fromisoformat(val[:10])
    return val


@router.get("/resources/catalog")
async def get_resource_catalog(principal: Principal = Depends(get_current_principal)):
    items = []
    for slug, (model, mod_code, immutable, _) in RESOURCE_REGISTRY.items():
        if principal.can(mod_code, "view"):
            items.append({
                "slug": slug,
                "module": mod_code,
                "immutable": immutable,
                "columns": [c.name for c in model.__table__.columns if c.name not in HIDDEN_FIELDS],
            })
    return {"items": items, "total": len(items)}


@router.get("/{resource}")
async def list_resource(
    resource: str,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=200),
    q: str | None = Query(default=None),
    status: str | None = Query(default=None),
    sort: str | None = Query(default=None),
    reveal_ids: bool = Query(default=False),
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    if resource not in RESOURCE_REGISTRY:
        raise not_found(f"Resource '{resource}'")
    model, mod_code, _, search_cols = RESOURCE_REGISTRY[resource]
    if not principal.can(mod_code, "view"):
        raise forbidden(f"Missing permission {mod_code}:view")

    stmt = select(model).where(model.merchant_id == principal.merchant_id)
    if status and hasattr(model, "status"):
        stmt = stmt.where(model.status == status)

    if q and search_cols:
        like_term = f"%{q.strip()}%"
        from sqlalchemy import or_, cast, String
        clauses = [cast(getattr(model, c), String).ilike(like_term) for c in search_cols if hasattr(model, c)]
        if clauses:
            stmt = stmt.where(or_(*clauses))

    total = (await db.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one()

    order_col = getattr(model, "created_at", None) or getattr(model, "occurred_at", None) or model.id
    order_dir = desc
    if sort:
        desc_flag = sort.startswith("-")
        col_name = sort[1:] if desc_flag else sort
        if hasattr(model, col_name):
            order_col = getattr(model, col_name)
            order_dir = desc if desc_flag else asc

    rows = (
        await db.execute(stmt.order_by(order_dir(order_col)).offset((page - 1) * page_size).limit(page_size))
    ).scalars().all()

    can_reveal = reveal_ids and principal.can_view_full_identifiers
    return {
        "items": [_serialize_row(r, principal, resource, reveal_ids=can_reveal) for r in rows],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": max(1, (total + page_size - 1) // page_size),
    }


@router.post("/{resource}", status_code=201)
async def create_resource(
    resource: str,
    payload: dict[str, Any] = Body(...),
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    if resource not in RESOURCE_REGISTRY:
        raise not_found(f"Resource '{resource}'")
    model, mod_code, immutable, _ = RESOURCE_REGISTRY[resource]
    if resource == "audit-events":
        raise forbidden("Audit events are system-generated and append-only")
    if not principal.can(mod_code, "create"):
        raise forbidden(f"Missing permission {mod_code}:create")

    # Domain-specific validations on create
    if resource == "identifiers":
        raw_val = str(payload.get("normalized_value", "")).strip()
        kind = str(payload.get("kind", "IMEI")).upper()
        if not raw_val:
            raise bad_request("ERR_INVALID_IDENTIFIER", "Identifier value is required")
        if kind == "IMEI" and not validate_imei_luhn(raw_val):
            raise bad_request("ERR_INVALID_IMEI", "IMEI must be 15 numeric digits passing Luhn check (preserving leading zeros)")
        dup = (
            await db.execute(
                select(Identifier).where(
                    Identifier.merchant_id == principal.merchant_id,
                    Identifier.normalized_value == raw_val,
                    Identifier.active == True,  # noqa: E712
                )
            )
        ).scalar_one_or_none()
        if dup:
            raise conflict(
                "ERR_DUPLICATE_IDENTIFIER",
                "Active hardware identifier already bound to another device; identity conflict review required",
                {"existing_device_id": dup.device_id},
            )

    if resource == "fx-rates":
        rate_val = Decimal(str(payload.get("rate", 0)))
        if rate_val <= Decimal("0"):
            raise bad_request("ERR_INVALID_FX_RATE", "Conversion rate must be positive")

    if resource == "purchase-orders":
        sup = await db.get(Supplier, payload.get("supplier_id"))
        if sup and not sup.approved:
            raise bad_request("ERR_SUPPLIER_NOT_APPROVED", "Purchasing is only allowed from approved suppliers")

    kwargs: dict[str, Any] = {}
    for col in model.__table__.columns:
        name = col.name
        if name in ("id", "created_at", "updated_at", "row_version"):
            continue
        if name == "merchant_id":
            kwargs[name] = principal.merchant_id
        elif name == "outlet_id":
            kwargs[name] = payload.get("outlet_id") or principal.outlet_id
        elif name in ("created_by", "updated_by"):
            kwargs[name] = principal.user_id
        elif name == "password_hash":
            raw_pw = payload.get("password") or "Password123!"
            kwargs[name] = hash_password(str(raw_pw))
        elif name in payload:
            kwargs[name] = _coerce_value(col, payload[name])

    obj = model(**kwargs)
    db.add(obj)
    try:
        await db.flush()
    except Exception as exc:
        raise conflict("ERR_DUPLICATE_OR_CONSTRAINT", f"Database constraint error: {str(exc)[:180]}")

    await record_audit(
        db, principal.merchant_id, principal.outlet_id, principal.login_name,
        obj.id, f"{resource.upper()}_CREATED", before_after={"after": {"id": obj.id}},
    )
    return _serialize_row(obj, principal, resource, reveal_ids=principal.can_view_full_identifiers)


@router.get("/{resource}/{item_id}")
async def get_resource(
    resource: str,
    item_id: str,
    reveal_ids: bool = Query(default=False),
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    if resource not in RESOURCE_REGISTRY:
        raise not_found(f"Resource '{resource}'")
    model, mod_code, _, _ = RESOURCE_REGISTRY[resource]
    if not principal.can(mod_code, "view"):
        raise forbidden(f"Missing permission {mod_code}:view")

    obj = await db.get(model, item_id)
    if not obj or obj.merchant_id != principal.merchant_id:
        raise not_found(resource)
    return _serialize_row(obj, principal, resource, reveal_ids=(reveal_ids and principal.can_view_full_identifiers))


@router.patch("/{resource}/{item_id}")
async def update_resource(
    resource: str,
    item_id: str,
    payload: dict[str, Any] = Body(...),
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    if resource not in RESOURCE_REGISTRY:
        raise not_found(f"Resource '{resource}'")
    model, mod_code, immutable, _ = RESOURCE_REGISTRY[resource]
    if immutable:
        raise forbidden(f"Posted {resource} records are immutable; use a compensating entry")
    if not principal.can(mod_code, "update"):
        raise forbidden(f"Missing permission {mod_code}:update")

    obj = await db.get(model, item_id)
    if not obj or obj.merchant_id != principal.merchant_id:
        raise not_found(resource)

    expected_ver = payload.get("row_version")
    if expected_ver is not None and hasattr(obj, "row_version") and int(expected_ver) != obj.row_version:
        raise conflict("ERR_STALE_VERSION", f"Stale row_version: expected {obj.row_version}, got {expected_ver}")

    changed: dict[str, Any] = {}
    for col in model.__table__.columns:
        name = col.name
        if name in ("id", "merchant_id", "created_at", "updated_at", "row_version", "created_by", "password_hash", "totp_secret"):
            continue
        if name in payload:
            new_val = _coerce_value(col, payload[name])
            old_val = getattr(obj, name)
            if old_val != new_val:
                setattr(obj, name, new_val)
                changed[name] = {"before": str(old_val), "after": str(new_val)}

    if hasattr(obj, "row_version"):
        obj.row_version += 1
    if hasattr(obj, "updated_by"):
        obj.updated_by = principal.user_id

    await db.flush()
    await record_audit(
        db, principal.merchant_id, principal.outlet_id, principal.login_name,
        obj.id, f"{resource.upper()}_UPDATED", before_after=changed,
    )
    return _serialize_row(obj, principal, resource, reveal_ids=principal.can_view_full_identifiers)


@router.post("/{resource}/{item_id}/{action}")
async def execute_resource_action(
    resource: str,
    item_id: str,
    action: str,
    payload: dict[str, Any] = Body(default={}),
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    if resource not in RESOURCE_REGISTRY:
        raise not_found(f"Resource '{resource}'")
    model, mod_code, _, _ = RESOURCE_REGISTRY[resource]
    if action not in ACTION_STATUS_TRANSITIONS:
        raise bad_request("ERR_UNKNOWN_ACTION", f"Unsupported action '{action}'")

    required_perm = "approve" if action in ("approve", "reject") else "manage"
    if not principal.can(mod_code, required_perm):
        raise forbidden(f"Missing permission {mod_code}:{required_perm}")

    obj = await db.get(model, item_id)
    if not obj or obj.merchant_id != principal.merchant_id:
        raise not_found(resource)

    # SEC-05 / Section 16.4: Separation of duties — deny self-approval
    if action == "approve" and hasattr(obj, "requested_by") and getattr(obj, "requested_by") == principal.user_id:
        raise forbidden("Separation of duties violation: requester cannot self-approve")

    # FR-036 / BR-INV-01: Block location retirement while units/quantities remain
    if resource == "locations" and action == "retire":
        rem = (
            await db.execute(
                select(func.coalesce(func.sum(Balance.on_hand), 0)).where(
                    Balance.location_id == obj.id, Balance.on_hand > 0
                )
            )
        ).scalar_one()
        if rem > 0:
            raise conflict("ERR_LOCATION_NOT_EMPTY", f"Cannot retire location with {rem} unit(s) remaining on hand")

    # FR-005 / SEC-10: Revoke active sessions when a staff account is disabled
    if resource == "users" and action == "disable":
        obj.active = False
        sessions = (await db.execute(select(UserSession).where(UserSession.user_id == obj.id, UserSession.revoked == False))).scalars().all()  # noqa: E712
        for s in sessions:
            s.revoked = True

    if resource == "terminals" and action == "revoke":
        obj.active = False

    if resource == "suppliers" and action == "suspend":
        obj.approved = False
    elif resource == "suppliers" and action == "approve":
        obj.approved = True

    if resource == "devices" and action == "quarantine":
        obj.status_code = "QUARANTINED"
        obj.resale_cleared = False

    prev_status = getattr(obj, "status", None)
    new_status = ACTION_STATUS_TRANSITIONS[action]
    if hasattr(obj, "status"):
        obj.status = new_status
    if action == "approve" and hasattr(obj, "approved_by"):
        obj.approved_by = principal.user_id
    if hasattr(obj, "row_version"):
        obj.row_version += 1
    if hasattr(obj, "updated_by"):
        obj.updated_by = principal.user_id

    await db.flush()
    await record_audit(
        db, principal.merchant_id, principal.outlet_id, principal.login_name,
        obj.id, f"{resource.upper()}_{action.upper()}",
        reason=payload.get("reason"),
        before_after={"status": {"before": prev_status, "after": new_status}},
    )
    return _serialize_row(obj, principal, resource, reveal_ids=principal.can_view_full_identifiers)


@router.get("/{resource}/{item_id}/history")
async def get_resource_history(
    resource: str,
    item_id: str,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    if resource not in RESOURCE_REGISTRY:
        raise not_found(f"Resource '{resource}'")
    _, mod_code, _, _ = RESOURCE_REGISTRY[resource]
    if not principal.can(mod_code, "view"):
        raise forbidden(f"Missing permission {mod_code}:view")

    events = (
        await db.execute(
            select(AuditEvent)
            .where(AuditEvent.merchant_id == principal.merchant_id, AuditEvent.source_ref == item_id)
            .order_by(AuditEvent.occurred_at.desc())
            .limit(100)
        )
    ).scalars().all()
    return {
        "items": [
            {
                "id": e.id,
                "actor_ref": e.actor_ref,
                "event_type": e.event_type,
                "occurred_at": e.occurred_at.isoformat(),
                "reason": e.reason,
                "before_after": e.before_after,
            }
            for e in events
        ]
    }
