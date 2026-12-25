"""Serveur HTTP local autonome (Python stdlib) exposant le Portail Multi-Tenant CLIA, SSE temps reel & Studio 3D.

Permet de demontrer 100% hors-ligne la plateforme Mini-SaaS collaborative multi-locataires
de Facturation & Comptabilite (Societe E&E, Operateur Telecom A, Restaurant B + Onboarding live)
avec collaboration intra-equipe temps reel (SSE, commentaires, notifications) et controle FinOps ML.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import json
import os
import queue
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[2]
GW_DIR = str(ROOT / "services/api-gateway")
if GW_DIR not in sys.path:
    sys.path.insert(0, GW_DIR)

from app.auth import TenantAuthError, assert_tenant_match, extract_tenant_context  # noqa: E402
from app.cloud_recette_audit import (  # noqa: E402
    audit_caas_k3d_helm_docker,
    audit_hosting_and_devsecops,
    audit_iac_kyverno_netpol,
    audit_postgres_force_rls,
    audit_storage_minio_r2,
    execute_allowlisted_cli,
    list_allowlisted_cli,
    run_tdd_unittest,
)
from app.pdf_engine import (  # noqa: E402
    PayloadTooLargeError,
    UnsupportedMediaTypeError,
    parse_multipart_file,
    verify_presigned_token,
)
from app.service import CLIAGatewayService  # noqa: E402

DEV_HMAC_SECRET = os.getenv("CLIA_JWT_SECRET", "clia-local-e2e-verification-key").encode("utf-8")


def issue_dev_jwt(
    tenant_id: str,
    cost_center: str,
    sub: str,
    roles: list[str],
    *,
    user_id: str | None = None,
    login: str | None = None,
    display_name: str | None = None,
) -> str:
    """Genere un JWT HS256 signe localement liant strictement user_id, login et tenant_id/company_id."""
    header = base64.urlsafe_b64encode(json.dumps({"alg": "HS256", "typ": "JWT"}).encode()).rstrip(b"=")
    claims: dict[str, Any] = {
        "sub": sub,
        "login": (login or sub).strip().lower(),
        "tenant_id": tenant_id,
        "company_id": tenant_id,
        "cost_center": cost_center,
        "realm_access": {"roles": roles},
    }
    if user_id:
        claims["user_id"] = user_id
    if display_name:
        claims["display_name"] = display_name
    payload = base64.urlsafe_b64encode(json.dumps(claims).encode()).rstrip(b"=")
    signing_input = header + b"." + payload
    sig = base64.urlsafe_b64encode(hmac.new(DEV_HMAC_SECRET, signing_input, hashlib.sha256).digest()).rstrip(b"=")
    return f"{header.decode()}.{payload.decode()}.{sig.decode()}"


def verify_dev_jwt(token: str) -> dict[str, Any]:
    parts = token.split(".")
    if len(parts) != 3:
        raise TenantAuthError("Format JWT invalide.")
    signing_input = f"{parts[0]}.{parts[1]}".encode()
    expected = base64.urlsafe_b64encode(hmac.new(DEV_HMAC_SECRET, signing_input, hashlib.sha256).digest()).rstrip(b"=")
    if not hmac.compare_digest(expected.decode(), parts[2]):
        raise TenantAuthError("Signature JWT invalide.")
    padded = parts[1] + "=" * (-len(parts[1]) % 4)
    return json.loads(base64.urlsafe_b64decode(padded).decode("utf-8"))


class CLIAThreadingHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, server_address: tuple[str, int], handler_cls: type[BaseHTTPRequestHandler]) -> None:
        self.stop_event = threading.Event()
        super().__init__(server_address, handler_cls)

    def shutdown(self) -> None:
        self.stop_event.set()
        super().shutdown()


def create_server(
    host: str = "127.0.0.1",
    port: int = 8000,
    storage_root: Path | None = None,
    warmup: bool = False,
) -> CLIAThreadingHTTPServer:
    service = CLIAGatewayService(storage_root=storage_root)
    if warmup:
        threading.Thread(target=service.warmup_ai_caches, daemon=True).start()

    def build_demo_tokens() -> dict[str, Any]:
        admin_user = service.authenticate_user("admin@clia-platform.ma", "1234")
        tokens: dict[str, str] = {
            "platform_admin": issue_dev_jwt(
                admin_user["tenant_id"],
                admin_user["cost_center"],
                admin_user["login"],
                list(admin_user["roles"]),
                user_id=admin_user["id"],
                login=admin_user["login"],
                display_name=admin_user["display_name"],
            ),
        }
        users_by_tenant: dict[str, list[dict[str, Any]]] = {}

        for t in service.list_tenants():
            tid = t["tenant_id"]
            cc = t["cost_center"]
            members = t.get("team_members", [])
            enriched = []
            for m in members:
                tok = issue_dev_jwt(
                    tid,
                    cc,
                    m["sub"],
                    list(m["roles"]),
                    user_id=m.get("id"),
                    login=m.get("login"),
                    display_name=m.get("display_name"),
                )
                enriched.append({**m, "tenant_id": tid, "company_id": tid, "cost_center": cc, "token": tok})
            users_by_tenant[tid] = enriched
            # Jeton par defaut du locataire = le membre disposant des roles admin/conformite (ou le premier)
            default_member = next(
                (m for m in enriched if "finops_admin" in m["roles"] or "compliance_officer" in m["roles"]),
                enriched[0] if enriched else None,
            )
            if default_member:
                tokens[tid] = default_member["token"]

        return {
            "mode": "local-dev-jwt",
            "tokens": tokens,
            "users_by_tenant": users_by_tenant,
            **tokens,
        }

    class CLIAHandler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, format: str, *args: Any) -> None:
            return

        def _send_cors_headers(self) -> None:
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, HEAD, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
            self.send_header(
                "Access-Control-Expose-Headers",
                "X-Document-Id, X-Document-SHA256, X-Company-Id, X-Report-Id, X-Report-SHA256",
            )

        def do_OPTIONS(self) -> None:
            self.send_response(204)
            self._send_cors_headers()
            self.send_header("Content-Length", "0")
            self.send_header("Connection", "close")
            self.end_headers()

        def _send_json(self, code: int, payload: dict[str, Any]) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self._send_cors_headers()
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(raw)

        def _send_html(self, code: int, body: str) -> None:
            raw = body.encode("utf-8")
            self.send_response(code)
            self._send_cors_headers()
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(raw)

        def _send_binary(
            self,
            code: int,
            raw: bytes,
            content_type: str,
            filename: str,
            extra_headers: dict[str, str] | None = None,
        ) -> None:
            self.send_response(code)
            self._send_cors_headers()
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Cache-Control", "no-store")
            for k, v in (extra_headers or {}).items():
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(raw)

        def _read_raw_body(self) -> bytes:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0:
                return b""
            return self.rfile.read(length)

        def _read_json(self) -> dict[str, Any]:
            raw = self._read_raw_body()
            if not raw:
                return {}
            return json.loads(raw.decode("utf-8"))

        def _auth(self, query_token: str | None = None):
            auth_header = self.headers.get("Authorization", "")
            raw_token = ""
            if auth_header.startswith("Bearer "):
                raw_token = auth_header.removeprefix("Bearer ").strip()
            elif query_token:
                raw_token = query_token.strip()
            if not raw_token:
                raise TenantAuthError("En-tete Authorization Bearer JWT manquant.")
            claims = verify_dev_jwt(raw_token)
            return extract_tenant_context(claims)

        def _handle_sse_stream(self, ctx: Any, once: bool = False) -> None:
            sub_q = service.subscribe_events(ctx.tenant_id)
            try:
                hello = json.dumps(
                    {"tenant_id": ctx.tenant_id, "subject": ctx.subject, "status": "connected"},
                    ensure_ascii=False,
                )
                first_chunk = f"event: connected\ndata: {hello}\n\n".encode("utf-8")

                self.close_connection = True
                self.send_response(200)
                self._send_cors_headers()
                self.send_header("Content-Type", "text/event-stream; charset=utf-8")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("X-Accel-Buffering", "no")
                if once:
                    self.send_header("Content-Length", str(len(first_chunk)))
                self.send_header("Connection", "close")
                self.end_headers()

                self.wfile.write(first_chunk)
                self.wfile.flush()
                if once:
                    return

                stop_ev: threading.Event = getattr(self.server, "stop_event")
                while not stop_ev.is_set():
                    try:
                        evt = sub_q.get(timeout=2.0)
                        line = f"event: {evt['event_type']}\ndata: {json.dumps(evt, ensure_ascii=False)}\n\n"
                        self.wfile.write(line.encode("utf-8"))
                        self.wfile.flush()
                    except queue.Empty:
                        self.wfile.write(b": ping\n\n")
                        self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError, OSError):
                return
            finally:
                service.unsubscribe_events(ctx.tenant_id, sub_q)

        def _send_head_only(self, code: int, content_type: str, content_length: int = 0) -> None:
            self.send_response(code)
            self._send_cors_headers()
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(content_length))
            self.send_header("Connection", "close")
            self.end_headers()

        def do_HEAD(self) -> None:
            """Supporte les pings HTTP HEAD (UptimeRobot / moniteurs anti-veille Hugging Face & Render)."""
            path = urlparse(self.path).path
            if path == "/storage" or path.startswith("/storage/"):
                self._send_head_only(403, "application/json; charset=utf-8")
                return
            if path in (
                "/",
                "/demo",
                "/demo-portal.html",
                "/3d",
                "/workflow-3d-e2e.html",
                "/3d-cloud",
                "/cloud-3d",
                "/cloud-3d-e2e.html",
                "/recette-cloud",
                "/cahier-recette-cloud.html",
                "/drift",
            ):
                self._send_head_only(200, "text/html; charset=utf-8")
                return
            if path == "/healthz":
                self._send_head_only(200, "application/json; charset=utf-8")
                return
            self._send_head_only(404, "application/json; charset=utf-8")

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path
            qs = parse_qs(parsed.query)

            if path in ("/", "/demo", "/demo-portal.html"):
                portal_path = ROOT / "docs/demo-portal.html"
                if portal_path.exists():
                    self._send_html(200, portal_path.read_text(encoding="utf-8"))
                else:
                    self._send_html(
                        200,
                        "<!doctype html><html lang='fr'><body><h1>CLIA Mini-SaaS Live Gateway</h1>"
                        "<p><a href='/3d'>Studio 3D</a></p></body></html>",
                    )
                return

            if path == "/workflow-3d-e2e.html":
                self.send_response(302)
                self.send_header(
                    "Location",
                    "https://zaitouniabdel-ui.github.io/cloud-ia-minisaas/cloud-3d-e2e.html",
                )
                self.end_headers()
                return

            if path == "/3d":
                html_path = ROOT / "docs/workflow-3d-e2e.html"
                if html_path.exists():
                    self._send_html(200, html_path.read_text(encoding="utf-8"))
                else:
                    self._send_json(404, {"detail": "Studio 3D introuvable."})
                return

            if path in ("/3d-cloud", "/cloud-3d", "/cloud-3d-e2e.html"):
                cloud_3d_path = ROOT / "docs/cloud-3d-e2e.html"
                if cloud_3d_path.exists():
                    self._send_html(200, cloud_3d_path.read_text(encoding="utf-8"))
                else:
                    self._send_json(404, {"detail": "Studio 3D Cloud Computing introuvable."})
                return

            if path in ("/recette-cloud", "/cahier-recette-cloud.html"):
                rec_path = ROOT / "docs/cahier-recette-cloud.html"
                if rec_path.exists():
                    self._send_html(200, rec_path.read_text(encoding="utf-8"))
                else:
                    self._send_json(404, {"detail": "Cahier de Recette Cloud introuvable."})
                return

            if path == "/drift":
                drift_html = ROOT / "data/generated/evidently_drift_report.html"
                if drift_html.exists():
                    self._send_html(200, drift_html.read_text(encoding="utf-8"))
                else:
                    inject = qs.get("inject_drift", ["false"])[0].lower() in {"1", "true", "yes"}
                    self._send_html(200, service.render_drift_report_html(inject_drift=inject))
                return

            if path == "/healthz":
                self._send_json(200, {"status": "ok", "service": "clia-api-gateway", "mode": "live-e2e"})
                return

            if path == "/api/v1/demo/tokens":
                self._send_json(200, build_demo_tokens())
                return

            if path == "/api/v1/auth/directory":
                self._send_json(200, service.list_public_auth_directory())
                return

            if path == "/api/v1/chaos/audit":
                self._send_json(200, service.run_chaos_audit())
                return

            if path == "/api/v1/recette/caas":
                self._send_json(200, audit_caas_k3d_helm_docker(ROOT))
                return

            if path == "/api/v1/recette/iac-policies":
                self._send_json(200, audit_iac_kyverno_netpol(ROOT))
                return

            if path == "/api/v1/recette/postgres-rls":
                self._send_json(200, audit_postgres_force_rls(ROOT))
                return

            if path == "/api/v1/recette/storage-dr":
                self._send_json(200, audit_storage_minio_r2(ROOT))
                return

            if path == "/api/v1/recette/devsecops":
                self._send_json(200, audit_hosting_and_devsecops(ROOT))
                return

            if path == "/api/v1/recette/cli-catalog":
                self._send_json(200, {"commands": list_allowlisted_cli()})
                return

            # Interdiction absolue de tout acces direct au repertoire de stockage prive
            if path == "/storage" or path.startswith("/storage/"):
                self._send_json(
                    403,
                    {"detail": "Acces direct au stockage prive interdit. Utilisez les endpoints securises /api/v1/pdfs/..."},
                )
                return

            if path == "/api/v1/events/stream":
                q_tok = qs.get("token", [None])[0]
                try:
                    ctx = self._auth(query_token=q_tok)
                except TenantAuthError as exc:
                    self._send_json(401, {"detail": str(exc)})
                    return
                once = qs.get("once", ["0"])[0].lower() in {"1", "true", "yes"}
                self._handle_sse_stream(ctx, once=once)
                return

            parts_pre = [p for p in path.split("/") if p]
            # Telechargement PDF securise (Bearer JWT OU URL signee ?sig=...)
            if len(parts_pre) == 5 and parts_pre[:3] == ["api", "v1", "pdfs"] and parts_pre[4] == "download":
                doc_id = parts_pre[3]
                sig = qs.get("sig", [None])[0]
                try:
                    ctx_dl = (
                        verify_presigned_token(sig, "pdf", doc_id)
                        if sig
                        else self._auth()
                    )
                    doc, raw_pdf = service.get_pdf_bytes_for_download(ctx_dl, doc_id)
                except TenantAuthError as exc:
                    self._send_json(401, {"detail": str(exc)})
                    return
                except PermissionError as exc:
                    self._send_json(403, {"detail": str(exc)})
                    return
                except (KeyError, FileNotFoundError) as exc:
                    self._send_json(404, {"detail": str(exc)})
                    return
                self._send_binary(
                    200,
                    raw_pdf,
                    "application/pdf",
                    doc["filename"],
                    extra_headers={
                        "X-Document-Id": doc["document_id"],
                        "X-Document-SHA256": doc["sha256_checksum"],
                        "X-Company-Id": doc["company_id"],
                    },
                )
                return

            # Telechargement rapport de tests PDF securise (Bearer JWT OU URL signee ?sig=...)
            if len(parts_pre) == 6 and parts_pre[:4] == ["api", "v1", "pdfs", "tests"] and parts_pre[5] == "download":
                report_id = parts_pre[4]
                sig = qs.get("sig", [None])[0]
                try:
                    ctx_dl = (
                        verify_presigned_token(sig, "pdf_report", report_id)
                        if sig
                        else self._auth()
                    )
                    rep, raw_rep = service.get_pdf_report_bytes_for_download(ctx_dl, report_id)
                except TenantAuthError as exc:
                    self._send_json(401, {"detail": str(exc)})
                    return
                except PermissionError as exc:
                    self._send_json(403, {"detail": str(exc)})
                    return
                except (KeyError, FileNotFoundError) as exc:
                    self._send_json(404, {"detail": str(exc)})
                    return
                rep_fname = f"pdf_report_{rep['document_id'][:8]}_{rep['report_id'][:8]}.json"
                self._send_binary(
                    200,
                    raw_rep,
                    "application/json; charset=utf-8",
                    rep_fname,
                    extra_headers={
                        "X-Report-Id": rep["report_id"],
                        "X-Report-SHA256": rep["report_sha256"],
                        "X-Company-Id": rep["company_id"],
                    },
                )
                return

            try:
                ctx = self._auth()
            except TenantAuthError as exc:
                self._send_json(401, {"detail": str(exc)})
                return

            if path == "/api/v1/whoami":
                self._send_json(
                    200,
                    {
                        "user_id": ctx.user_id,
                        "login": ctx.login,
                        "display_name": ctx.display_name,
                        "tenant_id": ctx.tenant_id,
                        "company_id": ctx.company_id,
                        "cost_center": ctx.cost_center,
                        "subject": ctx.subject,
                        "roles": list(ctx.roles),
                    },
                )
                return

            if path == "/api/v1/tenants":
                self._send_json(200, {"tenants": service.list_tenants(actor_ctx=ctx)})
                return

            if path == "/api/v1/users":
                self._send_json(200, service.list_tenant_users(ctx))
                return

            if path == "/api/v1/pdfs":
                self._send_json(200, service.list_pdfs(ctx))
                return

            if path == "/api/v1/documents":
                self._send_json(200, service.list_documents(ctx.tenant_id))
                return

            if path == "/api/v1/notifications":
                self._send_json(200, service.list_notifications(ctx.tenant_id))
                return

            if path == "/api/v1/dl/benchmark":
                self._send_json(200, service.get_dl_benchmark())
                return

            if path == "/api/v1/finops/overview":
                try:
                    self._send_json(200, service.get_finops_overview(ctx))
                except PermissionError as exc:
                    self._send_json(403, {"detail": str(exc)})
                return

            if path == "/api/v1/finops/anomalies":
                self._send_json(200, service.get_finops_anomalies(actor_ctx=ctx))
                return

            if path == "/api/v1/finops/drift":
                inject = qs.get("inject_drift", ["false"])[0].lower() in {"1", "true", "yes"}
                self._send_json(200, service.get_finops_drift(inject_drift=inject))
                return

            parts = [p for p in path.split("/") if p]
            if len(parts) == 5 and parts[:4] == ["api", "v1", "pdfs", "tests"]:
                report_id = parts[4]
                try:
                    self._send_json(200, service.get_pdf_report(ctx, report_id))
                except PermissionError as exc:
                    self._send_json(403, {"detail": str(exc)})
                except KeyError as exc:
                    self._send_json(404, {"detail": str(exc)})
                return

            if len(parts) == 5 and parts[:3] == ["api", "v1", "pdfs"] and parts[4] == "tests":
                doc_id = parts[3]
                try:
                    self._send_json(200, service.list_pdf_reports(ctx, doc_id))
                except PermissionError as exc:
                    self._send_json(403, {"detail": str(exc)})
                except KeyError as exc:
                    self._send_json(404, {"detail": str(exc)})
                return

            if len(parts) == 5 and parts[:3] == ["api", "v1", "tenants"] and parts[4] == "users":
                req_tenant = parts[3]
                try:
                    self._send_json(200, service.list_tenant_users(ctx, tenant_id=req_tenant))
                except PermissionError as exc:
                    self._send_json(403, {"detail": str(exc)})
                except KeyError as exc:
                    self._send_json(404, {"detail": str(exc)})
                return

            if len(parts) == 5 and parts[:3] == ["api", "v1", "tenants"] and parts[4] == "context":
                req_tenant = parts[3]
                try:
                    assert_tenant_match(ctx, req_tenant)
                except TenantAuthError as exc:
                    self._send_json(403, {"detail": str(exc)})
                    return
                self._send_json(
                    200,
                    {"tenant_id": req_tenant, "cost_center": ctx.cost_center, "isolation": "verified"},
                )
                return

            if len(parts) == 6 and parts[:3] == ["api", "v1", "tenants"] and parts[4:] == ["finops", "forecast"]:
                req_tenant = parts[3]
                try:
                    assert_tenant_match(ctx, req_tenant)
                except TenantAuthError as exc:
                    self._send_json(403, {"detail": str(exc)})
                    return
                self._send_json(200, service.get_finops_forecast(req_tenant))
                return

            self._send_json(404, {"detail": f"Route inconnue: {path}"})

        def do_POST(self) -> None:
            path = urlparse(self.path).path

            # Route publique d'authentification stricte par login + mot de passe
            if path == "/api/v1/auth/login":
                body = self._read_json()
                try:
                    user = service.authenticate_user(
                        login=str(body.get("login", "")),
                        password=str(body.get("password", "")),
                    )
                except PermissionError as exc:
                    self._send_json(401, {"detail": str(exc)})
                    return

                tok = issue_dev_jwt(
                    user["tenant_id"],
                    user["cost_center"],
                    user["login"],
                    list(user["roles"]),
                    user_id=user["id"],
                    login=user["login"],
                    display_name=user["display_name"],
                )
                ctx_new = extract_tenant_context(verify_dev_jwt(tok))
                visible_tenants = service.list_tenants(actor_ctx=ctx_new)
                own_tenant = next(
                    (t for t in visible_tenants if t["tenant_id"] == user["tenant_id"]),
                    visible_tenants[0] if visible_tenants else None,
                )
                self._send_json(
                    200,
                    {
                        "access_token": tok,
                        "token_type": "Bearer",
                        "user": user,
                        "tenant": own_tenant,
                    },
                )
                return

            try:
                ctx = self._auth()
            except TenantAuthError as exc:
                self._send_json(401, {"detail": str(exc)})
                return

            # Upload PDF securise (supporte multipart/form-data et JSON content_base64)
            if path == "/api/v1/pdfs/upload":
                ctype = self.headers.get("Content-Type", "")
                raw_body = self._read_raw_body()
                try:
                    if "multipart/form-data" in ctype.lower():
                        fname, part_mime, pdf_bytes = parse_multipart_file(ctype, raw_body)
                    else:
                        payload = json.loads(raw_body.decode("utf-8")) if raw_body else {}
                        fname = str(payload.get("filename", "document.pdf"))
                        part_mime = str(payload.get("mime_type", "application/pdf"))
                        b64_data = str(payload.get("content_base64", ""))
                        if not b64_data:
                            raise ValueError("Champ 'content_base64' requis pour upload JSON.")
                        pdf_bytes = base64.b64decode(b64_data, validate=True)
                    created = service.upload_pdf(
                        actor_ctx=ctx,
                        filename=fname,
                        mime_type=part_mime,
                        raw_bytes=pdf_bytes,
                    )
                except UnsupportedMediaTypeError as exc:
                    self._send_json(415, {"detail": str(exc)})
                    return
                except PayloadTooLargeError as exc:
                    self._send_json(413, {"detail": str(exc)})
                    return
                except PermissionError as exc:
                    self._send_json(403, {"detail": str(exc)})
                    return
                except (KeyError, ValueError, json.JSONDecodeError) as exc:
                    self._send_json(400, {"detail": str(exc)})
                    return
                self._send_json(201, created)
                return

            body = self._read_json()
            try:
                parts_post = [p for p in path.split("/") if p]
                if len(parts_post) == 5 and parts_post[:3] == ["api", "v1", "pdfs"] and parts_post[4] == "presign":
                    doc_id = parts_post[3]
                    res = service.presign_pdf_download(
                        ctx,
                        document_id=doc_id,
                        ttl_seconds=int(body.get("ttl_seconds", 60)),
                    )
                    self._send_json(200, res)
                    return

                if len(parts_post) == 6 and parts_post[:3] == ["api", "v1", "pdfs"] and parts_post[4:] == ["tests", "run"]:
                    doc_id = parts_post[3]
                    tests = body.get("tests")
                    res = service.run_pdf_tests(ctx, document_id=doc_id, requested_tests=tests)
                    self._send_json(200, res)
                    return

                if len(parts_post) == 6 and parts_post[:4] == ["api", "v1", "pdfs", "tests"] and parts_post[5] == "presign":
                    report_id = parts_post[4]
                    res = service.presign_pdf_report_download(
                        ctx,
                        report_id=report_id,
                        ttl_seconds=int(body.get("ttl_seconds", 60)),
                    )
                    self._send_json(200, res)
                    return

                if path == "/api/v1/documents/ingest":
                    res = service.ingest_document(
                        tenant_id=ctx.tenant_id,
                        filename=str(body.get("filename", "facture.pdf")),
                        mime_type=str(body.get("mime_type", "application/pdf")),
                        text=str(body.get("text", "")),
                        ocr_text=str(body.get("ocr_text", "")),
                        visual_tags=list(body.get("visual_tags", [])),
                        uploader_sub=ctx.subject,
                    )
                    self._send_json(200, res)
                    return

                if path == "/api/v1/tenants/onboard":
                    res = service.onboard_tenant(
                        actor_ctx=ctx,
                        tenant_id=str(body.get("tenant_id", "")),
                        name=str(body.get("name", "")),
                        sector=str(body.get("sector", "Audit & Conseil Comptable")),
                        cost_center=str(body.get("cost_center", "")),
                        monthly_budget_usd=float(body.get("monthly_budget_usd", 15.0)),
                        cpu_request=str(body.get("cpu_request", "500m")),
                        cpu_limit=str(body.get("cpu_limit", "1000m")),
                        ram_request=str(body.get("ram_request", "512Mi")),
                        ram_limit=str(body.get("ram_limit", "1Gi")),
                    )
                    tid = res["tenant"]["tenant_id"]
                    members = res["tenant"].get("team_members", [])
                    lead = next(
                        (m for m in members if "finops_admin" in m["roles"] and "compliance_officer" in m["roles"]),
                        members[0],
                    )
                    res["demo_jwt"] = issue_dev_jwt(
                        tid,
                        res["tenant"]["cost_center"],
                        lead["login"],
                        list(lead["roles"]),
                        user_id=lead["id"],
                        login=lead["login"],
                        display_name=lead["display_name"],
                    )
                    self._send_json(200, res)
                    return

                if path == "/api/v1/finops/simulate-noisy-neighbor":
                    res = service.simulate_noisy_neighbor(
                        target_tenant_id=str(body.get("target_tenant_id", ctx.tenant_id)),
                        anomaly_type=str(body.get("anomaly_type", "NOISY_NEIGHBOR_CPU")),
                        actor_sub=ctx.subject,
                        actor_ctx=ctx,
                    )
                    self._send_json(200, res)
                    return

                if path == "/api/v1/recette/run-tdd":
                    if "platform_admin" not in ctx.roles:
                        raise PermissionError("Role platform_admin requis pour executer la suite TDD serveur.")
                    res = run_tdd_unittest(ROOT, full=bool(body.get("full", False)))
                    self._send_json(200, res)
                    return

                if path == "/api/v1/recette/exec":
                    if "platform_admin" not in ctx.roles:
                        raise PermissionError("Role platform_admin requis pour executer une commande CLI autorisee.")
                    cmd_str = str(body.get("command", "")).strip()
                    if not cmd_str:
                        raise ValueError("Champ 'command' obligatoire.")
                    res = execute_allowlisted_cli(ROOT, cmd_str, confirm=bool(body.get("confirm", False)))
                    self._send_json(200, res)
                    return

                parts = [p for p in path.split("/") if p]
                if len(parts) == 5 and parts[:3] == ["api", "v1", "hitl"] and parts[4] == "resolve":
                    doc_id = parts[3]
                    res = service.resolve_hitl(
                        actor_ctx=ctx,
                        doc_id=doc_id,
                        decision=str(body.get("decision", "APPROVED")),
                        final_label=body.get("final_label"),
                        comment=str(body.get("comment", "")),
                    )
                    self._send_json(200, res)
                    return

                if len(parts) == 5 and parts[:3] == ["api", "v1", "documents"] and parts[4] == "comments":
                    doc_id = parts[3]
                    res = service.add_comment(ctx, doc_id=doc_id, text=str(body.get("text", "")))
                    self._send_json(200, res)
                    return

                if len(parts) == 5 and parts[:3] == ["api", "v1", "documents"] and parts[4] == "validate":
                    doc_id = parts[3]
                    res = service.validate_accounting_document(ctx, doc_id=doc_id)
                    self._send_json(200, res)
                    return

                if len(parts) == 6 and parts[:3] == ["api", "v1", "tenants"] and parts[4:] == ["finops", "apply-rightsizing"]:
                    req_tenant = parts[3]
                    res = service.apply_finops_rightsizing(
                        ctx,
                        tenant_id=req_tenant,
                        autopilot=bool(body.get("autopilot", False)),
                    )
                    self._send_json(200, res)
                    return

                if len(parts) == 6 and parts[:3] == ["api", "v1", "tenants"] and parts[4:] == ["finops", "apply-s3-tiering"]:
                    req_tenant = parts[3]
                    res = service.apply_finops_s3_tiering(ctx, tenant_id=req_tenant)
                    self._send_json(200, res)
                    return
            except PermissionError as exc:
                self._send_json(403, {"detail": str(exc)})
                return
            except (KeyError, ValueError) as exc:
                self._send_json(400, {"detail": str(exc)})
                return

            self._send_json(404, {"detail": f"Route inconnue: {path}"})

    return CLIAThreadingHTTPServer((host, port), CLIAHandler)


def main() -> None:
    parser = argparse.ArgumentParser(description="Serveur live CLIA Mini-SaaS API Gateway (Local, Docker & HF Spaces).")
    parser.add_argument("--host", default=os.getenv("HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.getenv("PORT", "8000")))
    parser.add_argument(
        "--warmup",
        action="store_true",
        default=os.getenv("CLIA_WARMUP", "0").lower() in {"1", "true", "yes"},
        help="Pre-chauffe les modeles ML FinOps et le benchmark DL ONNX INT8 en tache de fond.",
    )
    args = parser.parse_args()
    srv = create_server(args.host, args.port, warmup=args.warmup)
    print(f"[CLIA] Portail Collaboratif & API Gateway live demarres sur http://{args.host}:{args.port}/demo (et /3d, /drift)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    main()
