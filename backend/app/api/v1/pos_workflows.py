"""
Core Transactional Domain Workflows enforcing SRS Business Rules & Acceptance Criteria:
- POS Barcode / IMEI / Serial Scan (FR-013, FR-014, FR-055, SEC-13)
- Atomic Mixed-Basket Checkout with Idempotency-Key, Dual-IMEI Dedupe, Proportional Discount,
  Split Tender (USD/KHR Cash, KHQR, Store Credit, Deposit), Warranty Entitlement,
  Signed Cash Entry (excluding KHQR), and Balanced Double-Entry Journal (FR-053..FR-070, FR-124, FR-127)
- Receipt PDF & Authorized Reprint (FR-060, LOC-01)
- Device Unit History & Audited Identifier Reveal (FR-023, FR-088, NFR-34)
- Warranty Check & Supplier RMA Replacement Linking (FR-081..FR-087)
- Returns Quarantine, Unreturned Balance Cap & Capped Component Refund (FR-089..FR-094)
- Trade-in Acquisition & Resale Clearance Gate (FR-101..FR-104)
- Repair Part Issue/Return & Non-Duplicate Handover (FR-106..FR-112)
- Shift Open/Close/Variance Review (FR-121..FR-126)
"""

from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any
from fastapi import APIRouter, Depends, Header, Query
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import Principal, get_current_principal, require_permission
from app.core.exceptions import bad_request, conflict, forbidden, not_found
from app.core.security import mask_identifier
from app.models import (
    Balance, Barcode, CashEntry, Customer, Deposit, Device, DeviceEvent,
    FxRate, Identifier, JobEvent, Location, Movement, Outlet, PartIssue,
    Price, Refund, RepairEstimate, RepairJob, Reservation, ReturnInspection,
    ReturnRecord, Sale, SaleLine, Shift, ShiftClosing, Sku, StoreCredit,
    SupplierCase, Tender, Terminal, TradeAcquisition, TradeAppraisal,
    TradeIntake, TradeOffer, WarrantyClaim, WarrantyEntitlement, WarrantyPolicy,
)
from app.services.domain_service import (
    allocate_proportional_discount,
    check_idempotency,
    is_warranty_eligible,
    next_document_number,
    post_balanced_journal,
    quantize_money,
    record_audit,
    store_idempotency,
)
from app.services.pdf_service import build_receipt_pdf

router = APIRouter(tags=["Operational Workflows"])


# --- 1. POS Scan & Atomic Checkout ---

@router.get("/pos/scan")
async def pos_scan(
    code: str = Query(..., min_length=1),
    principal: Principal = Depends(require_permission("POS", "view")),
    db: AsyncSession = Depends(get_db),
):
    raw = code.strip()
    mid = principal.merchant_id

    # A) Try hardware identifier (IMEI / SERIAL / EID)
    ident = (
        await db.execute(
            select(Identifier).where(
                Identifier.merchant_id == mid,
                Identifier.normalized_value == raw,
                Identifier.active == True,  # noqa: E712
            )
        )
    ).scalar_one_or_none()
    if ident:
        dev = await db.get(Device, ident.device_id)
        if not dev:
            raise not_found("Device")
        sku = await db.get(Sku, dev.sku_id)
        if not sku:
            raise not_found("SKU")

        # SEC-13 / BR-DEV-01 / BR-TRD-04: Block retail sale of customer custody, demo, quarantined, sold, or uncleared units
        eligible = (
            dev.owner_kind == "MERCHANT"
            and dev.status_code == "AVAILABLE"
            and dev.resale_cleared
        )
        block_reason = None
        if dev.owner_kind != "MERCHANT":
            block_reason = f"Unit is {dev.owner_kind} property and cannot be sold"
        elif dev.status_code != "AVAILABLE":
            block_reason = f"Unit is currently {dev.status_code} (not available for retail sale)"
        elif not dev.resale_cleared:
            block_reason = "Used/trade-in unit lacks data-clearance & condition release approval"

        loc = await db.get(Location, dev.location_id) if dev.location_id else None
        if loc and not loc.sellable and eligible:
            eligible = False
            block_reason = f"Unit is in non-sellable location ({loc.purpose})"

        price_row = (
            await db.execute(
                select(Price)
                .where(Price.merchant_id == mid, Price.sku_id == sku.id, Price.currency == "USD")
                .order_by(Price.effective_at.desc())
                .limit(1)
            )
        ).scalar_one_or_none()
        unit_price = float(price_row.amount if price_row else sku.default_price_usd)

        return {
            "match_type": "DEVICE",
            "eligible": eligible,
            "block_reason": block_reason,
            "device_id": dev.id,
            "unit_code": dev.unit_code,
            "sku_id": sku.id,
            "sku": sku.sku,
            "name_en": sku.name_en,
            "name_km": sku.name_km,
            "tracking_mode": sku.tracking_mode,
            "condition_grade": dev.condition_grade,
            "location": loc.label if loc else "Unassigned",
            "identifier_masked": mask_identifier(ident.normalized_value),
            "identifier_slot": ident.slot_no,
            "unit_price": unit_price,
            "quantity": 1,
        }

    # B) Try SKU barcode or exact SKU code
    bc = (
        await db.execute(select(Barcode).where(Barcode.merchant_id == mid, Barcode.barcode == raw))
    ).scalar_one_or_none()
    sku = None
    pack_units = 1
    if bc:
        sku = await db.get(Sku, bc.sku_id)
        pack_units = bc.package_units
    else:
        sku = (
            await db.execute(select(Sku).where(Sku.merchant_id == mid, Sku.sku == raw))
        ).scalar_one_or_none()

    if not sku:
        raise not_found(f"Barcode, SKU, or IMEI '{raw}'")

    if sku.tracking_mode in ("IMEI", "SERIAL"):
        # FR-014: Require unique device scan for serialized merchandise
        return {
            "match_type": "SKU_REQUIRES_DEVICE_SCAN",
            "eligible": False,
            "block_reason": f"SKU '{sku.sku}' is {sku.tracking_mode}-tracked; scan the unique physical device {sku.tracking_mode}",
            "sku_id": sku.id,
            "sku": sku.sku,
            "name_en": sku.name_en,
            "name_km": sku.name_km,
            "tracking_mode": sku.tracking_mode,
            "unit_price": float(sku.default_price_usd),
            "quantity": 1,
        }

    avail_qty = (
        await db.execute(
            select(func.coalesce(func.sum(Balance.on_hand - Balance.reserved), 0)).where(
                Balance.merchant_id == mid, Balance.sku_id == sku.id
            )
        )
    ).scalar_one()

    return {
        "match_type": "ACCESSORY",
        "eligible": avail_qty >= pack_units,
        "block_reason": None if avail_qty >= pack_units else f"Insufficient stock ({avail_qty} available)",
        "device_id": None,
        "sku_id": sku.id,
        "sku": sku.sku,
        "name_en": sku.name_en,
        "name_km": sku.name_km,
        "tracking_mode": sku.tracking_mode,
        "available_qty": int(avail_qty),
        "unit_price": float(sku.default_price_usd),
        "quantity": pack_units,
    }


