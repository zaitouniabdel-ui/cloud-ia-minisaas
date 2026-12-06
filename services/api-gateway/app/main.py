"""API Gateway FastAPI Zero-Trust Multi-Tenant complete (Section 5.4 du Cahier des Charges)."""

from __future__ import annotations

import os
from typing import Any

import jwt
from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from .auth import TenantAuthError, TenantContext, assert_tenant_match, extract_tenant_context

app = FastAPI(
    title="CLIA Multi-Tenant AI & FinOps Gateway",
    version="1.0.0-release",
    description="API Zero-Trust Multi-Tenant : RAG Hybride, DLP RGPD/09-08, Agents MCP/HITL & FinOps Predictif.",
)

OIDC_PUBLIC_KEY = os.getenv("OIDC_PUBLIC_KEY", "")
OIDC_AUDIENCE = os.getenv("OIDC_AUDIENCE", "clia-api")
OIDC_ALGORITHM = os.getenv("OIDC_ALGORITHM", "RS256")
_SERVICE: Any = None


def _get_service() -> Any:
    global _SERVICE
    if _SERVICE is None:
        from .service import CLIAGatewayService

        _SERVICE = CLIAGatewayService()
    return _SERVICE


class DocumentIngestRequest(BaseModel):
    filename: str
    mime_type: str = "application/pdf"
    text: str = ""
    ocr_text: str = ""
    visual_tags: list[str] = Field(default_factory=list)


class RagQueryRequest(BaseModel):
    query: str
    mode: str = "rag_qa"
    top_k: int = Field(default=5, ge=1, le=10)
    include_images: bool = True


class FinOpsProposeRequest(BaseModel):
    prompt: str = "Proposer un Right-Sizing OpenTofu des quotas CPU/RAM"


class FinOpsApproveRequest(BaseModel):
    execution_id: str
    decision: str = "APPROVED"
    comment: str = ""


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


@app.get("/", response_class=HTMLResponse)
def root_console() -> str:
    return (
        "<!doctype html><html lang='fr'><head><meta charset='utf-8'>"
        "<title>CLIA Mini-SaaS Cloud & IA Gateway</title></head>"
        "<body style='font-family:system-ui,sans-serif;max-width:760px;margin:2rem auto'>"
        "<h1>CLIA — Plateforme Collaborative Multi-Locataires (ML, DL & Agentic AI)</h1>"
        "<p>Endpoints Section 5.4 actifs : <code>/healthz</code>, <code>/docs</code>, "
        "<code>POST /api/v1/documents/ingest</code>, <code>POST /api/v1/rag/query</code>, "
        "<code>GET /api/v1/tenants/{tenant_id}/finops/forecast</code>, "
        "<code>POST /api/v1/finops/recommendations/propose</code>, "
        "<code>POST /api/v1/finops/recommendations/approve</code>.</p></body></html>"
    )


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok", "service": "clia-api-gateway", "version": "1.0.0-release"}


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


@app.post("/api/v1/documents/ingest")
def ingest_document(
    payload: DocumentIngestRequest,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    return _get_service().ingest_document(
        tenant_id=ctx.tenant_id,
        filename=payload.filename,
        mime_type=payload.mime_type,
        text=payload.text,
        ocr_text=payload.ocr_text,
        visual_tags=payload.visual_tags,
    )


@app.post("/api/v1/rag/query")
def rag_query(
    payload: RagQueryRequest,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    try:
        return _get_service().query_rag(ctx, query=payload.query, top_k=payload.top_k)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc


@app.get("/api/v1/tenants/{tenant_id}/finops/forecast")
def finops_forecast(
    tenant_id: str,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    try:
        assert_tenant_match(ctx, tenant_id)
    except TenantAuthError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    return _get_service().get_finops_forecast(tenant_id)


@app.post("/api/v1/finops/recommendations/propose")
def propose_finops(
    payload: FinOpsProposeRequest,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    try:
        return _get_service().propose_finops_action(ctx, prompt=payload.prompt)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc


@app.post("/api/v1/finops/recommendations/approve")
def approve_finops(
    payload: FinOpsApproveRequest,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    try:
        return _get_service().approve_finops_action(
            ctx,
            execution_id=payload.execution_id,
            decision=payload.decision,
            comment=payload.comment,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
