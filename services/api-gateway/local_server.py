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
from app.service import CLIAGatewayService  # noqa: E402

DEV_HMAC_SECRET = b"clia-local-e2e-verification-key"


def issue_dev_jwt(tenant_id: str, cost_center: str, sub: str, roles: list[str]) -> str:
    """Genere un JWT HS256 signe localement pour les tests et la demonstration live."""
    header = base64.urlsafe_b64encode(json.dumps({"alg": "HS256", "typ": "JWT"}).encode()).rstrip(b"=")
    payload = base64.urlsafe_b64encode(
        json.dumps(
            {
                "sub": sub,
                "tenant_id": tenant_id,
                "cost_center": cost_center,
                "realm_access": {"roles": roles},
            }
        ).encode()
    ).rstrip(b"=")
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


def create_server(host: str = "127.0.0.1", port: int = 8000) -> CLIAThreadingHTTPServer:
    service = CLIAGatewayService()

    def build_demo_tokens() -> dict[str, Any]:
        tokens: dict[str, str] = {
            "platform_admin": issue_dev_jwt(
                "societe-ee",
                "cc-platform-00",
                "admin@clia-platform.ma",
                ["platform_admin", "finops_admin", "compliance_officer"],
            ),
        }
        users_by_tenant: dict[str, list[dict[str, Any]]] = {}

        for t in service.list_tenants():
            tid = t["tenant_id"]
            cc = t["cost_center"]
            members = t.get("team_members", [])
            enriched = []
            for m in members:
                tok = issue_dev_jwt(tid, cc, m["sub"], list(m["roles"]))
                enriched.append({**m, "tenant_id": tid, "cost_center": cc, "token": tok})
            users_by_tenant[tid] = enriched
            # Jeton par defaut du locataire = le membre disposant des roles admin/conformite (ou le dernier)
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

        def _send_json(self, code: int, payload: dict[str, Any]) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(raw)

        def _send_html(self, code: int, body: str) -> None:
            raw = body.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(raw)

        def _read_json(self) -> dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0:
                return {}
            return json.loads(self.rfile.read(length).decode("utf-8"))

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

            if path in ("/3d", "/workflow-3d-e2e.html"):
                html_path = ROOT / "docs/workflow-3d-e2e.html"
                if html_path.exists():
                    self._send_html(200, html_path.read_text(encoding="utf-8"))
                else:
                    self._send_json(404, {"detail": "Studio 3D introuvable."})
                return

            if path == "/drift":
                drift_html = ROOT / "data/generated/evidently_drift_report.html"
                if drift_html.exists():
                    self._send_html(200, drift_html.read_text(encoding="utf-8"))
                else:
                    self._send_json(404, {"detail": "Rapport HTML Data Drift introuvable."})
                return

            if path == "/healthz":
                self._send_json(200, {"status": "ok", "service": "clia-api-gateway", "mode": "live-e2e"})
                return

            if path == "/api/v1/demo/tokens":
                self._send_json(200, build_demo_tokens())
                return

            if path == "/api/v1/chaos/audit":
                self._send_json(200, service.run_chaos_audit())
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

            try:
                ctx = self._auth()
            except TenantAuthError as exc:
                self._send_json(401, {"detail": str(exc)})
                return

            if path == "/api/v1/whoami":
                self._send_json(
                    200,
                    {
                        "tenant_id": ctx.tenant_id,
                        "cost_center": ctx.cost_center,
                        "subject": ctx.subject,
                        "roles": list(ctx.roles),
                    },
                )
                return

            if path == "/api/v1/tenants":
                self._send_json(200, {"tenants": service.list_tenants()})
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
                self._send_json(200, service.get_finops_anomalies())
                return

            if path == "/api/v1/finops/drift":
                inject = qs.get("inject_drift", ["false"])[0].lower() in {"1", "true", "yes"}
                self._send_json(200, service.get_finops_drift(inject_drift=inject))
                return

            parts = [p for p in path.split("/") if p]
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
            try:
                ctx = self._auth()
            except TenantAuthError as exc:
                self._send_json(401, {"detail": str(exc)})
                return

            body = self._read_json()
            try:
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
                    res["demo_jwt"] = issue_dev_jwt(
                        tid,
                        res["tenant"]["cost_center"],
                        f"comptable@{tid}.ma",
                        ["tenant_user", "compliance_officer", "finops_admin"],
                    )
                    self._send_json(200, res)
                    return

                if path == "/api/v1/finops/simulate-noisy-neighbor":
                    res = service.simulate_noisy_neighbor(
                        target_tenant_id=str(body.get("target_tenant_id", "telecom-a")),
                        anomaly_type=str(body.get("anomaly_type", "NOISY_NEIGHBOR_CPU")),
                        actor_sub=ctx.subject,
                    )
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
    parser = argparse.ArgumentParser(description="Serveur live local CLIA Mini-SaaS API Gateway.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    srv = create_server(args.host, args.port)
    print(f"[CLIA] Portail Collaboratif & API Gateway live demarres sur http://{args.host}:{args.port}/demo (et /3d)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    main()