class CheckoutLineInput(BaseModel):
    sku_id: str
    device_id: str | None = None
    quantity: float = 1


class CheckoutTenderInput(BaseModel):
    method: str  # CASH | KHQR | CARD | STORE_CREDIT | DEPOSIT
    currency: str = "USD"
    received: float
    provider_ref: str | None = None
    store_credit_id: str | None = None
    deposit_id: str | None = None


class CheckoutRequest(BaseModel):
    outlet_id: str | None = None
    terminal_id: str | None = None
    shift_id: str | None = None
    customer_id: str | None = None
    currency: str = "USD"
    discount_amount: float = 0.0
    lines: list[CheckoutLineInput]
    tenders: list[CheckoutTenderInput]


@router.post("/pos/checkout", status_code=201)
async def pos_checkout(
    body: CheckoutRequest,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    principal: Principal = Depends(require_permission("POS", "create")),
    db: AsyncSession = Depends(get_db),
):
    mid = principal.merchant_id
    payload_dict = body.model_dump()
    cached = await check_idempotency(db, mid, idempotency_key, payload_dict)
    if cached is not None:
        return cached

    if not body.lines:
        raise bad_request("ERR_EMPTY_BASKET", "Basket must contain at least one item")
    if not body.tenders:
        raise bad_request("ERR_NO_TENDER", "At least one payment tender is required")

    outlet_id = body.outlet_id or principal.outlet_id
    outlet = await db.get(Outlet, outlet_id) if outlet_id else None
    if body.terminal_id:
        term = await db.get(Terminal, body.terminal_id)
        if not term or not term.active:
            raise conflict("ERR_TERMINAL_REVOKED", "Register terminal is retired or inactive")

    # Fetch active FX USD->KHR
    fx_row = (
        await db.execute(
            select(FxRate)
            .where(FxRate.merchant_id == mid, FxRate.source_currency == "USD", FxRate.target_currency == "KHR")
            .order_by(FxRate.effective_at.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    fx_usd_khr = fx_row.rate if fx_row else Decimal("4100.0000")

    # Validate lines, deduplicate dual-IMEI devices, check integer quantities
    seen_device_ids: set[str] = set()
    resolved_lines: list[dict[str, Any]] = []
    for ln in body.lines:
        if ln.quantity <= 0 or int(ln.quantity) != ln.quantity:
            raise bad_request("ERR_NON_INTEGER_QUANTITY", "Quantities must be positive integers (FR-056)")
        qty = int(ln.quantity)
        sku = await db.get(Sku, ln.sku_id)
        if not sku or sku.merchant_id != mid:
            raise not_found(f"SKU {ln.sku_id}")

        dev = None
        serial_snap = None
        line_cost = sku.default_cost_usd * qty

        if sku.tracking_mode in ("IMEI", "SERIAL"):
            if not ln.device_id:
                raise bad_request("ERR_DEVICE_SCAN_REQUIRED", f"Serialized SKU {sku.sku} requires a scanned device_id")
            if ln.device_id in seen_device_ids:
                raise conflict("ERR_DUPLICATE_DEVICE_IN_BASKET", "Physical device already included in basket")
            seen_device_ids.add(ln.device_id)

            # Row lock the device to prevent double-sale (NFR-10 / BR-INV-02)
            dev_res = await db.execute(select(Device).where(Device.id == ln.device_id).with_for_update())
            dev = dev_res.scalar_one_or_none()
            if not dev or dev.merchant_id != mid:
                raise not_found(f"Device {ln.device_id}")
            if dev.owner_kind != "MERCHANT" or dev.status_code != "AVAILABLE" or not dev.resale_cleared:
                raise conflict("ERR_DEVICE_NOT_ELIGIBLE", f"Device {dev.unit_code} is not eligible for sale ({dev.status_code})")

            ident = (
                await db.execute(
                    select(Identifier).where(Identifier.device_id == dev.id, Identifier.active == True).order_by(Identifier.slot_no).limit(1)  # noqa: E712
                )
            ).scalar_one_or_none()
            serial_snap = ident.normalized_value if ident else dev.unit_code
            line_cost = dev.cost
            qty = 1
        else:
            bal_res = await db.execute(
                select(Balance)
                .where(Balance.merchant_id == mid, Balance.sku_id == sku.id, Balance.device_id.is_(None), Balance.on_hand >= qty)
                .with_for_update()
                .limit(1)
            )
            bal = bal_res.scalar_one_or_none()
            if not bal:
                raise conflict("ERR_INSUFFICIENT_STOCK", f"Insufficient on-hand quantity for {sku.sku}")
            line_cost = quantize_money(bal.moving_avg_cost * qty) if bal.moving_avg_cost > 0 else quantize_money(sku.default_cost_usd * qty)

        unit_price = quantize_money(sku.default_price_usd)
        gross = quantize_money(unit_price * qty)
        resolved_lines.append({
            "sku": sku,
            "device": dev,
            "serial_snapshot": serial_snap,
            "quantity": qty,
            "unit_price": unit_price,
            "gross": gross,
            "cost": quantize_money(line_cost),
        })

    subtotal = sum((r["gross"] for r in resolved_lines), Decimal("0.00"))
    discount_total = quantize_money(body.discount_amount)
    allocations = allocate_proportional_discount([r["gross"] for r in resolved_lines], discount_total)
    tax_rate = outlet.tax_rate if outlet else Decimal("0.0000")
    net_before_tax = quantize_money(subtotal - discount_total)
    tax_amount = quantize_money(net_before_tax * tax_rate)
    grand_total = quantize_money(net_before_tax + tax_amount)
    total_cost = sum((r["cost"] for r in resolved_lines), Decimal("0.00"))

    # Validate split tenders against grand_total
    remaining_due = grand_total
    tender_records_data: list[dict[str, Any]] = []
    for td_in in body.tenders:
        recv = quantize_money(td_in.received)
        if recv <= Decimal("0"):
            raise bad_request("ERR_INVALID_TENDER", "Tender received amount must be positive")
        cur = td_in.currency.upper()
        rate = Decimal("1.0000") if cur == "USD" else fx_usd_khr
        recv_usd = recv if cur == "USD" else quantize_money(recv / rate)

        if td_in.method == "STORE_CREDIT":
            if not td_in.store_credit_id:
                raise bad_request("ERR_MISSING_STORE_CREDIT", "store_credit_id required")
            sc = (
                await db.execute(select(StoreCredit).where(StoreCredit.id == td_in.store_credit_id).with_for_update())
            ).scalar_one_or_none()
            if not sc or sc.remaining < recv:
                raise conflict("ERR_INSUFFICIENT_CREDIT", "Store credit balance is insufficient")
            sc.remaining = quantize_money(sc.remaining - recv)
            if sc.remaining == Decimal("0.00"):
                sc.status = "EXHAUSTED"

        if td_in.method == "DEPOSIT":
            if not td_in.deposit_id:
                raise bad_request("ERR_MISSING_DEPOSIT", "deposit_id required")
            dep = (
                await db.execute(select(Deposit).where(Deposit.id == td_in.deposit_id).with_for_update())
            ).scalar_one_or_none()
            if not dep or dep.entry_type != "COLLECTED" or dep.applied_sale_id is not None:
                raise conflict("ERR_DEPOSIT_ALREADY_APPLIED", "Preorder deposit has already been applied or refunded (FR-078)")
            dep.entry_type = "APPLIED"

        applied_usd = min(recv_usd, remaining_due)
        change_usd = quantize_money(recv_usd - applied_usd) if td_in.method == "CASH" else Decimal("0.00")
        applied_cur = applied_usd if cur == "USD" else quantize_money(applied_usd * rate)
        change_cur = change_usd if cur == "USD" else quantize_money(change_usd * rate)
        remaining_due = quantize_money(remaining_due - applied_usd)

        tender_records_data.append({
            "method": td_in.method.upper(),
            "currency": cur,
            "received": recv,
            "applied": applied_cur,
            "change_amount": change_cur,
            "fx_rate_snapshot": rate,
            "base_applied_usd": applied_usd,
            "provider_ref": td_in.provider_ref,
            "deposit_id": td_in.deposit_id,
        })

    if remaining_due > Decimal("0.00"):
        raise bad_request("ERR_UNDERPAID", f"Tender total is short by USD {remaining_due}")

    inv_no = await next_document_number(db, mid, "SALE", "INV")
    sale = Sale(
        merchant_id=mid,
        outlet_id=outlet_id,
        invoice_number=inv_no,
        shift_id=body.shift_id,
        terminal_id=body.terminal_id,
        customer_id=body.customer_id,
        cashier_id=principal.user_id,
        currency="USD",
        subtotal=subtotal,
        discount=discount_total,
        tax=tax_amount,
        total=grand_total,
        total_cost=total_cost,
        outlet_snapshot={"code": outlet.code, "display_name": outlet.display_name} if outlet else {},
        operation_key=idempotency_key,
        status="POSTED",
        created_by=principal.user_id,
        updated_by=principal.user_id,
    )
    db.add(sale)
    await db.flush()

    today = datetime.now(timezone.utc).date()
    created_lines: list[dict[str, Any]] = []
    for idx, r in enumerate(resolved_lines):
        alloc_disc = allocations[idx]
        line_net = quantize_money(r["gross"] - alloc_disc)
        sku: Sku = r["sku"]
        dev: Device | None = r["device"]

        sl = SaleLine(
            merchant_id=mid,
            outlet_id=outlet_id,
            sale_id=sale.id,
            sku_id=sku.id,
            device_id=dev.id if dev else None,
            description_en=sku.name_en,
            description_km=sku.name_km,
            serial_snapshot=r["serial_snapshot"],
            quantity=r["quantity"],
            unit_price=r["unit_price"],
            allocated_discount=alloc_disc,
            net=line_net,
            cost=r["cost"],
            status="POSTED",
            created_by=principal.user_id,
        )
        db.add(sl)
        await db.flush()

        if dev:
            prev_st = dev.status_code
            dev.status_code = "SOLD"
            dev.owner_kind = "CUSTOMER"
            dev.resale_cleared = False
            dev.row_version += 1
            db.add(DeviceEvent(
                merchant_id=mid, outlet_id=outlet_id, device_id=dev.id,
                event_type="SOLD", source_ref=inv_no, actor_id=principal.user_id,
                previous_state=prev_st, new_state="SOLD",
            ))
            # Zero serialized balance
            bal = (await db.execute(select(Balance).where(Balance.device_id == dev.id))).scalar_one_or_none()
            if bal:
                bal.on_hand = 0
                bal.reserved = 0
            db.add(Movement(
                merchant_id=mid, outlet_id=outlet_id, sku_id=sku.id, device_id=dev.id,
                from_id=dev.location_id, to_id=None, quantity=1, unit_cost=dev.cost,
                movement_type="SALE_ISSUE", event_ref=inv_no, created_by=principal.user_id,
            ))
            # Auto-create warranty entitlement (inclusive start, exclusive end)
            pol = (
                await db.execute(select(WarrantyPolicy).where(WarrantyPolicy.merchant_id == mid, WarrantyPolicy.sku_id == sku.id).limit(1))
            ).scalar_one_or_none()
            months = pol.duration_months if pol else 12
            end_yr = today.year + (today.month - 1 + months) // 12
            end_mo = ((today.month - 1 + months) % 12) + 1
            ends_before = date(end_yr, end_mo, min(today.day, 28))
            db.add(WarrantyEntitlement(
                merchant_id=mid, outlet_id=outlet_id, sale_line_id=sl.id,
                device_id=dev.id, policy_id=pol.id if pol else "DEFAULT",
                starts_on=today, ends_before=ends_before, status="ACTIVE",
                created_by=principal.user_id,
            ))
        else:
            bal = (
                await db.execute(
                    select(Balance).where(Balance.merchant_id == mid, Balance.sku_id == sku.id, Balance.device_id.is_(None), Balance.on_hand >= r["quantity"]).limit(1)
                )
            ).scalar_one_or_none()
            if bal:
                bal.on_hand -= r["quantity"]
            db.add(Movement(
                merchant_id=mid, outlet_id=outlet_id, sku_id=sku.id,
                from_id=bal.location_id if bal else None, to_id=None,
                quantity=r["quantity"], unit_cost=r["cost"],
                movement_type="SALE_ISSUE", event_ref=inv_no, created_by=principal.user_id,
            ))

        created_lines.append({
            "id": sl.id,
            "sku_id": sku.id,
            "device_id": dev.id if dev else None,
            "description_en": sl.description_en,
            "quantity": sl.quantity,
            "unit_price": float(sl.unit_price),
            "allocated_discount": float(sl.allocated_discount),
            "net": float(sl.net),
        })

    # Persist tenders & signed cash drawer entries (FR-123, FR-124: exclude KHQR from physical cash)
    created_tenders: list[dict[str, Any]] = []
    cash_total_usd = Decimal("0.00")
    non_cash_total_usd = Decimal("0.00")
    for td_data in tender_records_data:
        dep_id = td_data.pop("deposit_id", None)
        if dep_id:
            dep_obj = await db.get(Deposit, dep_id)
            if dep_obj:
                dep_obj.applied_sale_id = sale.id

        td = Tender(
            merchant_id=mid, outlet_id=outlet_id, sale_id=sale.id,
            status="POSTED", created_by=principal.user_id, **td_data,
        )
        db.add(td)
        await db.flush()

        if td.method == "CASH":
            cash_total_usd += td.base_applied_usd
            if body.shift_id:
                db.add(CashEntry(
                    merchant_id=mid, outlet_id=outlet_id, shift_id=body.shift_id,
                    tender_id=td.id, signed_amount=td.applied,
                    reason_code="SALE_CASH", event_ref=inv_no, created_by=principal.user_id,
                ))
        else:
            non_cash_total_usd += td.base_applied_usd

        created_tenders.append({
            "id": td.id,
            "method": td.method,
            "currency": td.currency,
            "received": float(td.received),
            "applied": float(td.applied),
            "change_amount": float(td.change_amount),
        })

    # Post balanced double-entry accounting journal (FR-127)
    journal_lines: list[tuple[str, str, Decimal, Decimal]] = []
    if cash_total_usd > 0:
        journal_lines.append(("1010", "Cash on Hand", cash_total_usd, Decimal("0.00")))
    if non_cash_total_usd > 0:
        journal_lines.append(("1020", "Electronic / Credit Clearing", non_cash_total_usd, Decimal("0.00")))
    journal_lines.append(("4010", "Retail Sales Revenue", Decimal("0.00"), net_before_tax))
    if tax_amount > 0:
        journal_lines.append(("2100", "Sales Tax Payable", Decimal("0.00"), tax_amount))
    if total_cost > 0:
        journal_lines.append(("5010", "Cost of Goods Sold", total_cost, Decimal("0.00")))
        journal_lines.append(("1200", "Merchandise Inventory", Decimal("0.00"), total_cost))

    await post_balanced_journal(db, mid, outlet_id, inv_no, journal_lines, "USD", principal.user_id, today)
    await record_audit(db, mid, outlet_id, principal.login_name, sale.id, "SALE_POSTED", before_after={"invoice_number": inv_no, "total": float(grand_total)})

    resp = {
        "sale_id": sale.id,
        "invoice_number": inv_no,
        "currency": "USD",
        "subtotal": float(subtotal),
        "discount": float(discount_total),
        "tax": float(tax_amount),
        "total": float(grand_total),
        "lines": created_lines,
        "tenders": created_tenders,
        "receipt_pdf_url": f"/api/v1/sales/{sale.id}/receipt.pdf",
    }
    await store_idempotency(db, mid, idempotency_key, payload_dict, "SALE", sale.id, resp)
    return resp


@router.get("/sales/{sale_id}/receipt.pdf")
async def download_receipt_pdf(
    sale_id: str,
    locale: str = Query(default="en"),
    principal: Principal = Depends(require_permission("POS", "view")),
    db: AsyncSession = Depends(get_db),
):
    sale = await db.get(Sale, sale_id)
    if not sale or sale.merchant_id != principal.merchant_id:
        raise not_found("Sale")
    lines = (await db.execute(select(SaleLine).where(SaleLine.sale_id == sale.id))).scalars().all()
    tenders = (await db.execute(select(Tender).where(Tender.sale_id == sale.id))).scalars().all()
    cust = await db.get(Customer, sale.customer_id) if sale.customer_id else None

    is_reprint = sale.reprint_count > 0
    sale.reprint_count += 1
    await db.flush()

    pdf_bytes = build_receipt_pdf(
        sale_data={
            "invoice_number": sale.invoice_number,
            "created_at": sale.created_at.isoformat(),
            "outlet_name": (sale.outlet_snapshot or {}).get("display_name", "Phnom Penh Flagship"),
            "customer_name": cust.display_name if cust else "Walk-in Customer",
            "subtotal": float(sale.subtotal),
            "discount": float(sale.discount),
            "tax": float(sale.tax),
            "total": float(sale.total),
        },
        lines=[
            {
                "description_en": ln.description_en,
                "description_km": ln.description_km,
                "serial_snapshot": mask_identifier(ln.serial_snapshot) if ln.serial_snapshot else "-",
                "quantity": ln.quantity,
                "unit_price": float(ln.unit_price),
                "net": float(ln.net),
            }
            for ln in lines
        ],
        tenders=[
            {
                "method": t.method,
                "currency": t.currency,
                "received": float(t.received),
                "applied": float(t.applied),
                "change_amount": float(t.change_amount),
            }
            for t in tenders
        ],
        locale=locale,
        is_reprint=is_reprint,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'inline; filename="{sale.invoice_number}_{locale}.pdf"'},
    )


# --- 2. Device Unit History & Audited Identifier Reveal ---

@router.get("/devices/lookup")
async def device_lookup(
    q: str = Query(..., min_length=2),
    principal: Principal = Depends(require_permission("DEV", "view")),
    db: AsyncSession = Depends(get_db),
):
    mid = principal.merchant_id
    term = q.strip()
    ident = (
        await db.execute(select(Identifier).where(Identifier.merchant_id == mid, Identifier.normalized_value == term))
    ).scalar_one_or_none()

    dev = None
    if ident:
        dev = await db.get(Device, ident.device_id)
    else:
        dev = (
            await db.execute(select(Device).where(Device.merchant_id == mid, Device.unit_code.ilike(f"%{term}%")).limit(1))
        ).scalar_one_or_none()

    if not dev:
        raise not_found(f"Device '{term}'")

    sku = await db.get(Sku, dev.sku_id)
    idents = (await db.execute(select(Identifier).where(Identifier.device_id == dev.id).order_by(Identifier.slot_no))).scalars().all()
    events = (await db.execute(select(DeviceEvent).where(DeviceEvent.device_id == dev.id).order_by(DeviceEvent.occurred_at.desc()))).scalars().all()
    ents = (await db.execute(select(WarrantyEntitlement).where(WarrantyEntitlement.device_id == dev.id))).scalars().all()

    return {
        "device": {
            "id": dev.id,
            "unit_code": dev.unit_code,
            "sku": sku.sku if sku else None,
            "name_en": sku.name_en if sku else None,
            "owner_kind": dev.owner_kind,
            "condition_grade": dev.condition_grade,
            "status_code": dev.status_code,
            "resale_cleared": dev.resale_cleared,
            "cost": float(dev.cost) if principal.can_view_cost else None,
        },
        "identifiers": [
            {"id": i.id, "kind": i.kind, "slot_no": i.slot_no, "masked_value": mask_identifier(i.normalized_value), "active": i.active}
            for i in idents
        ],
        "events": [
            {"id": e.id, "event_type": e.event_type, "source_ref": e.source_ref, "occurred_at": e.occurred_at.isoformat(), "previous_state": e.previous_state, "new_state": e.new_state}
            for e in events
        ],
        "entitlements": [
            {
                "id": w.id,
                "starts_on": w.starts_on.isoformat(),
                "ends_before": w.ends_before.isoformat(),
                "eligible_today": is_warranty_eligible(w.starts_on, w.ends_before, datetime.now(timezone.utc).date()),
                "status": w.status,
            }
            for w in ents
        ],
    }


@router.post("/devices/{device_id}/reveal-identifiers")
async def reveal_device_identifiers(
    device_id: str,
    reason: str = Query(default="Authorized operational verification"),
    principal: Principal = Depends(require_permission("DEV", "view")),
    db: AsyncSession = Depends(get_db),
):
    if not principal.can_view_full_identifiers:
        raise forbidden("Role is not authorized to unmask full hardware identifiers")
    dev = await db.get(Device, device_id)
    if not dev or dev.merchant_id != principal.merchant_id:
        raise not_found("Device")
    idents = (await db.execute(select(Identifier).where(Identifier.device_id == dev.id).order_by(Identifier.slot_no))).scalars().all()
    await record_audit(db, principal.merchant_id, principal.outlet_id, principal.login_name, dev.id, "IDENTIFIER_UNMASKED", reason=reason)
    return {
        "device_id": dev.id,
        "identifiers": [{"kind": i.kind, "slot_no": i.slot_no, "value": i.normalized_value, "active": i.active} for i in idents],
    }


# --- 3. Warranty Eligibility Check & Supplier RMA Replacement ---

@router.get("/warranty/check")
async def check_warranty(
    identifier: str = Query(...),
    check_date: str | None = Query(default=None),
    principal: Principal = Depends(require_permission("WAR", "view")),
    db: AsyncSession = Depends(get_db),
):
    mid = principal.merchant_id
    ident = (await db.execute(select(Identifier).where(Identifier.merchant_id == mid, Identifier.normalized_value == identifier.strip()))).scalar_one_or_none()
    if not ident:
        raise not_found("Device identifier")
    ent = (
        await db.execute(
            select(WarrantyEntitlement)
            .where(WarrantyEntitlement.device_id == ident.device_id)
            .order_by(WarrantyEntitlement.starts_on.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    if not ent:
        raise not_found("Warranty entitlement")
    cdate = date.fromisoformat(check_date) if check_date else datetime.now(timezone.utc).date()
    return {
        "entitlement_id": ent.id,
        "device_id": ent.device_id,
        "starts_on": ent.starts_on.isoformat(),
        "ends_before": ent.ends_before.isoformat(),
        "check_date": cdate.isoformat(),
        "eligible": is_warranty_eligible(ent.starts_on, ent.ends_before, cdate),
        "status": ent.status,
    }


# --- 4. Returns & Capped Component Refunds (BR-RET-01..03) ---

class ReturnRefundRequest(BaseModel):
    sale_line_id: str
    device_id: str | None = None
    quantity: int = 1
    reason: str
    refund_amount: float
    currency: str = "USD"


@router.post("/returns/process", status_code=201)
async def process_return_and_refund(
    body: ReturnRefundRequest,
    principal: Principal = Depends(require_permission("RET", "create")),
    db: AsyncSession = Depends(get_db),
):
    mid = principal.merchant_id
    sl = await db.get(SaleLine, body.sale_line_id)
    if not sl or sl.merchant_id != mid:
        raise not_found("Sale line")

    if sl.device_id and body.device_id and sl.device_id != body.device_id:
        raise conflict("ERR_WRONG_RETURN_DEVICE", "Returned physical device does not match the sold line (BR-RET-01)")

    remaining_qty = sl.quantity - sl.returned_qty
    if body.quantity <= 0 or body.quantity > remaining_qty:
        raise conflict("ERR_EXCEEDS_RETURNABLE_QTY", f"Only {remaining_qty} unit(s) remaining returnable on this line (FR-090)")

    max_refund = quantize_money(sl.net - sl.refunded_amount)
    req_refund = quantize_money(body.refund_amount)
    if req_refund > max_refund:
        raise conflict(
            "ERR_REFUND_EXCEEDS_ALLOCATION",
            f"Refund {req_refund} exceeds remaining allocated line value {max_refund} (BR-RET-03)",
        )

    ret_no = await next_document_number(db, mid, "RETURN", "RET")
    ret = ReturnRecord(
        merchant_id=mid, outlet_id=principal.outlet_id, return_no=ret_no,
        sale_line_id=sl.id, device_id=sl.device_id, quantity=body.quantity,
        reason=body.reason, requested_by=principal.user_id, status="QUARANTINED",
    )
    db.add(ret)
    await db.flush()

    insp = ReturnInspection(
        merchant_id=mid, outlet_id=principal.outlet_id, return_id=ret.id,
        grade="PENDING_INSPECTION", disposition="QUARANTINE", inspected_by=principal.user_id,
        status="QUARANTINED",
    )
    db.add(insp)

    if sl.device_id:
        dev = await db.get(Device, sl.device_id)
        if dev:
            dev.status_code = "QUARANTINED"
            dev.owner_kind = "MERCHANT"
            dev.resale_cleared = False
            db.add(DeviceEvent(merchant_id=mid, outlet_id=principal.outlet_id, device_id=dev.id, event_type="RETURN_QUARANTINED", source_ref=ret_no, actor_id=principal.user_id, new_state="QUARANTINED"))

    ref = Refund(
        merchant_id=mid, outlet_id=principal.outlet_id, return_id=ret.id,
        amount=req_refund, currency=body.currency, status="POSTED",
    )
    db.add(ref)
    sl.returned_qty += body.quantity
    sl.refunded_amount = quantize_money(sl.refunded_amount + req_refund)
    await db.flush()

    await record_audit(db, mid, principal.outlet_id, principal.login_name, ret.id, "RETURN_PROCESSED", reason=body.reason, before_after={"refund": float(req_refund)})
    return {"return_id": ret.id, "return_no": ret_no, "refund_id": ref.id, "refund_amount": float(req_refund), "disposition": "QUARANTINE"}


# --- 5. Trade-in Acquisition & Resale Gate (FR-101..104) ---

class TradeAcquireRequest(BaseModel):
    offer_id: str
    settlement_ref: str


@router.post("/trade-ins/acquire", status_code=201)
async def acquire_trade_in(
    body: TradeAcquireRequest,
    principal: Principal = Depends(require_permission("TRD", "manage")),
    db: AsyncSession = Depends(get_db),
):
    mid = principal.merchant_id
    offer = await db.get(TradeOffer, body.offer_id)
    if not offer or offer.merchant_id != mid:
        raise not_found("Trade offer")
    if offer.status == "DECLINED":
        raise conflict("ERR_OFFER_DECLINED", "Cannot acquire inventory after customer declined offer (FR-102)")

    existing = (await db.execute(select(TradeAcquisition).where(TradeAcquisition.offer_id == offer.id))).scalar_one_or_none()
    if existing:
        return {"acquisition_id": existing.id, "device_id": existing.device_id, "cost": float(existing.cost), "resale_cleared": existing.data_cleared, "idempotent": True}

    appr = await db.get(TradeAppraisal, offer.appraisal_id)
    intake = await db.get(TradeIntake, appr.intake_id) if appr else None
    if not appr or not intake:
        raise not_found("Trade intake/appraisal")

    offer.status = "ACCEPTED"
    acq = TradeAcquisition(
        merchant_id=mid, outlet_id=principal.outlet_id, offer_id=offer.id,
        device_id=intake.device_id, settlement_ref=body.settlement_ref,
        cost=offer.amount, data_cleared=False, status="ACQUIRED_PENDING_CLEARANCE",
    )
    db.add(acq)

    dev = await db.get(Device, intake.device_id)
    if dev:
        dev.owner_kind = "MERCHANT"
        dev.cost = offer.amount
        dev.status_code = "PENDING_CLEARANCE"
        dev.resale_cleared = False  # FR-104: Gate resale on data clearance + approval
    await db.flush()
    await record_audit(db, mid, principal.outlet_id, principal.login_name, acq.id, "TRADE_IN_ACQUIRED", before_after={"cost": float(offer.amount)})
    return {"acquisition_id": acq.id, "device_id": acq.device_id, "cost": float(acq.cost), "resale_cleared": False}


@router.post("/trade-ins/{acquisition_id}/release-resale")
async def release_trade_in_for_resale(
    acquisition_id: str,
    principal: Principal = Depends(require_permission("TRD", "approve")),
    db: AsyncSession = Depends(get_db),
):
    acq = await db.get(TradeAcquisition, acquisition_id)
    if not acq or acq.merchant_id != principal.merchant_id:
        raise not_found("Trade acquisition")
    acq.data_cleared = True
    acq.release_approved_by = principal.user_id
    acq.status = "RELEASED_FOR_RESALE"
    dev = await db.get(Device, acq.device_id)
    if dev:
        dev.status_code = "AVAILABLE"
        dev.resale_cleared = True
    await db.flush()
    await record_audit(db, principal.merchant_id, principal.outlet_id, principal.login_name, acq.id, "TRADE_IN_RELEASED_RESALE")
    return {"acquisition_id": acq.id, "status": acq.status, "resale_cleared": True}


# --- 6. Repair Handover (Prevent Duplicate Delivery/Charging FR-112) ---

class RepairHandoverRequest(BaseModel):
    recipient_ref: str
    handover_proof: str
    mark_settled: bool = True


@router.post("/repairs/{job_id}/handover")
async def repair_handover(
    job_id: str,
    body: RepairHandoverRequest,
    principal: Principal = Depends(require_permission("REP", "manage")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(RepairJob).where(RepairJob.id == job_id).with_for_update())
    job = res.scalar_one_or_none()
    if not job or job.merchant_id != principal.merchant_id:
        raise not_found("Repair job")
    if job.delivered:
        raise conflict("ERR_ALREADY_DELIVERED", "Repair job has already been handed over to customer (FR-112)")
    if body.mark_settled:
        job.settled = True
    if not job.settled:
        raise conflict("ERR_UNSETTLED_REPAIR", "Settlement required before customer handover (FR-106)")

    job.delivered = True
    job.status = "DELIVERED"
    db.add(JobEvent(
        merchant_id=job.merchant_id, outlet_id=job.outlet_id, job_id=job.id,
        actor_id=principal.user_id, event_code="CUSTOMER_HANDOVER",
        recipient_ref=body.recipient_ref, handover_proof=body.handover_proof,
    ))
    await db.flush()
    await record_audit(db, job.merchant_id, job.outlet_id, principal.login_name, job.id, "REPAIR_HANDOVER")
    return {"job_id": job.id, "job_no": job.job_no, "delivered": True, "status": job.status}


# --- 7. Shift Open & Close Variance (FR-121..126) ---

class ShiftOpenRequest(BaseModel):
    terminal_id: str
    currency: str = "USD"
    opening: float = 0.0


class ShiftCloseRequest(BaseModel):
    counted: float
    disposition_note: str | None = None


@router.post("/shifts/open", status_code=201)
async def open_shift(
    body: ShiftOpenRequest,
    principal: Principal = Depends(require_permission("FIN", "manage")),
    db: AsyncSession = Depends(get_db),
):
    mid = principal.merchant_id
    existing = (
        await db.execute(
            select(Shift).where(
                Shift.merchant_id == mid,
                Shift.terminal_id == body.terminal_id,
                Shift.currency == body.currency.upper(),
                Shift.status == "OPEN",
            )
        )
    ).scalar_one_or_none()
    if existing:
        raise conflict("ERR_SHIFT_ALREADY_OPEN", f"An open {body.currency} shift already exists for this register (FR-121)")

    sh_no = await next_document_number(db, mid, "SHIFT", "SHF")
    sh = Shift(
        merchant_id=mid, outlet_id=principal.outlet_id, shift_no=sh_no,
        terminal_id=body.terminal_id, cashier_id=principal.user_id,
        currency=body.currency.upper(), opening=quantize_money(body.opening),
        status="OPEN", created_by=principal.user_id,
    )
    db.add(sh)
    await db.flush()
    return {"id": sh.id, "shift_no": sh.shift_no, "currency": sh.currency, "opening": float(sh.opening), "status": sh.status}


@router.post("/shifts/{shift_id}/close")
async def close_shift(
    shift_id: str,
    body: ShiftCloseRequest,
    principal: Principal = Depends(require_permission("FIN", "manage")),
    db: AsyncSession = Depends(get_db),
):
    sh = await db.get(Shift, shift_id)
    if not sh or sh.merchant_id != principal.merchant_id:
        raise not_found("Shift")
    if sh.status != "OPEN":
        raise conflict("ERR_SHIFT_NOT_OPEN", "Shift is already closed")

    cash_sum = (
        await db.execute(select(func.coalesce(func.sum(CashEntry.signed_amount), 0)).where(CashEntry.shift_id == sh.id))
    ).scalar_one()
    expected = quantize_money(sh.opening + Decimal(str(cash_sum)))
    counted = quantize_money(body.counted)
    variance = quantize_money(counted - expected)

    sh.status = "PENDING_REVIEW" if variance != Decimal("0.00") else "CLOSED"
    sh.closed_at = datetime.now(timezone.utc)
    cl = ShiftClosing(
        merchant_id=sh.merchant_id, outlet_id=sh.outlet_id, shift_id=sh.id,
        expected=expected, counted=counted, variance=variance,
        disposition_note=body.disposition_note,
        status="PENDING_SUPERVISOR" if variance != Decimal("0.00") else "APPROVED",
    )
    db.add(cl)
    await db.flush()
    await record_audit(db, sh.merchant_id, sh.outlet_id, principal.login_name, sh.id, "SHIFT_CLOSED", before_after={"expected": float(expected), "counted": float(counted), "variance": float(variance)})
    return {
        "shift_id": sh.id,
        "closing_id": cl.id,
        "expected": float(expected),
        "counted": float(counted),
        "variance": float(variance),
        "status": cl.status,
    }
