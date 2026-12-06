"""Socle API Gateway FastAPI Zero-Trust Multi-Tenant (CLIA-12)."""

from __future__ import annotations

import os
from typing import Any

import jwt
from fastapi import Depends, FastAPI, Header, HTTPException, status

from .auth import TenantAuthError, TenantContext, assert_tenant_match, extract_tenant_context

app = FastAPI(
    title="CLIA Multi-Tenant AI & FinOps Gateway",
    version="0.1.0-sprint1",
)

OIDC_PUBLIC_KEY = os.getenv("OIDC_PUBLIC_KEY", "")
OIDC_AUDIENCE = os.getenv("OIDC_AUDIENCE", "clia-api")
OIDC_ALGORITHM = os.getenv("OIDC_ALGORITHM", "RS256")


def get_tenant_context(authorization: str | None = Header(default=None)) -> TenantContext:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="En-tete Authorization Bearer JWT manquant.",
        )

    token = authorization.removeprefix("Bearer ").strip()
    try:
        claims: dict[str, Any] = jwt.decode(
            token,
            OIDC_PUBLIC_KEY,
            algorithms=[OIDC_ALGORITHM],
            audience=OIDC_AUDIENCE,
        )
        return extract_tenant_context(claims)
    except (jwt.PyJWTError, TenantAuthError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok", "service": "clia-api-gateway"}


@app.get("/api/v1/whoami")
def whoami(ctx: TenantContext = Depends(get_tenant_context)) -> dict[str, Any]:
    return {
        "tenant_id": ctx.tenant_id,
        "cost_center": ctx.cost_center,
        "subject": ctx.subject,
        "roles": list(ctx.roles),
    }


@app.get("/api/v1/tenants/{tenant_id}/context")
def tenant_guard_probe(
    tenant_id: str,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, str]:
    try:
        assert_tenant_match(ctx, tenant_id)
    except TenantAuthError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    return {"tenant_id": ctx.tenant_id, "cost_center": ctx.cost_center, "isolation": "verified"}
