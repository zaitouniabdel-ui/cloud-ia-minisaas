"""Tests HTTP bout-en-bout live du Portail Multi-Locataires CLIA (Societe E&E, Telecom A, Restaurant B + Onboarding)."""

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
    spec = importlib.util.spec_from_file_location("clia_local_srv", ROOT / "services/api-gateway/local_server.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["clia_local_srv"] = mod
    spec.loader.exec_module(mod)
    return mod


class TestLiveHTTPGatewayMultiCompanyDemo(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.srv_mod = _load_local_server()
        cls.httpd = cls.srv_mod.create_server("127.0.0.1", 0)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

        cls.admin_jwt = cls.srv_mod.issue_dev_jwt(
            "societe-ee", "cc-platform-00", "admin@clia-platform.ma", ["platform_admin", "finops_admin", "compliance_officer"]
        )
        cls.ee_jwt = cls.srv_mod.issue_dev_jwt(
            "societe-ee", "cc-ee-01", "daf@societe-ee.ma", ["tenant_user", "finops_admin", "compliance_officer"]
        )
        cls.ee_junior_jwt = cls.srv_mod.issue_dev_jwt(
            "societe-ee", "cc-ee-01", "comptable@societe-ee.ma", ["tenant_user"]
        )
        cls.tel_jwt = cls.srv_mod.issue_dev_jwt(
            "telecom-a", "cc-tel-01", "facturation@telecom-a.ma", ["tenant_user", "compliance_officer"]
        )
        cls.resto_jwt = cls.srv_mod.issue_dev_jwt(
            "restaurant-b", "cc-resto-01", "gerant@restaurant-b.ma", ["tenant_user", "compliance_officer"]
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def _req(
        self,
        method: str,
        path: str,
        token: str | None = None,
        body: dict | None = None,
    ) -> tuple[int, dict | str]:
        headers = {"Content-Type": "application/json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        payload = json.dumps(body).encode("utf-8") if body is not None else None
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        try:
            conn.request(method, path, body=payload, headers=headers)
            resp = conn.getresponse()
            raw = resp.read().decode("utf-8")
            ctype = resp.getheader("Content-Type", "")
            parsed: dict | str = json.loads(raw) if "application/json" in ctype and raw else raw
            return resp.status, parsed
        finally:
            conn.close()

    def test_portals_health_tokens_and_401_without_jwt(self) -> None:
        code, demo_html = self._req("GET", "/demo")
        self.assertEqual(code, 200)
        self.assertIn("Facturation &amp; Comptabilité Multi-Locataires", str(demo_html))

        code, studio = self._req("GET", "/3d")
        self.assertEqual(code, 200)
        self.assertIn("Lancer TOUS les Tests Live (8/8)", str(studio))
        self.assertIn("DL-4", str(studio))
        self.assertIn("ML-4", str(studio))

        code, health = self._req("GET", "/healthz")
        self.assertEqual(code, 200)
        self.assertEqual(health["status"], "ok")

        code, _ = self._req("GET", "/api/v1/whoami")
        self.assertEqual(code, 401)

        code, toks = self._req("GET", "/api/v1/demo/tokens")
        self.assertEqual(code, 200)
        for key in ("societe-ee", "telecom-a", "restaurant-b", "platform_admin"):
            self.assertIn(key, toks)
        self.assertIn("users_by_tenant", toks)
        for tid in ("societe-ee", "telecom-a", "restaurant-b"):
            self.assertGreaterEqual(len(toks["users_by_tenant"][tid]), 2)

    def test_isolated_documents_dl_ingest_hitl_resolve_and_onnx_benchmark(self) -> None:
        # 1. Isolation stricte des documents pre-charges par societe
        code, ee_docs = self._req("GET", "/api/v1/documents", token=self.ee_jwt)
        self.assertEqual(code, 200)
        self.assertTrue(all(d["tenant_id"] == "societe-ee" for d in ee_docs["documents"]))

        code, resto_docs = self._req("GET", "/api/v1/documents", token=self.resto_jwt)
        self.assertEqual(code, 200)
        self.assertTrue(all(d["tenant_id"] == "restaurant-b" for d in resto_docs["documents"]))

        # 2. Facture propre Societe E&E -> STORE_CLASSIFIED + extraction comptable
        code, clean_res = self._req(
            "POST",
            "/api/v1/documents/ingest",
            token=self.ee_jwt,
            body={
                "filename": "FAC-2026-2055_ee.pdf",
                "mime_type": "application/pdf",
                "text": "Facture fournisseur FAC-2026-2055 ICE 001528941000042 Montant HT 72000 MAD TVA 20% Total TTC 86400 MAD.",
            },
        )
        self.assertEqual(code, 200)
        self.assertEqual(clean_res["remediation_action"], "STORE_CLASSIFIED")
        self.assertEqual(clean_res["accounting_metadata"]["amount_ttc"], 86400.0)
        self.assertEqual(clean_res["target_bucket"], "tenant-societe-ee-hot")

        # 3. Contrat PII Telecom A -> QUARANTINE C3 (Loi 09-08)
        code, q_res = self._req(
            "POST",
            "/api/v1/documents/ingest",
            token=self.tel_jwt,
            body={
                "filename": "contrat_abonne_pii.png",
                "mime_type": "image/png",
                "ocr_text": "Contrat CIN AB123456 IBAN MA64011519000001205000534921 Tel +212661223344",
                "visual_tags": ["contrat"],
            },
        )
        self.assertEqual(code, 200)
        self.assertTrue(q_res["quarantined"])
        self.assertEqual(q_res["target_bucket"], "tenant-telecom-a-quarantine")
        self.assertIn("[REDACTED_CIN_MAROC]", q_res["redacted_preview"])

        # 4. Ticket ambigu Restaurant B -> HITL_REVIEW + resolution humaine + blocage cross-tenant 403
        code, hitl_res = self._req(
            "POST",
            "/api/v1/documents/ingest",
            token=self.resto_jwt,
            body={
                "filename": "ticket_flou.png",
                "mime_type": "image/png",
                "ocr_text": "Scan caisse soir montant 420 MAD",
            },
        )
        self.assertEqual(code, 200)
        self.assertEqual(hitl_res["remediation_action"], "HITL_REVIEW")
        self.assertIsNotNone(hitl_res["hitl_cloudevent"])

        # E&E ne peut pas arbitrer le document HITL de Restaurant B (403)
        code, _ = self._req(
            "POST",
            f"/api/v1/hitl/{hitl_res['doc_id']}/resolve",
            token=self.ee_jwt,
            body={"decision": "APPROVED"},
        )
        self.assertEqual(code, 403)

        # Restaurant B arbitre son propre document (200)
        code, resolved = self._req(
            "POST",
            f"/api/v1/hitl/{hitl_res['doc_id']}/resolve",
            token=self.resto_jwt,
            body={"decision": "APPROVED", "final_label": "Facturation", "comment": "Valide gerant"},
        )
        self.assertEqual(code, 200)
        self.assertEqual(resolved["remediation_action"], "STORE_CLASSIFIED")

        # 5. Benchmark DL ONNX INT8 live
        code, bench = self._req("GET", "/api/v1/dl/benchmark", token=self.ee_jwt)
        self.assertEqual(code, 200)
        self.assertGreaterEqual(bench["weight_memory_reduction_pct"], 70.0)
        self.assertGreaterEqual(bench["logit_cosine_fidelity"], 0.99)

    def test_dynamic_onboarding_finops_ml_noisy_neighbor_drift_and_chaos(self) -> None:
        # 1. Onboarding refuse a un simple tenant (403) mais accepte pour platform_admin (200)
        code, _ = self._req(
            "POST",
            "/api/v1/tenants/onboard",
            token=self.resto_jwt,
            body={"tenant_id": "cabinet-audit-c", "name": "Cabinet Audit C", "cost_center": "cc-audit-01"},
        )
        self.assertEqual(code, 403)

        code, ob = self._req(
            "POST",
            "/api/v1/tenants/onboard",
            token=self.admin_jwt,
            body={
                "tenant_id": "cabinet-audit-c",
                "name": "Cabinet Audit C",
                "sector": "Audit & Expertise Comptable",
                "cost_center": "cc-audit-01",
                "monthly_budget_usd": 15.0,
            },
        )
        self.assertEqual(code, 200)
        self.assertEqual(ob["status"], "PROVISIONED")
        audit_jwt = ob["demo_jwt"]

        # Nouveau locataire totalement isole (0 document, acces 200 a son propre contexte, 403 sur societe-ee)
        code, audit_docs = self._req("GET", "/api/v1/documents", token=audit_jwt)
        self.assertEqual(code, 200)
        self.assertEqual(audit_docs["count"], 0)

        code, _ = self._req("GET", "/api/v1/tenants/societe-ee/context", token=audit_jwt)
        self.assertEqual(code, 403)

        code, audit_fc = self._req("GET", "/api/v1/tenants/cabinet-audit-c/finops/forecast", token=audit_jwt)
        self.assertEqual(code, 200)
        self.assertEqual(audit_fc["tenant_id"], "cabinet-audit-c")

        # 2. Forecast FinOps cross-tenant bloque (403) vs propre tenant (200)
        code, _ = self._req("GET", "/api/v1/tenants/telecom-a/finops/forecast", token=self.resto_jwt)
        self.assertEqual(code, 403)

        code, tel_fc = self._req("GET", "/api/v1/tenants/telecom-a/finops/forecast", token=self.tel_jwt)
        self.assertEqual(code, 200)
        self.assertEqual(tel_fc["tenant_id"], "telecom-a")
        self.assertEqual(len(tel_fc["daily_forecast"]), 30)
        self.assertIn("s3_tiering_summary", tel_fc)

        # 3. Vue FinOps consolidee (403 pour resto viewer, 200 pour platform_admin)
        code, _ = self._req("GET", "/api/v1/finops/overview", token=self.resto_jwt)
        self.assertEqual(code, 403)

        code, ov = self._req("GET", "/api/v1/finops/overview", token=self.admin_jwt)
        self.assertEqual(code, 200)
        self.assertGreaterEqual(ov["total_tenants"], 4)

        # 4. Simulation Noisy Neighbor sur Telecom A + Data Drift (+90%) + Chaos 4/4
        code, sim = self._req(
            "POST",
            "/api/v1/finops/simulate-noisy-neighbor",
            token=self.admin_jwt,
            body={"target_tenant_id": "telecom-a", "anomaly_type": "NOISY_NEIGHBOR_CPU"},
        )
        self.assertEqual(code, 200)
        self.assertTrue(sim["cloudevent_valid"])
        self.assertTrue(all(n["status"] == "ISOLATED_STABLE" for n in sim["neighbor_isolation_status"]))

        code, drift = self._req("GET", "/api/v1/finops/drift?inject_drift=true", token=self.admin_jwt)
        self.assertEqual(code, 200)
        self.assertTrue(drift["dataset_drift_detected"])

        code, audit = self._req("GET", "/api/v1/chaos/audit")
        self.assertEqual(code, 200)
        self.assertEqual(audit["total_scenarios"], 4)
        self.assertTrue(audit["all_passed"])

    def test_realtime_collaboration_sse_rbac_and_finops_autocontrol(self) -> None:
        # 1. Flux SSE strictement authentifie (401 sans token, 200 text/event-stream avec JWT)
        code, _ = self._req("GET", "/api/v1/events/stream?once=1")
        self.assertEqual(code, 401)

        code, sse_body = self._req("GET", f"/api/v1/events/stream?once=1&token={self.ee_junior_jwt}")
        self.assertEqual(code, 200)
        self.assertIn("event: connected", str(sse_body))
        self.assertIn('"tenant_id": "societe-ee"', str(sse_body))

        # 2. Collaboration intra-equipe : commentaire par le Comptable, vu par le DAF, bloque cross-tenant (403)
        code, ee_docs = self._req("GET", "/api/v1/documents", token=self.ee_junior_jwt)
        self.assertEqual(code, 200)
        target_doc = next(d for d in ee_docs["documents"] if d["remediation_action"] == "STORE_CLASSIFIED")
        doc_id = target_doc["doc_id"]

        code, cmt_res = self._req(
            "POST",
            f"/api/v1/documents/{doc_id}/comments",
            token=self.ee_junior_jwt,
            body={"text": "@Karim TVA 20% verifiee sur facture fournisseur E&E"},
        )
        self.assertEqual(code, 200)
        self.assertEqual(cmt_res["comment"]["author_sub"], "comptable@societe-ee.ma")

        # Cross-tenant (Restaurant B) bloque sur commentaire (403)
        code, _ = self._req(
            "POST",
            f"/api/v1/documents/{doc_id}/comments",
            token=self.resto_jwt,
            body={"text": "Tentative cross-tenant"},
        )
        self.assertEqual(code, 403)

        # Le DAF E&E voit la notification de commentaire ; Restaurant B ne voit aucune notification E&E
        code, ee_notifs = self._req("GET", "/api/v1/notifications", token=self.ee_jwt)
        self.assertEqual(code, 200)
        self.assertTrue(any(n["event_type"] == "comment_added" for n in ee_notifs["notifications"]))

        code, resto_notifs = self._req("GET", "/api/v1/notifications", token=self.resto_jwt)
        self.assertEqual(code, 200)
        self.assertTrue(all(n["tenant_id"] == "restaurant-b" for n in resto_notifs["notifications"]))

        # 3. Separation RBAC validation comptable (403 Comptable junior vs 200 DAF)
        code, _ = self._req("POST", f"/api/v1/documents/{doc_id}/validate", token=self.ee_junior_jwt, body={})
        self.assertEqual(code, 403)

        code, val_doc = self._req("POST", f"/api/v1/documents/{doc_id}/validate", token=self.ee_jwt, body={})
        self.assertEqual(code, 200)
        self.assertEqual(val_doc["accounting_status"], "VALIDEE_COMPTA")
        self.assertEqual(val_doc["validated_by"], "daf@societe-ee.ma")

        # 4. Controle deterministe FinOps ML (Right-Sizing OpenTofu & Tiering S3 ILM)
        code, fc_before = self._req("GET", "/api/v1/tenants/societe-ee/finops/forecast", token=self.ee_jwt)
        self.assertEqual(code, 200)
        cost_before = float(fc_before["predicted_cost_usd"])

        # Refuse pour Comptable junior (403) et pour un autre locataire (403)
        code, _ = self._req(
            "POST",
            "/api/v1/tenants/societe-ee/finops/apply-rightsizing",
            token=self.ee_junior_jwt,
            body={"autopilot": True},
        )
        self.assertEqual(code, 403)

        code, _ = self._req(
            "POST",
            "/api/v1/tenants/societe-ee/finops/apply-rightsizing",
            token=self.resto_jwt,
            body={"autopilot": True},
        )
        self.assertEqual(code, 403)

        # Applique par le DAF E&E (200) -> quotas & cout J+30 mis a jour en direct
        code, rs_res = self._req(
            "POST",
            "/api/v1/tenants/societe-ee/finops/apply-rightsizing",
            token=self.ee_jwt,
            body={"autopilot": True},
        )
        self.assertEqual(code, 200)
        self.assertEqual(rs_res["status"], "APPLIED")
        self.assertTrue(rs_res["forecast"]["finops_control"]["rightsizing_applied"])
        self.assertLess(float(rs_res["forecast"]["predicted_cost_usd"]), cost_before)
        self.assertIn(rs_res["applied_quotas"]["cpu_request"], rs_res["updated_opentofu_hcl"])

        # Application du Tiering S3 ILM par le DAF E&E (200)
        code, s3_res = self._req("POST", "/api/v1/tenants/societe-ee/finops/apply-s3-tiering", token=self.ee_jwt, body={})
        self.assertEqual(code, 200)
        self.assertEqual(s3_res["status"], "ILM_APPLIED")
        self.assertGreaterEqual(s3_res["objects_transitioned_live"], 1)
        self.assertTrue(s3_res["finops_control"]["s3_tiering_applied"])

        code, ee_notifs_after = self._req("GET", "/api/v1/notifications", token=self.ee_jwt)
        ev_types = {n["event_type"] for n in ee_notifs_after["notifications"]}
        self.assertIn("rightsizing_applied", ev_types)
        self.assertIn("s3_tiering_applied", ev_types)


if __name__ == "__main__":
    unittest.main()
