from datetime import datetime, timedelta, timezone
import secrets
from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import Principal, get_current_principal, load_role_permissions
from app.core.exceptions import api_error, bad_request, unauthorized
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_totp_secret,
    get_totp_uri,
    hash_password,
    hash_token,
    verify_password,
    verify_totp,
)
from app.models.core_models import Merchant, Outlet, User, UserSession
from app.models.retail_models import FxRate
from app.models.service_finance_models import AuditEvent
from app.services.domain_service import record_audit

router = APIRouter(prefix="/auth", tags=["Authentication"])


class LoginRequest(BaseModel):
    login_name: str
    password: str
    totp_code: str | None = None
    outlet_id: str | None = None


class RefreshRequest(BaseModel):
    refresh_token: str


class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str


class TotpVerifyRequest(BaseModel):
    code: str


@router.post("/login")
async def login(body: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)):
    now = datetime.now(timezone.utc)
    res = await db.execute(select(User).where(User.login_name == body.login_name.strip().lower()))
    user = res.scalar_one_or_none()
    if not user:
        raise unauthorized("Invalid username or password")

    if not user.active:
        await record_audit(db, user.merchant_id, user.default_outlet_id, user.login_name, user.id, "LOGIN_BLOCKED_DISABLED")
        raise unauthorized("Account is disabled")

    if user.locked_until and user.locked_until > now:
        raise api_error(423, "ERR_ACCOUNT_LOCKED", "Account temporarily locked due to failed login attempts")

    if not verify_password(body.password, user.password_hash):
        user.failed_attempts += 1
        if user.failed_attempts >= settings.MAX_FAILED_LOGIN_ATTEMPTS:
            user.locked_until = now + timedelta(minutes=settings.LOCKOUT_MINUTES)
        await record_audit(db, user.merchant_id, user.default_outlet_id, user.login_name, user.id, "LOGIN_FAILED")
        await db.flush()
        raise unauthorized("Invalid username or password")

    if user.mfa_enabled:
        if not body.totp_code:
            return {"mfa_required": True, "login_name": user.login_name}
        if not verify_totp(user.totp_secret or "", body.totp_code):
            await record_audit(db, user.merchant_id, user.default_outlet_id, user.login_name, user.id, "MFA_FAILED")
            raise unauthorized("Invalid 2FA verification code")

    user.failed_attempts = 0
    user.locked_until = None

    outlet_id = body.outlet_id or user.default_outlet_id
    family_id = secrets.token_hex(16)
    sess = UserSession(
        user_id=user.id,
        merchant_id=user.merchant_id,
        outlet_id=outlet_id,
        family_id=family_id,
        refresh_token_hash="pending",
        ip_address=request.client.host if request.client else "127.0.0.1",
        user_agent=(request.headers.get("user-agent") or "")[:240],
        revoked=False,
        expires_at=now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )
    db.add(sess)
    await db.flush()

    refresh_token, refresh_hash, refresh_exp = create_refresh_token(user.id, family_id, sess.id)
    sess.refresh_token_hash = refresh_hash
    sess.expires_at = refresh_exp

    access_token = create_access_token(
        subject=user.id,
        merchant_id=user.merchant_id,
        outlet_id=outlet_id,
        role_code=user.role_code,
        session_id=sess.id,
    )
    perms = await load_role_permissions(db, user.role_code)
    await record_audit(db, user.merchant_id, outlet_id, user.login_name, sess.id, "LOGIN_SUCCESS")
    await db.flush()

    return {
        "mfa_required": False,
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "login_name": user.login_name,
            "full_name": user.full_name,
            "email": user.email,
            "role_code": user.role_code,
            "merchant_id": user.merchant_id,
            "outlet_id": outlet_id,
            "mfa_enabled": user.mfa_enabled,
            "permissions": perms,
        },
    }


