"""API Gateway FastAPI Zero-Trust Multi-Tenant complete (Facturation & Comptabilite ML & DL)."""

from __future__ import annotations

import base64
import os
from pathlib import Path
from typing import Any

import jwt
from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request, status
from fastapi.responses import HTMLResponse, Response
from pydantic import BaseModel, Field

from .auth import TenantAuthError, TenantContext, assert_tenant_match, extract_tenant_context
from .pdf_engine import (
    PayloadTooLargeError,
    UnsupportedMediaTypeError,
    parse_multipart_file,
    verify_presigned_token,
)

_HERE = Path(__file__).resolve()
ROOT = _HERE.parents[3] if len(_HERE.parents) > 3 else _HERE.parents[-1]

app = FastAPI(
    title="CLIA Multi-Tenant ML & DL Gateway (Facturation & Comptabilite)",
    version="2.0.0-demo",
    description=(
        "API Zero-Trust Multi-Tenant (Societe E&E, Operateur Telecom A, Restaurant B + Onboarding live) : "
        "Deep Learning Multimodal/DLP RGPD 09-08 & Machine Learning FinOps Predictif."
    ),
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


class TenantOnboardRequest(BaseModel):
    tenant_id: str
    name: str
    sector: str = "Audit & Conseil Comptable"
    cost_center: str
    monthly_budget_usd: float = Field(default=15.0, gt=0)
    cpu_request: str = "500m"
    cpu_limit: str = "1000m"
    ram_request: str = "512Mi"
    ram_limit: str = "1Gi"


class HitlResolveRequest(BaseModel):
    decision: str = "APPROVED"
    final_label: str | None = None
    comment: str = ""


class CommentCreateRequest(BaseModel):
    text: str


class ApplyRightsizingRequest(BaseModel):
    autopilot: bool = False


class SimulateNoisyNeighborRequest(BaseModel):
    target_tenant_id: str | None = None
    anomaly_type: str = "NOISY_NEIGHBOR_CPU"


class LoginRequest(BaseModel):
    login: str
    password: str


class PdfPresignRequest(BaseModel):
    ttl_seconds: int = Field(default=60, ge=1, le=300)


class PdfRunTestsRequest(BaseModel):
    tests: list[str] | None = None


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
@app.get("/demo", response_class=HTMLResponse)
def demo_portal() -> str:
    portal = ROOT / "docs/demo-portal.html"
    if portal.exists():
        return portal.read_text(encoding="utf-8")
    return (
        "<!doctype html><html lang='fr'><head><meta charset='utf-8'>"
        "<title>CLIA Mini-SaaS Facturation & Comptabilite</title></head>"
        "<body><h1>CLIA — Plateforme Multi-Locataires (ML FinOps &amp; DL Multimodal)</h1></body></html>"
    )


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok", "service": "clia-api-gateway", "version": "2.0.0-demo"}


@app.get("/api/v1/auth/directory")
def auth_directory() -> dict[str, Any]:
    return _get_service().list_public_auth_directory()


@app.post("/api/v1/auth/login")
def login(payload: LoginRequest) -> dict[str, Any]:
    try:
        user = _get_service().authenticate_user(login=payload.login, password=payload.password)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc
    secret = os.getenv("JWT_DEV_SECRET", "clia-local-e2e-verification-key")
    token = jwt.encode(
        {
            "sub": user["login"],
            "login": user["login"],
            "user_id": user["id"],
            "display_name": user["display_name"],
            "tenant_id": user["tenant_id"],
            "company_id": user["company_id"],
            "cost_center": user["cost_center"],
            "aud": OIDC_AUDIENCE,
            "realm_access": {"roles": list(user["roles"])},
        },
        secret,
        algorithm="HS256",
    )
    return {"access_token": token, "token_type": "Bearer", "user": user}


@app.get("/api/v1/whoami")
def whoami(ctx: TenantContext = Depends(get_tenant_context)) -> dict[str, Any]:
    return {
        "user_id": ctx.user_id,
        "login": ctx.login,
        "display_name": ctx.display_name,
        "tenant_id": ctx.tenant_id,
        "company_id": ctx.company_id,
        "cost_center": ctx.cost_center,
        "subject": ctx.subject,
        "roles": list(ctx.roles),
    }


@app.get("/api/v1/tenants")
def list_tenants(ctx: TenantContext = Depends(get_tenant_context)) -> dict[str, Any]:
    return {"tenants": _get_service().list_tenants(actor_ctx=ctx)}


@app.get("/api/v1/users")
def list_own_users(ctx: TenantContext = Depends(get_tenant_context)) -> dict[str, Any]:
    return _get_service().list_tenant_users(ctx)


@app.get("/api/v1/tenants/{tenant_id}/users")
def list_tenant_users(
    tenant_id: str,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    try:
        return _get_service().list_tenant_users(ctx, tenant_id=tenant_id)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@app.post("/api/v1/tenants/onboard")
def onboard_tenant(
    payload: TenantOnboardRequest,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    try:
        return _get_service().onboard_tenant(
            actor_ctx=ctx,
            tenant_id=payload.tenant_id,
            name=payload.name,
            sector=payload.sector,
            cost_center=payload.cost_center,
            monthly_budget_usd=payload.monthly_budget_usd,
            cpu_request=payload.cpu_request,
            cpu_limit=payload.cpu_limit,
            ram_request=payload.ram_request,
            ram_limit=payload.ram_limit,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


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


@app.get("/api/v1/documents")
def list_documents(ctx: TenantContext = Depends(get_tenant_context)) -> dict[str, Any]:
    return _get_service().list_documents(ctx.tenant_id)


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
        uploader_sub=ctx.subject,
    )


@app.post("/api/v1/documents/{doc_id}/comments")
def add_document_comment(
    doc_id: str,
    payload: CommentCreateRequest,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    try:
        return _get_service().add_comment(ctx, doc_id=doc_id, text=payload.text)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@app.post("/api/v1/documents/{doc_id}/validate")
def validate_document(
    doc_id: str,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    try:
        return _get_service().validate_accounting_document(ctx, doc_id=doc_id)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@app.get("/api/v1/notifications")
def list_notifications(ctx: TenantContext = Depends(get_tenant_context)) -> dict[str, Any]:
    return _get_service().list_notifications(ctx.tenant_id)


@app.post("/api/v1/hitl/{doc_id}/resolve")
def resolve_hitl(
    doc_id: str,
    payload: HitlResolveRequest,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    try:
        return _get_service().resolve_hitl(
            actor_ctx=ctx,
            doc_id=doc_id,
            decision=payload.decision,
            final_label=payload.final_label,
            comment=payload.comment,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@app.get("/api/v1/dl/benchmark")
def dl_benchmark(_ctx: TenantContext = Depends(get_tenant_context)) -> dict[str, Any]:
    return _get_service().get_dl_benchmark()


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


@app.post("/api/v1/tenants/{tenant_id}/finops/apply-rightsizing")
def apply_rightsizing(
    tenant_id: str,
    payload: ApplyRightsizingRequest,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    try:
        return _get_service().apply_finops_rightsizing(ctx, tenant_id=tenant_id, autopilot=payload.autopilot)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@app.post("/api/v1/tenants/{tenant_id}/finops/apply-s3-tiering")
def apply_s3_tiering(
    tenant_id: str,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    try:
        return _get_service().apply_finops_s3_tiering(ctx, tenant_id=tenant_id)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@app.get("/api/v1/finops/overview")
def finops_overview(ctx: TenantContext = Depends(get_tenant_context)) -> dict[str, Any]:
    try:
        return _get_service().get_finops_overview(ctx)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc


@app.get("/api/v1/finops/anomalies")
def finops_anomalies(ctx: TenantContext = Depends(get_tenant_context)) -> dict[str, Any]:
    return _get_service().get_finops_anomalies(actor_ctx=ctx)


@app.post("/api/v1/finops/simulate-noisy-neighbor")
def simulate_noisy_neighbor(
    payload: SimulateNoisyNeighborRequest,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    try:
        return _get_service().simulate_noisy_neighbor(
            target_tenant_id=payload.target_tenant_id or ctx.tenant_id,
            anomaly_type=payload.anomaly_type,
            actor_sub=ctx.subject,
            actor_ctx=ctx,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@app.get("/api/v1/finops/drift")
def finops_drift(
    inject_drift: bool = Query(default=False),
    _ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    return _get_service().get_finops_drift(inject_drift=inject_drift)


@app.get("/api/v1/chaos/audit")
def chaos_audit() -> dict[str, Any]:
    return _get_service().run_chaos_audit()


@app.post("/api/v1/pdfs/upload", status_code=status.HTTP_201_CREATED)
async def upload_pdf(
    request: Request,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    ctype = request.headers.get("content-type", "")
    raw_body = await request.body()
    try:
        if "multipart/form-data" in ctype.lower():
            fname, part_mime, pdf_bytes = parse_multipart_file(ctype, raw_body)
        else:
            payload = await request.json()
            fname = str(payload.get("filename", "document.pdf"))
            part_mime = str(payload.get("mime_type", "application/pdf"))
            b64_data = str(payload.get("content_base64", ""))
            if not b64_data:
                raise ValueError("Champ 'content_base64' requis.")
            pdf_bytes = base64.b64decode(b64_data, validate=True)
        return _get_service().upload_pdf(ctx, filename=fname, mime_type=part_mime, raw_bytes=pdf_bytes)
    except UnsupportedMediaTypeError as exc:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail=str(exc)) from exc
    except PayloadTooLargeError as exc:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@app.get("/api/v1/pdfs")
def list_pdfs(ctx: TenantContext = Depends(get_tenant_context)) -> dict[str, Any]:
    return _get_service().list_pdfs(ctx)


@app.post("/api/v1/pdfs/{document_id}/presign")
def presign_pdf(
    document_id: str,
    payload: PdfPresignRequest,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    try:
        return _get_service().presign_pdf_download(ctx, document_id=document_id, ttl_seconds=payload.ttl_seconds)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@app.get("/api/v1/pdfs/{document_id}/download")
def download_pdf(
    document_id: str,
    sig: str | None = Query(default=None),
    authorization: str | None = Header(default=None),
) -> Response:
    try:
        ctx = verify_presigned_token(sig, "pdf", document_id) if sig else get_tenant_context(authorization)
        doc, raw_pdf = _get_service().get_pdf_bytes_for_download(ctx, document_id)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except (KeyError, FileNotFoundError) as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return Response(
        content=raw_pdf,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{doc["filename"]}"',
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "no-store",
            "X-Document-SHA256": doc["sha256_checksum"],
            "X-Company-Id": doc["company_id"],
        },
    )


@app.post("/api/v1/pdfs/{document_id}/tests/run")
def run_pdf_tests(
    document_id: str,
    payload: PdfRunTestsRequest,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    try:
        return _get_service().run_pdf_tests(ctx, document_id=document_id, requested_tests=payload.tests)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@app.get("/api/v1/pdfs/{document_id}/tests")
def list_pdf_reports(
    document_id: str,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    try:
        return _get_service().list_pdf_reports(ctx, document_id=document_id)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@app.get("/api/v1/pdfs/tests/{report_id}")
def get_pdf_report(
    report_id: str,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    try:
        return _get_service().get_pdf_report(ctx, report_id=report_id)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@app.post("/api/v1/pdfs/tests/{report_id}/presign")
def presign_pdf_report(
    report_id: str,
    payload: PdfPresignRequest,
    ctx: TenantContext = Depends(get_tenant_context),
) -> dict[str, Any]:
    try:
        return _get_service().presign_pdf_report_download(ctx, report_id=report_id, ttl_seconds=payload.ttl_seconds)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@app.get("/api/v1/pdfs/tests/{report_id}/download")
def download_pdf_report(
    report_id: str,
    sig: str | None = Query(default=None),
    authorization: str | None = Header(default=None),
) -> Response:
    try:
        ctx = verify_presigned_token(sig, "pdf_report", report_id) if sig else get_tenant_context(authorization)
        rep, raw_rep = _get_service().get_pdf_report_bytes_for_download(ctx, report_id)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except (KeyError, FileNotFoundError) as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    rep_fname = f"pdf_report_{rep['document_id'][:8]}_{rep['report_id'][:8]}.json"
    return Response(
        content=raw_rep,
        media_type="application/json; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{rep_fname}"',
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "no-store",
            "X-Report-SHA256": rep["report_sha256"],
            "X-Company-Id": rep["company_id"],
        },
    )
