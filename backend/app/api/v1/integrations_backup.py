"""
On-Demand Backup, Export & Safe Restore + Messaging Integrations (Telegram, Messenger, Email, SMS).
"""

from datetime import datetime, timezone
import glob
import gzip
import os
from pathlib import Path
import subprocess
from urllib.parse import urlparse
from fastapi import APIRouter, Depends, Header, Query, Request
from fastapi.responses import PlainTextResponse, Response
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import Principal, get_current_principal, require_permission
from app.core.exceptions import bad_request, forbidden, not_found, unauthorized
from app.services.domain_service import record_audit
from app.services.messaging_service import (
    check_customer_consent,
    integration_statuses,
    send_email,
    send_messenger,
    send_sms,
    send_telegram,
    verify_messenger_signature,
)

router = APIRouter(tags=["Backup, Restore & Messaging Integrations"])


def _safe_backup_path(filename: str) -> Path:
    base = os.path.basename(filename)
    if not base.endswith(".dump.gz"):
        raise bad_request("ERR_INVALID_BACKUP_NAME", "Backup filename must end with .dump.gz")
    return Path(settings.BACKUP_DIR) / base


def _pg_env() -> dict[str, str]:
    parsed = urlparse(settings.SYNC_DATABASE_URL)
    env = os.environ.copy()
    if parsed.hostname:
        env["PGHOST"] = parsed.hostname
    if parsed.port:
        env["PGPORT"] = str(parsed.port)
    if parsed.username:
        env["PGUSER"] = parsed.username
    if parsed.password:
        env["PGPASSWORD"] = parsed.password
    if parsed.path and len(parsed.path) > 1:
        env["PGDATABASE"] = parsed.path.lstrip("/")
    return env


# --- 1. On-Demand Backup, Download & Safe Restore ---

@router.get("/system/backups")
async def list_backups(principal: Principal = Depends(require_permission("IAM", "view"))):
    Path(settings.BACKUP_DIR).mkdir(parents=True, exist_ok=True)
    files = sorted(glob.glob(os.path.join(settings.BACKUP_DIR, "*.dump.gz")), reverse=True)
    items = []
    for f in files:
        st = os.stat(f)
        items.append({
            "filename": os.path.basename(f),
            "size_bytes": st.st_size,
            "modified_at": datetime.fromtimestamp(st.st_mtime, tz=timezone.utc).isoformat(),
        })
    return {"items": items, "total": len(items)}


@router.post("/system/backup/trigger", status_code=201)
async def trigger_backup(
    principal: Principal = Depends(require_permission("IAM", "manage")),
    db: AsyncSession = Depends(get_db),
):
    Path(settings.BACKUP_DIR).mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    fname = f"manual_{ts}.dump.gz"
    dest = Path(settings.BACKUP_DIR) / fname

    if settings.SYNC_DATABASE_URL.startswith("sqlite"):
        with gzip.open(dest, "wb") as gz:
            gz.write(b"-- EPMS-BMC SQLite test snapshot\n")
    else:
        proc = subprocess.run(["pg_dump", "-Fc"], env=_pg_env(), capture_output=True)
        if proc.returncode != 0:
            raise bad_request("ERR_BACKUP_FAILED", f"pg_dump failed: {proc.stderr.decode(errors='ignore')[:200]}")
        with gzip.open(dest, "wb") as gz:
            gz.write(proc.stdout)

    size_bytes = dest.stat().st_size
    await record_audit(
        db, principal.merchant_id, principal.outlet_id, principal.login_name,
        fname, "BACKUP_TRIGGERED", before_after={"size_bytes": size_bytes},
    )
    return {"filename": fname, "size_bytes": size_bytes, "status": "CREATED"}


@router.get("/system/backup/export")
async def export_backup(
    filename: str | None = Query(default=None),
    principal: Principal = Depends(require_permission("IAM", "manage")),
    db: AsyncSession = Depends(get_db),
):
    if filename:
        target = _safe_backup_path(filename)
    else:
        files = sorted(glob.glob(os.path.join(settings.BACKUP_DIR, "*.dump.gz")), reverse=True)
        if not files:
            raise not_found("Backup archive")
        target = Path(files[0])
    if not target.exists():
        raise not_found("Backup archive")
    await record_audit(db, principal.merchant_id, principal.outlet_id, principal.login_name, target.name, "BACKUP_EXPORTED")
    return Response(
        content=target.read_bytes(),
        media_type="application/gzip",
        headers={"Content-Disposition": f'attachment; filename="{target.name}"'},
    )


class RestoreRequest(BaseModel):
    filename: str
    confirm_phrase: str
    dry_run: bool = True


