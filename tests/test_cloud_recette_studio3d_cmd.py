"""Tests TDD — Endpoints d'audit Cloud 18/18, /recette-cloud, CORS & Studio 3D CMD."""

from __future__ import annotations

import http.client
import importlib.util
import json
import sys
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_local_server():
    spec = importlib.util.spec_from_file_location("clia_local_srv_recette", ROOT / "services/api-gateway/local_server.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["clia_local_srv_recette"] = mod
    spec.loader.exec_module(mod)
    return mod


class TestCloudRecette18AndStudio3DCmd(unittest.TestCase):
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
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=90)
        try:
            conn.request(method, path, body=payload, headers=headers)
            resp = conn.getresponse()
            raw = resp.read()
            return resp.status, {k.lower(): v for k, v in resp.getheaders()}, raw
        finally:
            conn.close()

    def _login(self, login: str, password: str = "1234") -> str:
        code, _, raw = self._raw("POST", "/api/v1/auth/login", body={"login": login, "password": password})
        self.assertEqual(code, 200, f"Login echoue pour {login}")
        return json.loads(raw.decode("utf-8"))["access_token"]

    def test_five_recette_audit_endpoints_pass_and_expose_real_evidence(self) -> None:
        c1, h1, b1 = self._raw("GET", "/api/v1/recette/caas")
        self.assertEqual(c1, 200)
        self.assertEqual(h1.get("access-control-allow-origin"), "*")
        d1 = json.loads(b1.decode("utf-8"))
        self.assertTrue(d1["passed"])
        self.assertTrue(d1["rec_cl_01"]["passed"])
        self.assertTrue(d1["rec_cl_02"]["passed"])
        self.assertTrue(d1["rec_cl_03"]["passed"])
        self.assertEqual(len(d1["rec_cl_02"]["evidence"]["helm_charts"]), 6)

        c2, _, b2 = self._raw("GET", "/api/v1/recette/iac-policies")
        self.assertEqual(c2, 200)
        d2 = json.loads(b2.decode("utf-8"))
        self.assertTrue(d2["passed"])
        self.assertTrue(d2["rec_cl_05"]["evidence"]["rogue_pod_rejected"])
        self.assertGreaterEqual(len(d2["rec_cl_05"]["evidence"]["denials"]), 4)
        self.assertTrue(d2["rec_cl_06"]["evidence"]["cross_tenant_blocked"])

        c3, _, b3 = self._raw("GET", "/api/v1/recette/postgres-rls")
        self.assertEqual(c3, 200)
        d3 = json.loads(b3.decode("utf-8"))
        self.assertTrue(d3["passed"])
        self.assertEqual(len(d3["evidence"]["tables_forced_rls"]), 7)
        self.assertEqual(d3["evidence"]["unique_uuids"], 30)

        c4, _, b4 = self._raw("GET", "/api/v1/recette/storage-dr")
        self.assertEqual(c4, 200)
        d4 = json.loads(b4.decode("utf-8"))
        self.assertTrue(d4["passed"])
        self.assertEqual(len(d4["evidence"]["ilm_rules"]), 3)

        c5, _, b5 = self._raw("GET", "/api/v1/recette/devsecops")
        self.assertEqual(c5, 200)
        d5 = json.loads(b5.decode("utf-8"))
        self.assertTrue(d5["passed"])
        self.assertEqual(len(d5["rec_cl_18"]["evidence"]["ci_jobs"]), 5)
        self.assertEqual(d5["rec_cl_18"]["evidence"]["trivy_pinned_sha"], "a9c7b0f06e461e9d4b4d1711f154ee024b8d7ab8")

    def test_run_tdd_endpoint_rbac_and_live_execution(self) -> None:
        c_anon, _, _ = self._raw("POST", "/api/v1/recette/run-tdd", body={"full": False})
        self.assertEqual(c_anon, 401)

        sanae_tok = self._login("sanae.benali@societe-ee.ma")
        c_forb, _, _ = self._raw("POST", "/api/v1/recette/run-tdd", token=sanae_tok, body={"full": False})
        self.assertEqual(c_forb, 403)

        admin_tok = self._login("zaitouniabdel@gmail.com")
        c_ok, _, raw = self._raw("POST", "/api/v1/recette/run-tdd", token=admin_tok, body={"full": False})
        self.assertEqual(c_ok, 200)
        data = json.loads(raw.decode("utf-8"))
        self.assertTrue(data["passed"], f"Echec TDD live : {data}")
        self.assertGreaterEqual(data["tests_run"], 20)

    def test_cors_preflight_recette_route_and_studio3d_cmd_markers(self) -> None:
        c_opt, h_opt, _ = self._raw("OPTIONS", "/api/v1/recette/caas")
        self.assertEqual(c_opt, 204)
        self.assertEqual(h_opt.get("access-control-allow-origin"), "*")
        self.assertIn("Authorization", h_opt.get("access-control-allow-headers", ""))

        for route in ("/recette-cloud", "/cahier-recette-cloud.html"):
            c_h, _, _ = self._raw("HEAD", route)
            self.assertEqual(c_h, 200)
            c_g, hdrs, raw = self._raw("GET", route)
            self.assertEqual(c_g, 200)
            self.assertIn("text/html", hdrs.get("content-type", ""))
            txt = raw.decode("utf-8")
            self.assertIn("REC-CL-01", txt)
            self.assertIn("REC-CL-18", txt)
            self.assertIn("linkStudio3dCmd", txt)

        c_3d, _, raw_3d = self._raw("GET", "/3d-cloud")
        self.assertEqual(c_3d, 200)
        s3d = raw_3d.decode("utf-8")
        for marker in (
            "REC-CL-01",
            "REC-CL-10",
            "REC-CL-18",
            'id="cmd-drawer"',
            "executeCmdLine",
            "syncRecetteToStorage",
            "clia_cahier_recette_cloud_v1",
            "/api/v1/recette/caas",
            "/api/v1/recette/run-tdd",
            "/api/v1/recette/exec",
            "executeCmdBlock",
        ):
            self.assertIn(marker, s3d, f"Marqueur manquant dans cloud-3d-e2e.html : {marker}")

    def test_allowlisted_cli_exec_rbac_anti_injection_and_rec_cl_02_commands(self) -> None:
        c_cat, _, raw_cat = self._raw("GET", "/api/v1/recette/cli-catalog")
        self.assertEqual(c_cat, 200)
        cmds = json.loads(raw_cat.decode("utf-8"))["commands"]
        self.assertGreaterEqual(len(cmds), 12)

        # Zero-Trust RBAC : 401 anonyme, 403 tenant_user
        c_anon, _, _ = self._raw("POST", "/api/v1/recette/exec", body={"command": "helm list -A"})
        self.assertEqual(c_anon, 401)

        sanae_tok = self._login("sanae.benali@societe-ee.ma")
        c_user, _, _ = self._raw("POST", "/api/v1/recette/exec", token=sanae_tok, body={"command": "helm list -A"})
        self.assertEqual(c_user, 403)

        admin_tok = self._login("zaitouniabdel@gmail.com")

        # Anti-injection stricte : toute commande hors liste blanche -> 403
        for malicious in (
            "rm -rf /",
            "bash -c 'whoami'",
            "helm list -A; whoami",
            "kubectl delete ns platform-core",
            "docker run --rm alpine sh",
            "cat /etc/passwd",
        ):
            c_mal, _, _ = self._raw("POST", "/api/v1/recette/exec", token=admin_tok, body={"command": malicious})
            self.assertEqual(c_mal, 403, f"Injection non bloquee : {malicious}")

        # 1) bash infra/helm/install-platform.sh sans --confirm -> garde-fou dry_run_guard (200)
        c_inst, _, raw_inst = self._raw(
            "POST",
            "/api/v1/recette/exec",
            token=admin_tok,
            body={"command": "bash infra/helm/install-platform.sh"},
        )
        self.assertEqual(c_inst, 200)
        d_inst = json.loads(raw_inst.decode("utf-8"))
        self.assertTrue(d_inst["requires_confirm"])
        self.assertEqual(d_inst["mode"], "dry_run_guard")
        self.assertEqual(len(d_inst["audit_preview"]["helm_charts"]), 6)

        # 2) Les 3 commandes de controle REC-CL-02 repondent proprement en JSON structure
        for cmd_txt, exp_id in (
            ("helm list -A", "helm_list"),
            ("kubectl get secrets -n platform-core && kubectl get secrets -n platform-data", "kubectl_secrets_both"),
            ('docker stats --no-stream --format "table {{.Name}}\\t{{.MemUsage}}"', "docker_stats"),
        ):
            c_ok, _, raw_ok = self._raw(
                "POST",
                "/api/v1/recette/exec",
                token=admin_tok,
                body={"command": cmd_txt},
            )
            self.assertEqual(c_ok, 200, f"Echec 200 sur {cmd_txt}")
            d_ok = json.loads(raw_ok.decode("utf-8"))
            self.assertEqual(d_ok["id"], exp_id)
            self.assertEqual(d_ok["recette"], "REC-CL-02")
            self.assertIn("returncode", d_ok)
            self.assertIn("cluster_online", d_ok)


if __name__ == "__main__":
    unittest.main()
