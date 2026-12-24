from dataclasses import dataclass
from typing import Literal

from fastapi import Header, HTTPException, Request

from app.config import get_settings


Role = Literal["admin", "operator", "viewer"]


@dataclass(frozen=True)
class AccessContext:
    tenant_id: str
    role: Role
    principal_id: str


def _parse_role(value: str | None) -> Role:
    if value not in {"admin", "operator", "viewer"}:
        raise HTTPException(status_code=401, detail="Invalid or missing role")
    return value


def get_access(
    request: Request,
    x_tenant_id: str | None = Header(default=None),
    x_role: str | None = Header(default=None),
    x_user_id: str | None = Header(default=None),
) -> AccessContext:
    settings = get_settings()
    if not settings.local_auth:
        authorization = request.headers.get("authorization", "")
        if not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Unauthenticated")
        parts = authorization.removeprefix("Bearer ").split(":")
        if len(parts) != 3:
            raise HTTPException(status_code=401, detail="Invalid bearer identity")
        tenant_id, role, principal_id = parts
    else:
        tenant_id = x_tenant_id
        role = x_role
        principal_id = x_user_id or "local-user"

    if not tenant_id:
        raise HTTPException(status_code=401, detail="Missing tenant")
    return AccessContext(tenant_id=tenant_id, role=_parse_role(role), principal_id=principal_id)


def require_admin(context: AccessContext) -> None:
    if context.role != "admin":
        raise HTTPException(status_code=403, detail="Admin role required")


def require_review_role(context: AccessContext) -> None:
    if context.role not in {"admin", "operator"}:
        raise HTTPException(status_code=403, detail="Finding review requires Admin or Operator role")
