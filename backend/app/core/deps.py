from dataclasses import dataclass
from typing import Callable
from fastapi import Depends, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db, set_rls_context
from app.core.exceptions import forbidden, unauthorized
from app.core.rbac import COST_AUTHORIZED_ROLES, DEFAULT_RBAC_MATRIX, FULL_ID_AUTHORIZED_ROLES
from app.core.security import decode_token
from app.models.core_models import RolePermission, User, UserSession

bearer_scheme = HTTPBearer(auto_error=False)


@dataclass
class Principal:
    user_id: str
    login_name: str
    full_name: str
    merchant_id: str
    outlet_id: str | None
    role_code: str
    session_id: str
    mfa_enabled: bool
    permissions: dict[str, dict[str, bool]]

    def can(self, module: str, action: str) -> bool:
        if self.role_code == "ADM":
            return True
        mod_perms = self.permissions.get(module.upper(), {})
        if mod_perms.get(action, False):
            return True
        if action in ("create", "update", "approve", "cancel", "export") and mod_perms.get("manage", False):
            return True
        return False

    @property
    def can_view_cost(self) -> bool:
        return self.role_code in COST_AUTHORIZED_ROLES

    @property
    def can_view_full_identifiers(self) -> bool:
        return self.role_code in FULL_ID_AUTHORIZED_ROLES


async def load_role_permissions(db: AsyncSession, role_code: str) -> dict[str, dict[str, bool]]:
    res = await db.execute(select(RolePermission).where(RolePermission.role_code == role_code))
    rows = res.scalars().all()
    if not rows:
        return DEFAULT_RBAC_MATRIX.get(role_code, {})
    out: dict[str, dict[str, bool]] = {}
    for row in rows:
        out[row.module_code] = {
            "view": row.can_view,
            "create": row.can_create,
            "update": row.can_update,
            "delete": row.can_delete,
            "approve": row.can_approve,
            "cancel": row.can_cancel,
            "export": row.can_export,
            "manage": row.can_manage,
        }
    return out


async def get_current_principal(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    x_outlet_id: str | None = Header(default=None, alias="X-Outlet-Id"),
    db: AsyncSession = Depends(get_db),
) -> Principal:
    if not credentials or not credentials.credentials:
        raise unauthorized("Missing bearer token")

    payload = decode_token(credentials.credentials)
    if not payload or payload.get("type") != "access":
        raise unauthorized("Invalid or expired access token")

    user_id = payload.get("sub")
    session_id = payload.get("sid")
    if not user_id or not session_id:
        raise unauthorized("Malformed access token")

    user = await db.get(User, user_id)
    if not user or not user.active:
        raise unauthorized("Account disabled or not found")

    sess = await db.get(UserSession, session_id)
    if not sess or sess.revoked:
        raise unauthorized("Session has been revoked")

    effective_outlet = x_outlet_id or payload.get("oid") or user.default_outlet_id
    await set_rls_context(db, user.merchant_id, effective_outlet)

    perms = await load_role_permissions(db, user.role_code)
    return Principal(
        user_id=user.id,
        login_name=user.login_name,
        full_name=user.full_name,
        merchant_id=user.merchant_id,
        outlet_id=effective_outlet,
        role_code=user.role_code,
        session_id=session_id,
        mfa_enabled=user.mfa_enabled,
        permissions=perms,
    )


def require_permission(module: str, action: str = "view") -> Callable:
    async def _checker(principal: Principal = Depends(get_current_principal)) -> Principal:
        if not principal.can(module, action):
            raise forbidden(f"Missing permission {module}:{action}")
        return principal

    return _checker
