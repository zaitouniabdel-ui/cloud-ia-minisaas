"""Tests — Deploiement Render Free (Blueprint + anti-veille HEAD), serveur local 0.0.0.0 & 4 comptes etudiants."""

from __future__ import annotations

import http.client
import importlib.util
import json
import sys
import threading
import unittest
import uuid
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

STUDENT_EMAILS = (
    "zaitouniabdel@gmail.com",
    "aissati689@gmail.com",
    "afraklaabdelaziz@gmail.com",
    "nouhaila.salami99@gmail.com",
)


def _load_local_server():
    spec = importlib.util.spec_from_file_location("clia_local_srv_render", ROOT / "services/api-gateway/local_server.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["clia_local_srv_render"] = mod
    spec.loader.exec_module(mod)
    return mod


class TestRenderFreeLocalServerAndStudents(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.srv_mod = _load_local_server()
        cls.httpd = cls.srv_mod.create_server("127.0.0.1", 0)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def _raw(
        self,
        method: str,
        path: str,
        token: str | None = None,
        body: dict | None = None,
    ) -> tuple[int, dict[str, str], bytes]:
        headers: dict[str, str] = {}
        payload = None
        if body is not None:
            headers["Content-Type"] = "application/json"
            payload = json.dumps(body).encode("utf-8")
        if token:
            headers["Authorization"] = f"Bearer {token}"
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        try:
            conn.request(method, path, body=payload, headers=headers)
            resp = conn.getresponse()
            raw = resp.read()
            return resp.status, {k.lower(): v for k, v in resp.getheaders()}, raw
        finally:
            conn.close()

    def test_four_students_can_authenticate_with_unique_uuids_and_full_access(self) -> None:
        code, _, raw = self._raw("GET", "/api/v1/auth/directory")
        self.assertEqual(code, 200)
        directory = json.loads(raw.decode("utf-8"))
        self.assertIn("platform_admins", directory)
        admin_logins = {u["login"] for u in directory["platform_admins"]}
        for email in STUDENT_EMAILS:
            self.assertIn(email, admin_logins, f"Etudiant absent de platform_admins : {email}")

        seen_uuids: set[str] = set()
        for email in STUDENT_EMAILS:
            c_bad, _, _ = self._raw("POST", "/api/v1/auth/login", body={"login": email, "password": "wrong"})
            self.assertEqual(c_bad, 401)

            c_ok, _, raw_ok = self._raw("POST", "/api/v1/auth/login", body={"login": email, "password": "1234"})
            self.assertEqual(c_ok, 200, f"Echec connexion 1234 pour {email}")
            data = json.loads(raw_ok.decode("utf-8"))
            uid = data["user"]["id"]
            uuid.UUID(uid)
            self.assertNotIn(uid, seen_uuids)
            seen_uuids.add(uid)
            self.assertIn("platform_admin", data["user"]["roles"])
            self.assertIn("finops_admin", data["user"]["roles"])
            self.assertIn("compliance_officer", data["user"]["roles"])

            tok = data["access_token"]
            c_t, _, raw_t = self._raw("GET", "/api/v1/tenants", token=tok)
            self.assertEqual(c_t, 200)
            tenants = json.loads(raw_t.decode("utf-8"))["tenants"]
            self.assertGreaterEqual(len(tenants), 3)

        realm = json.loads((ROOT / "infra/data/keycloak/realm-clia-saas.json").read_text(encoding="utf-8"))
        kc_emails = {u["username"].lower() for u in realm.get("users", [])}
        for email in STUDENT_EMAILS:
            self.assertIn(email, kc_emails, f"Etudiant absent de realm-clia-saas.json : {email}")

    def test_head_requests_for_uptimerobot_and_dynamic_drift_html(self) -> None:
        for route in ("/", "/demo", "/3d", "/drift", "/healthz"):
            code, hdrs, raw = self._raw("HEAD", route)
            self.assertEqual(code, 200, f"HEAD {route} doit repondre 200 (UptimeRobot anti-veille Render Free)")
            self.assertEqual(raw, b"")
            self.assertIn("content-type", hdrs)

        code_forb, _, _ = self._raw("HEAD", "/storage/societe-ee/secret.pdf")
        self.assertEqual(code_forb, 403)

        code_d, hdrs_d, raw_d = self._raw("GET", "/drift")
        self.assertEqual(code_d, 200)
        self.assertIn("text/html", hdrs_d.get("content-type", ""))
        self.assertIn("Data Drift", raw_d.decode("utf-8"))

    def test_render_free_blueprint_local_server_and_hf_rollback(self) -> None:
        req_path = ROOT / "requirements.txt"
        self.assertTrue(req_path.exists(), "requirements.txt racine requis par Render Free.")
        req_txt = req_path.read_text(encoding="utf-8")
        for pkg in ("numpy", "scipy", "pandas", "scikit-learn", "pyyaml", "jsonschema", "pdfminer.six"):
            self.assertIn(pkg, req_txt)

        render_path = ROOT / "render.yaml"
        self.assertTrue(render_path.exists(), "render.yaml racine manquant pour Render Free.")
        blueprint = yaml.safe_load(render_path.read_text(encoding="utf-8"))
        self.assertIn("services", blueprint)
        svc = blueprint["services"][0]
        self.assertEqual(svc["type"], "web")
        self.assertEqual(svc["runtime"], "python")
        self.assertEqual(svc["plan"], "free")
        self.assertEqual(svc["healthCheckPath"], "/healthz")
        self.assertIn("0.0.0.0", svc["startCommand"])
        self.assertIn("$PORT", svc["startCommand"])
        env_keys = {e["key"]: e for e in svc.get("envVars", [])}
        self.assertTrue(env_keys["CLIA_JWT_SECRET"]["generateValue"])
        self.assertTrue(env_keys["CLIA_PRESIGN_SECRET"]["generateValue"])

        ps_launcher = ROOT / "scripts/start_local_server.ps1"
        self.assertTrue(ps_launcher.exists(), "scripts/start_local_server.ps1 manquant.")
        ps_txt = ps_launcher.read_text(encoding="utf-8")
        self.assertIn("0.0.0.0", ps_txt)
        self.assertIn("local_server.py", ps_txt)

        # Rollback Hugging Face Spaces verifie (tout en conservant services/api-gateway/Dockerfile)
        self.assertFalse((ROOT / "Dockerfile").exists(), "Dockerfile racine HF Spaces doit etre retire.")
        self.assertFalse((ROOT / "deploy/hf-space/README.md").exists(), "deploy/hf-space/README.md doit etre retire.")
        self.assertFalse((ROOT / ".github/workflows/deploy-hf-space.yml").exists(), "deploy-hf-space.yml doit etre retire.")
        self.assertFalse((ROOT / "scripts/deploy_hf_space.py").exists(), "scripts/deploy_hf_space.py doit etre retire.")
        self.assertTrue((ROOT / "services/api-gateway/Dockerfile").exists())


if __name__ == "__main__":
    unittest.main()
