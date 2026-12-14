"""Serveur HTTP local autonome (Python stdlib) exposant les endpoints Section 5.4 & Console Web CLIA.

Permet de tester l'integralite de la plateforme (RAG, DLP RGPD/09-08, Agents MCP/HITL, FinOps J+30,
Tiering S3, Audit Chaos) via HTTP reel en local et dans GitHub Actions CI sans dependance externe.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
GW_DIR = str(ROOT / "services/api-gateway")
if GW_DIR not in sys.path:
    sys.path.insert(0, GW_DIR)

from app.auth import TenantAuthError, assert_tenant_match, extract_tenant_context  # noqa: E402
from app.service import CLIAGatewayService  # noqa: E402

DEV_HMAC_SECRET = b"clia-local-e2e-verification-key"


def issue_dev_jwt(tenant_id: str, cost_center: str, sub: str, roles: list[str]) -> str:
    """Genere un JWT HS256 signe localement pour les tests d'integration HTTP."""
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


def create_server(host: str = "127.0.0.1", port: int = 8000) -> ThreadingHTTPServer:
    service = CLIAGatewayService()

    class CLIAHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            return

        def _send_json(self, code: int, payload: dict[str, Any]) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _send_html(self, code: int, body: str) -> None:
            raw = body.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _read_json(self) -> dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0:
                return {}
            return json.loads(self.rfile.read(length).decode("utf-8"))

        def _auth(self):
            auth_header = self.headers.get("Authorization", "")
            if not auth_header.startswith("Bearer "):
                raise TenantAuthError("En-tete Authorization Bearer JWT manquant.")
            claims = verify_dev_jwt(auth_header.removeprefix("Bearer ").strip())
            return extract_tenant_context(claims)

        def do_GET(self) -> None:
            path = urlparse(self.path).path
            if path == "/":
                self._send_html(
                    200,
                    "<!doctype html><html lang='fr'><head><meta charset='utf-8'>"
                    "<title>CLIA Mini-SaaS Live Gateway</title></head>"
                    "<body style='font-family:system-ui,sans-serif;max-width:760px;margin:2rem auto'>"
                    "<h1>CLIA Mini-SaaS — API Gateway Multi-Tenant (ML, DL & Agentic AI)</h1>"
                    "<p>Statut : <strong>ONLINE</strong> | Endpoints Section 5.4 actifs.</p>"
                    "<p><a href='/3d' style='display:inline-block;padding:10px 16px;background:#0284c7;"
                    "color:#fff;border-radius:8px;text-decoration:none;font-weight:600'>"
                    "Lancer la Démonstration 3D End-to-End avec Tests Live</a></p></body></html>",
                )
                return
            if path in ("/3d", "/workflow-3d-e2e.html"):
                html_path = ROOT / "docs/workflow-3d-e2e.html"
                if html_path.exists():
                    self._send_html(200, html_path.read_text(encoding="utf-8"))
                else:
                    self._send_json(404, {"detail": "Studio 3D introuvable."})
                return
            if path == "/healthz":
                self._send_json(200, {"status": "ok", "service": "clia-api-gateway", "mode": "live-e2e"})
                return
            if path == "/api/v1/demo/tokens":
                self._send_json(
                    200,
                    {
                        "mode": "local-dev-jwt",
                        "finance_admin": issue_dev_jwt(
                            "finance", "cc-fin-01", "admin@finance.clia", ["finops_admin", "compliance_officer"]
                        ),
                        "tech_viewer": issue_dev_jwt("tech", "cc-tech-01", "dev@tech.clia", ["tenant_user"]),
                    },
                )
                return
            if path == "/api/v1/chaos/audit":
                self._send_json(200, service.run_chaos_audit())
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

            parts = [p for p in path.split("/") if p]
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
                        filename=str(body.get("filename", "doc.pdf")),
                        mime_type=str(body.get("mime_type", "application/pdf")),
                        text=str(body.get("text", "")),
                        ocr_text=str(body.get("ocr_text", "")),
                        visual_tags=list(body.get("visual_tags", [])),
                    )
                    self._send_json(200, res)
                    return

                if path == "/api/v1/rag/query":
                    res = service.query_rag(ctx, query=str(body.get("query", "")), top_k=int(body.get("top_k", 5)))
                    self._send_json(200, res)
                    return

                if path == "/api/v1/finops/recommendations/propose":
                    res = service.propose_finops_action(ctx, prompt=str(body.get("prompt", "Right-Sizing OpenTofu")))
                    self._send_json(200, res)
                    return

                if path == "/api/v1/finops/recommendations/approve":
                    res = service.approve_finops_action(
                        ctx,
                        execution_id=str(body["execution_id"]),
                        decision=str(body.get("decision", "APPROVED")),
                        comment=str(body.get("comment", "")),
                    )
                    self._send_json(200, res)
                    return
            except PermissionError as exc:
                self._send_json(403, {"detail": str(exc)})
                return
            except (KeyError, ValueError) as exc:
                self._send_json(400, {"detail": str(exc)})
                return

            self._send_json(404, {"detail": f"Route inconnue: {path}"})

    return ThreadingHTTPServer((host, port), CLIAHandler)


def main() -> None:
    parser = argparse.ArgumentParser(description="Serveur live local CLIA Mini-SaaS API Gateway.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    srv = create_server(args.host, args.port)
    print(f"[CLIA] API Gateway live demarre sur http://{args.host}:{args.port}")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        srv.server_close()


if __name__ == "__main__":
    main()