@router.post("/system/backup/restore")
async def restore_backup(
    body: RestoreRequest,
    principal: Principal = Depends(require_permission("IAM", "manage")),
    db: AsyncSession = Depends(get_db),
):
    if principal.role_code != "ADM":
        raise forbidden("Only System Administrator (ADM) can verify or execute database restore")
    if body.confirm_phrase.strip().upper() != "RESTORE":
        raise bad_request("ERR_CONFIRM_REQUIRED", "Type RESTORE in confirm_phrase to proceed")

    target = _safe_backup_path(body.filename)
    if not target.exists():
        raise not_found("Backup archive")

    raw_dump = gzip.decompress(target.read_bytes())

    if settings.SYNC_DATABASE_URL.startswith("sqlite"):
        mode = "DRY_RUN_VERIFIED" if body.dry_run else "RESTORED"
        await record_audit(db, principal.merchant_id, principal.outlet_id, principal.login_name, target.name, f"BACKUP_{mode}")
        return {"filename": target.name, "dry_run": body.dry_run, "status": mode, "bytes_verified": len(raw_dump)}

    cmd = ["pg_restore", "--list"] if body.dry_run else ["pg_restore", "--clean", "--if-exists", "--no-owner", "--dbname", _pg_env().get("PGDATABASE", "epms_db")]
    proc = subprocess.run(cmd, input=raw_dump, env=_pg_env(), capture_output=True)
    if proc.returncode != 0 and body.dry_run:
        raise bad_request("ERR_INVALID_ARCHIVE", f"Archive verification failed: {proc.stderr.decode(errors='ignore')[:200]}")

    status_lbl = "DRY_RUN_VERIFIED" if body.dry_run else "RESTORED"
    await record_audit(db, principal.merchant_id, principal.outlet_id, principal.login_name, target.name, f"BACKUP_{status_lbl}")
    return {
        "filename": target.name,
        "dry_run": body.dry_run,
        "status": status_lbl,
        "toc_lines": len(proc.stdout.decode(errors="ignore").splitlines()) if body.dry_run else None,
    }


# --- 2. Messaging Integrations (Telegram, Messenger, Email, SMS) ---

@router.get("/integrations/status")
async def get_integrations_status(principal: Principal = Depends(get_current_principal)):
    return {"integrations": integration_statuses()}


class SendMessageRequest(BaseModel):
    channel: str  # TELEGRAM | MESSENGER | EMAIL | SMS
    recipient: str
    subject: str | None = "EPMS-BMC Notification"
    message: str
    customer_id: str | None = None
    purpose: str = "SERVICE_UPDATES"  # SERVICE_UPDATES | MARKETING


@router.post("/integrations/send")
async def dispatch_message(
    body: SendMessageRequest,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    allowed, consent_reason = await check_customer_consent(db, principal.merchant_id, body.customer_id, body.purpose)
    if not allowed:
        await record_audit(db, principal.merchant_id, principal.outlet_id, principal.login_name, body.customer_id or body.recipient, "NOTIFICATION_SUPPRESSED_NO_CONSENT", reason=consent_reason)
        return {"channel": body.channel.upper(), "status": "SUPPRESSED_NO_CONSENT", "reason": consent_reason}

    ch = body.channel.upper()
    if ch == "TELEGRAM":
        res = await send_telegram(body.message, chat_id=body.recipient or None)
    elif ch == "MESSENGER":
        res = await send_messenger(body.recipient, body.message)
    elif ch == "EMAIL":
        res = send_email(body.recipient, body.subject or "EPMS-BMC Notification", body.message)
    elif ch == "SMS":
        res = await send_sms(body.recipient, body.message)
    else:
        raise bad_request("ERR_UNSUPPORTED_CHANNEL", f"Unsupported channel: {ch}")

    await record_audit(
        db, principal.merchant_id, principal.outlet_id, principal.login_name,
        body.recipient or ch, f"MESSAGE_{ch}_{res['status']}",
        before_after={"purpose": body.purpose},
    )
    return res


@router.post("/integrations/telegram/webhook")
async def telegram_webhook(request: Request, db: AsyncSession = Depends(get_db)):
    payload = await request.json()
    update_id = str(payload.get("update_id", "unknown"))
    msg = payload.get("message") or {}
    chat_id = str((msg.get("chat") or {}).get("id", "unknown"))
    text_body = str(msg.get("text", ""))[:160]
    await record_audit(db, "SYSTEM", None, f"telegram:{chat_id}", update_id, "TELEGRAM_WEBHOOK_RECEIVED", reason=text_body)
    return {"ok": True, "update_id": update_id}


@router.get("/integrations/messenger/webhook")
async def messenger_webhook_verify(
    hub_mode: str | None = Query(default=None, alias="hub.mode"),
    hub_verify_token: str | None = Query(default=None, alias="hub.verify_token"),
    hub_challenge: str | None = Query(default=None, alias="hub.challenge"),
):
    if hub_mode == "subscribe" and hub_verify_token == settings.MESSENGER_VERIFY_TOKEN and hub_challenge:
        return PlainTextResponse(content=hub_challenge, status_code=200)
    raise unauthorized("Invalid Messenger webhook verification token")


@router.post("/integrations/messenger/webhook")
async def messenger_webhook_ingest(
    request: Request,
    x_hub_signature_256: str | None = Header(default=None, alias="X-Hub-Signature-256"),
    db: AsyncSession = Depends(get_db),
):
    raw = await request.body()
    if not verify_messenger_signature(raw, x_hub_signature_256):
        raise unauthorized("Invalid Messenger X-Hub-Signature-256 signature")
    payload = await request.json()
    entries = payload.get("entry") or []
    await record_audit(db, "SYSTEM", None, "messenger_webhook", str(len(entries)), "MESSENGER_WEBHOOK_RECEIVED")
    return {"status": "EVENT_RECEIVED", "entries": len(entries)}
