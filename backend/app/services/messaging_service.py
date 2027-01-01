"""
Unified Outbound & Webhook Messaging Service (INT-05 / FR-073 / FR-074 / SEC-22):
- Telegram Bot API
- Facebook Messenger Platform (Send API + Webhook Verification & HMAC-SHA256)
- SMTP Email
- HTTP SMS Gateway
Always rechecks customer consent at send time when customer_id is supplied.
"""

from email.message import EmailMessage
import hashlib
import hmac
import smtplib
from typing import Any
import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.retail_models import Consent


async def check_customer_consent(
    db: AsyncSession,
    merchant_id: str,
    customer_id: str | None,
    purpose: str = "SERVICE_UPDATES",
) -> tuple[bool, str]:
    """FR-073 / FR-074 / SEC-22: Recheck current consent at send time; keep SERVICE_UPDATES separate from MARKETING."""
    if not customer_id:
        return True, "NO_CUSTOMER_SCOPED"
    stmt = (
        select(Consent)
        .where(
            Consent.merchant_id == merchant_id,
            Consent.customer_id == customer_id,
            Consent.purpose == purpose.upper(),
        )
        .order_by(Consent.changed_at.desc())
        .limit(1)
    )
    row = (await db.execute(stmt)).scalar_one_or_none()
    if row and not row.allowed:
        return False, f"Customer withdrew {purpose.upper()} consent"
    return True, "ALLOWED"


async def send_telegram(message: str, chat_id: str | None = None) -> dict[str, Any]:
    target_chat = chat_id or settings.TELEGRAM_CHAT_ID
    if not settings.TELEGRAM_BOT_TOKEN or not target_chat:
        return {"channel": "TELEGRAM", "status": "SANDBOX_LOGGED", "recipient": target_chat or "unconfigured", "detail": "Set TELEGRAM_BOT_TOKEN & TELEGRAM_CHAT_ID for live delivery"}
    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    async with httpx.AsyncClient(timeout=10.0) as client:
        r = await client.post(url, json={"chat_id": target_chat, "text": message})
        return {"channel": "TELEGRAM", "status": "SENT" if r.status_code == 200 else "FAILED", "http_status": r.status_code, "recipient": target_chat}


async def send_messenger(recipient_psid: str, message: str) -> dict[str, Any]:
    if not settings.MESSENGER_PAGE_ACCESS_TOKEN or not recipient_psid:
        return {"channel": "MESSENGER", "status": "SANDBOX_LOGGED", "recipient": recipient_psid or "unconfigured", "detail": "Set MESSENGER_PAGE_ACCESS_TOKEN for live Meta Graph API delivery"}
    url = f"https://graph.facebook.com/v20.0/me/messages?access_token={settings.MESSENGER_PAGE_ACCESS_TOKEN}"
    async with httpx.AsyncClient(timeout=10.0) as client:
        r = await client.post(url, json={"recipient": {"id": recipient_psid}, "message": {"text": message}})
        return {"channel": "MESSENGER", "status": "SENT" if r.status_code == 200 else "FAILED", "http_status": r.status_code, "recipient": recipient_psid}


def send_email(to_email: str, subject: str, body: str) -> dict[str, Any]:
    if not settings.SMTP_HOST or not to_email:
        return {"channel": "EMAIL", "status": "SANDBOX_LOGGED", "recipient": to_email or "unconfigured", "subject": subject, "detail": "Set SMTP_HOST/SMTP_USER/SMTP_PASSWORD for live SMTP delivery"}
    msg = EmailMessage()
    msg["From"] = settings.SMTP_FROM
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body)
    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as server:
        if settings.SMTP_USE_TLS:
            server.starttls()
        if settings.SMTP_USER and settings.SMTP_PASSWORD:
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.send_message(msg)
    return {"channel": "EMAIL", "status": "SENT", "recipient": to_email, "subject": subject}


async def send_sms(phone: str, message: str) -> dict[str, Any]:
    if not settings.SMS_API_URL or not phone:
        return {"channel": "SMS", "status": "SANDBOX_LOGGED", "recipient": phone or "unconfigured", "sender": settings.SMS_SENDER_ID, "detail": "Set SMS_API_URL & SMS_API_KEY for live SMS gateway delivery"}
    headers = {"Authorization": f"Bearer {settings.SMS_API_KEY}"} if settings.SMS_API_KEY else {}
    async with httpx.AsyncClient(timeout=10.0) as client:
        r = await client.post(
            settings.SMS_API_URL,
            json={"sender": settings.SMS_SENDER_ID, "to": phone, "message": message},
            headers=headers,
        )
        return {"channel": "SMS", "status": "SENT" if 200 <= r.status_code < 300 else "FAILED", "http_status": r.status_code, "recipient": phone}


def verify_messenger_signature(raw_body: bytes, signature_header: str | None) -> bool:
    """Verify Meta X-Hub-Signature-256: sha256=<hex>."""
    if not signature_header or not signature_header.startswith("sha256="):
        return False
    provided = signature_header.split("=", 1)[1].strip()
    expected = hmac.new(
        settings.MESSENGER_APP_SECRET.encode("utf-8"),
        raw_body,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(provided, expected)


def integration_statuses() -> dict[str, dict[str, Any]]:
    return {
        "TELEGRAM": {
            "status": "CONFIGURED" if (settings.TELEGRAM_BOT_TOKEN and settings.TELEGRAM_CHAT_ID) else "SANDBOX",
            "webhook_url": "/api/v1/integrations/telegram/webhook",
        },
        "MESSENGER": {
            "status": "CONFIGURED" if settings.MESSENGER_PAGE_ACCESS_TOKEN else "SANDBOX",
            "webhook_url": "/api/v1/integrations/messenger/webhook",
        },
        "SMTP_EMAIL": {
            "status": "CONFIGURED" if settings.SMTP_HOST else "SANDBOX",
            "from_address": settings.SMTP_FROM,
        },
        "SMS_GATEWAY": {
            "status": "CONFIGURED" if settings.SMS_API_URL else "SANDBOX",
            "sender_id": settings.SMS_SENDER_ID,
        },
        "KHQR": {
            "status": settings.BAKONG_MODE,
            "webhook_url": "/api/v1/payments/khqr/webhook",
        },
    }
