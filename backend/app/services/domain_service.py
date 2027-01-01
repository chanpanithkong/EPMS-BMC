from datetime import date, datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import json
from typing import Any
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import bad_request, conflict
from app.models.core_models import DocumentSequence, IdempotencyRecord
from app.models.service_finance_models import AuditEvent, JournalEntry


def quantize_money(val: Decimal | float | int | str) -> Decimal:
    return Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


async def next_document_number(
    db: AsyncSession,
    merchant_id: str,
    doc_type: str,
    prefix: str,
) -> str:
    """Concurrency-safe sequential document numbering with SELECT ... FOR UPDATE."""
    year = datetime.now(timezone.utc).year
    stmt = (
        select(DocumentSequence)
        .where(
            DocumentSequence.merchant_id == merchant_id,
            DocumentSequence.doc_type == doc_type,
            DocumentSequence.year == year,
        )
        .with_for_update()
    )
    res = await db.execute(stmt)
    seq = res.scalar_one_or_none()
    if not seq:
        seq = DocumentSequence(
            merchant_id=merchant_id,
            doc_type=doc_type,
            year=year,
            last_number=0,
        )
        db.add(seq)
        await db.flush()
    seq.last_number += 1
    await db.flush()
    return f"{prefix}-{year}-{seq.last_number:04d}"


async def record_audit(
    db: AsyncSession,
    merchant_id: str,
    outlet_id: str | None,
    actor_ref: str,
    source_ref: str,
    event_type: str,
    reason: str | None = None,
    before_after: dict[str, Any] | None = None,
) -> AuditEvent:
    """Append-only immutable audit event (SEC-29 / FR-131)."""
    ev = AuditEvent(
        merchant_id=merchant_id,
        outlet_id=outlet_id,
        actor_ref=actor_ref,
        source_ref=source_ref,
        event_type=event_type,
        reason=reason,
        before_after=before_after or {},
    )
    db.add(ev)
    await db.flush()
    return ev


def allocate_proportional_discount(
    line_gross_amounts: list[Decimal],
    total_discount: Decimal,
) -> list[Decimal]:
    """
    SRS Section 8.2 / BR-PRC-02:
    Allocate discount across eligible lines proportionally to gross price,
    assigning any minor-unit residual to the final eligible line in stable order.
    Example: [400, 20] with discount 21 -> [20.00, 1.00] -> nets [380.00, 19.00].
    """
    if not line_gross_amounts or total_discount <= Decimal("0"):
        return [Decimal("0.00") for _ in line_gross_amounts]
    total_gross = sum(line_gross_amounts, Decimal("0.00"))
    if total_gross <= Decimal("0"):
        return [Decimal("0.00") for _ in line_gross_amounts]
    capped_discount = min(quantize_money(total_discount), total_gross)
    allocations: list[Decimal] = []
    running = Decimal("0.00")
    for idx, amt in enumerate(line_gross_amounts):
        if idx == len(line_gross_amounts) - 1:
            alloc = quantize_money(capped_discount - running)
        else:
            alloc = quantize_money((amt / total_gross) * capped_discount)
            running += alloc
        allocations.append(alloc)
    return allocations


def calculate_moving_average(
    existing_qty: int,
    existing_avg: Decimal,
    added_qty: int,
    added_unit_cost: Decimal,
) -> Decimal:
    """
    SRS FR-043 / Section 8.2:
    For 10 cables at $2 followed by 10 at $3 -> $50 / 20 = $2.5000.
    """
    total_qty = existing_qty + added_qty
    if total_qty <= 0:
        return Decimal("0.0000")
    total_val = (Decimal(existing_qty) * existing_avg) + (Decimal(added_qty) * added_unit_cost)
    return (total_val / Decimal(total_qty)).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def hash_request_payload(payload: dict[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


async def check_idempotency(
    db: AsyncSession,
    merchant_id: str,
    operation_key: str | None,
    payload: dict[str, Any],
) -> dict[str, Any] | None:
    """
    SRS FR-062 / SEC-15:
    Return prior response if operation_key matches exact payload hash;
    reject with 409 CONFLICT if operation_key is reused with a changed payload.
    """
    if not operation_key:
        return None
    req_hash = hash_request_payload(payload)
    stmt = select(IdempotencyRecord).where(
        IdempotencyRecord.merchant_id == merchant_id,
        IdempotencyRecord.operation_key == operation_key,
    )
    res = await db.execute(stmt)
    existing = res.scalar_one_or_none()
    if not existing:
        return None
    if existing.request_hash != req_hash:
        raise conflict(
            "ERR_IDEMPOTENCY_CONFLICT",
            "Operation key already used with a different payload",
            {"operation_key": operation_key},
        )
    return existing.response_body


async def store_idempotency(
    db: AsyncSession,
    merchant_id: str,
    operation_key: str | None,
    payload: dict[str, Any],
    resource_type: str,
    resource_id: str,
    response_body: dict[str, Any],
) -> None:
    if not operation_key:
        return
    rec = IdempotencyRecord(
        merchant_id=merchant_id,
        operation_key=operation_key,
        request_hash=hash_request_payload(payload),
        resource_type=resource_type,
        resource_id=resource_id,
        response_body=response_body,
    )
    db.add(rec)
    await db.flush()


async def post_balanced_journal(
    db: AsyncSession,
    merchant_id: str,
    outlet_id: str | None,
    source_ref: str,
    lines: list[tuple[str, str, Decimal, Decimal]],
    currency: str = "USD",
    actor_id: str | None = None,
    posting_date: date | None = None,
) -> list[JournalEntry]:
    """SRS FR-127 / INT-06: Enforce strict debit == credit equality per event & currency."""
    total_dr = sum((quantize_money(dr) for _, _, dr, _ in lines), Decimal("0.00"))
    total_cr = sum((quantize_money(cr) for _, _, _, cr in lines), Decimal("0.00"))
    if total_dr != total_cr:
        raise bad_request(
            "ERR_UNBALANCED_JOURNAL",
            f"Journal out of balance: debit {total_dr} != credit {total_cr}",
        )
    pdate = posting_date or datetime.now(timezone.utc).date()
    created: list[JournalEntry] = []
    for acct_code, acct_name, dr, cr in lines:
        je = JournalEntry(
            merchant_id=merchant_id,
            outlet_id=outlet_id,
            source_ref=source_ref,
            account_code=acct_code,
            account_name=acct_name,
            debit=quantize_money(dr),
            credit=quantize_money(cr),
            currency=currency,
            posting_date=pdate,
            status="POSTED",
            created_by=actor_id,
            updated_by=actor_id,
        )
        db.add(je)
        created.append(je)
    await db.flush()
    return created


def is_warranty_eligible(starts_on: date, ends_before: date, check_date: date) -> bool:
    """SRS FR-082 / BR-WAR-02: Inclusive start, exclusive end [starts_on, ends_before)."""
    return starts_on <= check_date < ends_before