@router.post("/refresh")
async def refresh_tokens(body: RefreshRequest, db: AsyncSession = Depends(get_db)):
    payload = decode_token(body.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise unauthorized("Invalid refresh token")

    sess_id = payload.get("sid")
    family_id = payload.get("fam")
    sess = await db.get(UserSession, sess_id) if sess_id else None
    if not sess or sess.revoked:
        # Refresh token reuse detected -> revoke entire family
        if family_id:
            fam_rows = (await db.execute(select(UserSession).where(UserSession.family_id == family_id))).scalars().all()
            for r in fam_rows:
                r.revoked = True
            await db.flush()
        raise unauthorized("Session revoked or expired")

    if sess.refresh_token_hash != hash_token(body.refresh_token):
        sess.revoked = True
        await db.flush()
        raise unauthorized("Refresh token mismatch; session revoked")

    user = await db.get(User, sess.user_id)
    if not user or not user.active:
        sess.revoked = True
        await db.flush()
        raise unauthorized("Account disabled")

    new_refresh, new_hash, new_exp = create_refresh_token(user.id, sess.family_id, sess.id)
    sess.refresh_token_hash = new_hash
    sess.expires_at = new_exp
    sess.last_seen_at = datetime.now(timezone.utc)

    access_token = create_access_token(
        subject=user.id,
        merchant_id=user.merchant_id,
        outlet_id=sess.outlet_id or user.default_outlet_id,
        role_code=user.role_code,
        session_id=sess.id,
    )
    return {
        "access_token": access_token,
        "refresh_token": new_refresh,
        "token_type": "bearer",
    }


@router.post("/logout")
async def logout(principal: Principal = Depends(get_current_principal), db: AsyncSession = Depends(get_db)):
    sess = await db.get(UserSession, principal.session_id)
    if sess:
        sess.revoked = True
    await record_audit(db, principal.merchant_id, principal.outlet_id, principal.login_name, principal.session_id, "LOGOUT")
    return {"status": "signed_out"}


@router.get("/me")
async def get_me(principal: Principal = Depends(get_current_principal), db: AsyncSession = Depends(get_db)):
    user = await db.get(User, principal.user_id)
    merchant = await db.get(Merchant, principal.merchant_id)
    outlets = (
        await db.execute(select(Outlet).where(Outlet.merchant_id == principal.merchant_id, Outlet.status == "ACTIVE").order_by(Outlet.code))
    ).scalars().all()
    fx = (
        await db.execute(
            select(FxRate)
            .where(FxRate.merchant_id == principal.merchant_id, FxRate.source_currency == "USD", FxRate.target_currency == "KHR")
            .order_by(FxRate.effective_at.desc())
            .limit(1)
        )
    ).scalar_one_or_none()

    return {
        "user": {
            "id": principal.user_id,
            "login_name": principal.login_name,
            "full_name": principal.full_name,
            "email": user.email if user else None,
            "phone": user.phone if user else None,
            "role_code": principal.role_code,
            "merchant_id": principal.merchant_id,
            "outlet_id": principal.outlet_id,
            "mfa_enabled": principal.mfa_enabled,
            "can_view_cost": principal.can_view_cost,
            "permissions": principal.permissions,
        },
        "merchant": {
            "id": merchant.id,
            "code": merchant.code,
            "name": merchant.name,
            "name_km": merchant.name_km,
            "base_currency": merchant.base_currency,
            "secondary_currency": merchant.secondary_currency,
            "timezone": merchant.timezone,
        } if merchant else None,
        "outlets": [
            {"id": o.id, "code": o.code, "display_name": o.display_name, "display_name_km": o.display_name_km, "base_currency": o.base_currency}
            for o in outlets
        ],
        "fx_usd_khr": float(fx.rate) if fx else settings.DEFAULT_FX_USD_KHR,
    }


@router.post("/password")
async def change_password(
    body: PasswordChangeRequest,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    if len(body.new_password) < 8:
        raise bad_request("ERR_WEAK_PASSWORD", "Password must be at least 8 characters")
    user = await db.get(User, principal.user_id)
    if not user or not verify_password(body.current_password, user.password_hash):
        raise bad_request("ERR_INVALID_PASSWORD", "Current password is incorrect")
    user.password_hash = hash_password(body.new_password)
    await record_audit(db, principal.merchant_id, principal.outlet_id, principal.login_name, user.id, "PASSWORD_CHANGED")
    return {"status": "updated"}


@router.post("/2fa/setup")
async def setup_2fa(principal: Principal = Depends(get_current_principal), db: AsyncSession = Depends(get_db)):
    user = await db.get(User, principal.user_id)
    assert user is not None
    secret = generate_totp_secret()
    user.totp_secret = secret
    await db.flush()
    return {
        "secret": secret,
        "provisioning_uri": get_totp_uri(secret, user.login_name),
    }


@router.post("/2fa/enable")
async def enable_2fa(
    body: TotpVerifyRequest,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    user = await db.get(User, principal.user_id)
    if not user or not user.totp_secret:
        raise bad_request("ERR_2FA_NOT_SETUP", "Call /2fa/setup first")
    if not verify_totp(user.totp_secret, body.code):
        raise bad_request("ERR_INVALID_TOTP", "Invalid authenticator code")
    user.mfa_enabled = True
    await record_audit(db, principal.merchant_id, principal.outlet_id, principal.login_name, user.id, "MFA_ENABLED")
    return {"mfa_enabled": True}


@router.post("/2fa/disable")
async def disable_2fa(
    body: TotpVerifyRequest,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    user = await db.get(User, principal.user_id)
    if not user or not user.mfa_enabled:
        return {"mfa_enabled": False}
    if not verify_totp(user.totp_secret or "", body.code):
        raise bad_request("ERR_INVALID_TOTP", "Invalid authenticator code")
    user.mfa_enabled = False
    user.totp_secret = None
    await record_audit(db, principal.merchant_id, principal.outlet_id, principal.login_name, user.id, "MFA_DISABLED")
    return {"mfa_enabled": False}


@router.get("/sessions")
async def list_sessions(principal: Principal = Depends(get_current_principal), db: AsyncSession = Depends(get_db)):
    rows = (
        await db.execute(
            select(UserSession)
            .where(UserSession.user_id == principal.user_id)
            .order_by(UserSession.created_at.desc())
            .limit(30)
        )
    ).scalars().all()
    return {
        "items": [
            {
                "id": s.id,
                "ip_address": s.ip_address,
                "user_agent": s.user_agent,
                "revoked": s.revoked,
                "is_current": s.id == principal.session_id,
                "created_at": s.created_at.isoformat(),
                "last_seen_at": s.last_seen_at.isoformat(),
                "expires_at": s.expires_at.isoformat(),
            }
            for s in rows
        ]
    }


@router.delete("/sessions/{session_id}")
async def revoke_session(
    session_id: str,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    sess = await db.get(UserSession, session_id)
    if sess and sess.user_id == principal.user_id:
        sess.revoked = True
        await record_audit(db, principal.merchant_id, principal.outlet_id, principal.login_name, session_id, "SESSION_REVOKED")
    return {"status": "revoked"}


@router.get("/login-history")
async def login_history(principal: Principal = Depends(get_current_principal), db: AsyncSession = Depends(get_db)):
    rows = (
        await db.execute(
            select(AuditEvent)
            .where(
                AuditEvent.merchant_id == principal.merchant_id,
                AuditEvent.actor_ref == principal.login_name,
                AuditEvent.event_type.in_(["LOGIN_SUCCESS", "LOGIN_FAILED", "LOGOUT", "MFA_ENABLED", "MFA_DISABLED", "PASSWORD_CHANGED"]),
            )
            .order_by(AuditEvent.occurred_at.desc())
            .limit(50)
        )
    ).scalars().all()
    return {
        "items": [
            {
                "id": e.id,
                "event_type": e.event_type,
                "occurred_at": e.occurred_at.isoformat(),
                "source_ref": e.source_ref,
                "reason": e.reason,
            }
            for e in rows
        ]
    }
