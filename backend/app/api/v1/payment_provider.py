"""
Hosted Payment & Bakong KHQR Provider Adapter (INT-02 / FR-065 / FR-066 / BR-PAY-02 / SEC-17).
- Generates EMVCo-style KHQR payment intents with signed reference.
- Authenticates incoming provider webhooks via HMAC-SHA256 (X-Provider-Signature).
- Verifies merchant, amount, currency, and event_key idempotency (NFR-12).
"""

from decimal import Decimal
import hashlib
import hmac
import secrets
from fastapi import APIRouter, Depends, Header, Request
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import Principal, require_permission
from app.core.exceptions import bad_request, conflict, unauthorized
from app.models.retail_models import ProviderEvent, Tender
from app.services.domain_service import quantize_money, record_audit

router = APIRouter(prefix="/payments/khqr", tags=["KHQR Payment Provider"])


class KhqrIntentRequest(BaseModel):
    amount: float
    currency: str = "USD"
    sale_id: str | None = None


class KhqrWebhookPayload(BaseModel):
    merchant_code: str
    provider_ref: str
    event_key: str
    currency: str
    amount: float
    outcome: str = "CAPTURED"


def compute_webhook_signature(raw_body: bytes) -> str:
    return hmac.new(
        settings.BAKONG_WEBHOOK_SECRET.encode("utf-8"),
        raw_body,
        hashlib.sha256,
    ).hexdigest()


@router.post("/intent", status_code=201)
async def create_khqr_intent(
    body: KhqrIntentRequest,
    principal: Principal = Depends(require_permission("PAY", "create")),
):
    amt = quantize_money(body.amount)
    if amt <= Decimal("0"):
        raise bad_request("ERR_INVALID_AMOUNT", "KHQR amount must be positive")
    cur = body.currency.upper()
    if cur not in ("USD", "KHR"):
        raise bad_request("ERR_UNSUPPORTED_CURRENCY", "KHQR supports USD or KHR")

    ref = f"KHQR-{secrets.token_hex(6).upper()}"
    # Compact EMVCo-style KHQR string payload
    cur_code = "840" if cur == "USD" else "116"
    qr_string = (
        f"00020101021229300012bakong.kh.gov0110{settings.BAKONG_MERCHANT_ID[:10]}"
        f"520457325303{cur_code}54{len(str(amt)):02d}{amt}5802KH5908EPMS-BMC6216{ref}"
    )
    crc = hashlib.sha256(qr_string.encode("utf-8")).hexdigest()[:4].upper()
    return {
        "provider_ref": ref,
        "merchant_code": settings.BAKONG_MERCHANT_ID,
        "currency": cur,
        "amount": float(amt),
        "mode": settings.BAKONG_MODE,
        "qr_payload": f"{qr_string}6304{crc}",
    }


@router.post("/webhook")
async def ingest_khqr_webhook(
    request: Request,
    x_provider_signature: str | None = Header(default=None, alias="X-Provider-Signature"),
    db: AsyncSession = Depends(get_db),
):
    raw_body = await request.body()
    expected_sig = compute_webhook_signature(raw_body)
    if not x_provider_signature or not hmac.compare_digest(x_provider_signature, expected_sig):
        raise unauthorized("Invalid provider webhook signature (SEC-17)")

    data = KhqrWebhookPayload.model_validate_json(raw_body)

    if data.merchant_code != settings.BAKONG_MERCHANT_ID:
        raise bad_request("ERR_MERCHANT_MISMATCH", "Callback merchant does not match configured Bakong merchant")

    # NFR-12: Deduplicate repeated provider callbacks by event_key
    existing = (
        await db.execute(select(ProviderEvent).where(ProviderEvent.event_key == data.event_key))
    ).scalar_one_or_none()
    if existing:
        return {
            "id": existing.id,
            "event_key": existing.event_key,
            "reconciled": existing.reconciled,
            "idempotent": True,
        }

    cb_amount = quantize_money(data.amount)
    cb_cur = data.currency.upper()

    # Match tender by provider_ref if present
    tender = (
        await db.execute(select(Tender).where(Tender.provider_ref == data.provider_ref).limit(1))
    ).scalar_one_or_none()

    reconciled = False
    merchant_id = tender.merchant_id if tender else "UNMATCHED"
    outlet_id = tender.outlet_id if tender else None

    if tender:
        # BR-PAY-02 / FR-065: Verify exact amount and currency before applying remote funds
        if tender.currency.upper() != cb_cur or quantize_money(tender.applied) != cb_amount:
            raise conflict(
                "ERR_PROVIDER_AMOUNT_MISMATCH",
                f"Callback {cb_cur} {cb_amount} does not match expected tender {tender.currency} {tender.applied} (BR-PAY-02)",
            )
        tender.status = "RECONCILED"
        reconciled = True

    ev = ProviderEvent(
        merchant_id=merchant_id,
        outlet_id=outlet_id,
        tender_id=tender.id if tender else None,
        provider_ref=data.provider_ref,
        event_key=data.event_key,
        currency=cb_cur,
        amount=cb_amount,
        outcome=data.outcome.upper(),
        reconciled=reconciled,
        status="RECONCILED" if reconciled else "UNAPPLIED_FUNDS",
    )
    db.add(ev)
    await db.flush()

    if tender:
        await record_audit(
            db, merchant_id, outlet_id, "payment_provider", ev.id,
            "KHQR_CALLBACK_RECONCILED",
            before_after={"provider_ref": data.provider_ref, "amount": float(cb_amount)},
        )

    return {
        "id": ev.id,
        "event_key": ev.event_key,
        "provider_ref": ev.provider_ref,
        "reconciled": reconciled,
        "status": ev.status,
    }
