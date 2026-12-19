"""Suite de tests empiriques Sprint 2/3 — ML FinOps (CLIA-22/23/24), DL/DLP ONNX (CLIA-19/20) & Observabilite (CLIA-27)."""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

import jsonschema
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def load_module(rel_path: str, module_name: str):
    spec = importlib.util.spec_from_file_location(module_name, ROOT / rel_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


class TestMLFinOpsPillars(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmpdir = tempfile.TemporaryDirectory()
        cls.tmp_path = Path(cls._tmpdir.name)
        gen = load_module("services/finops-ml/generate_synthetic_data.py", "clia_gen_s2")
        ts = gen.generate_finops_timeseries(days=60, seed=42)
        rfm = gen.generate_s3_rfm_objects(n_objects=600, seed=42)
        cls.finops_csv = cls.tmp_path / "finops_metrics_60d.csv"
        cls.rfm_csv = cls.tmp_path / "s3_objects_rfm.csv"
        gen.write_csv(cls.finops_csv, ts)
        gen.write_csv(cls.rfm_csv, rfm)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmpdir.cleanup()

    def test_noisy_neighbor_3_models_benchmark_meets_f1_target(self) -> None:
        bench = load_module("services/finops-ml/noisy_neighbor_benchmark.py", "clia_nn_bench")
        report = bench.run_noisy_neighbor_benchmark(self.finops_csv, seed=42)
        self.assertEqual(set(report["models"].keys()), {"isolation_forest", "lof", "autoencoder_onnx"})
        self.assertIn(report["promoted_model"], report["models"])
        self.assertGreaterEqual(report["promoted_f1"], 0.85)
        self.assertGreaterEqual(report["promoted_pr_auc"], 0.85)

    def test_finops_j30_forecast_and_rightsizing_meets_mape_target(self) -> None:
        fc = load_module("services/finops-ml/forecast_and_rightsizing.py", "clia_fc")
        result = fc.run_finops_forecast(self.finops_csv, horizon_days=30)
        self.assertEqual(set(result["tenants"].keys()), {"societe-ee", "telecom-a", "restaurant-b"})
        self.assertLessEqual(result["avg_backtest_mape_pct"], 15.0)
        for tenant_fc in result["tenants"].values():
            low, high = tenant_fc["confidence_interval_90"]
            self.assertLessEqual(low, tenant_fc["predicted_cost_usd"])
            self.assertLessEqual(tenant_fc["predicted_cost_usd"], high)
            self.assertEqual(len(tenant_fc["daily_forecast"]), 30)
            self.assertIn("cpu_request", tenant_fc["recommended_rightsizing"]["opentofu_diff"])

    def test_s3_tiering_ml_achieves_positive_savings_and_auc(self) -> None:
        tier = load_module("services/finops-ml/s3_tiering_ml.py", "clia_s3_tier")
        report = tier.run_s3_tiering_pipeline(self.rfm_csv, seed=42)
        self.assertGreaterEqual(report["model_metrics"]["roc_auc"], 0.80)
        self.assertGreaterEqual(report["estimated_saving_pct"], 25.0)
        self.assertEqual(set(report["per_tenant_summary"].keys()), {"societe-ee", "telecom-a", "restaurant-b"})
        self.assertGreater(report["tier_distribution_objects"]["cold"], 0)
        self.assertGreater(report["tier_distribution_objects"]["hot"], 0)


class TestDeepLearningAndDLPPillars(unittest.TestCase):
    def test_dlp_multimodal_rgpd_09_08_pii_and_quarantine(self) -> None:
        dlp = load_module("services/dl-multimodal/dlp_multimodal.py", "clia_dlp")
        # Facture scannee contenant CIN marocaine, IBAN MA et email (RGPD / Loi 09-08)
        res_c3 = dlp.classify_multimodal_document(
            tenant_id="finance",
            filename="facture_scan_2026.png",
            mime_type="image/png",
            extracted_text="",
            ocr_text="Client CIN AB123456 IBAN MA64011519000001205000534921 contact client@acme.ma tel +212612345678",
            visual_tags=["facture"],
        )
        self.assertEqual(res_c3["modality"], "image_ocr_clip")
        self.assertEqual(res_c3["sensitivity_level"], "C3")
        self.assertTrue(res_c3["quarantined"])
        self.assertEqual(res_c3["remediation_action"], "QUARANTINE")
        self.assertEqual(res_c3["target_bucket"], "tenant-finance-quarantine")
        self.assertTrue({"CIN_MAROC", "RIB_IBAN", "PHONE_MA", "EMAIL"}.issubset(set(res_c3["pii_types"])))

        redacted = dlp.redact_pii("CIN AB123456 email test@example.com")
        self.assertNotIn("AB123456", redacted)
        self.assertIn("[REDACTED_CIN_MAROC]", redacted)
        self.assertIn("[REDACTED_EMAIL]", redacted)

        # Document propre -> classification facturation + extraction metadonnees comptables
        res_clean = dlp.classify_multimodal_document(
            tenant_id="societe-ee",
            filename="FAC-2026-1042_fournisseur.pdf",
            mime_type="application/pdf",
            extracted_text=(
                "Facture fournisseur FAC-2026-1042 ICE 001528941000042 "
                "Montant HT 50000 MAD TVA 20% Total TTC 60000 MAD bon de commande."
            ),
        )
        self.assertEqual(res_clean["remediation_action"], "STORE_CLASSIFIED")
        self.assertEqual(res_clean["domain_label"], "Facturation")
        self.assertEqual(res_clean["s3_tags"]["status"], "classified")
        self.assertEqual(res_clean["accounting_metadata"]["invoice_number"], "FAC-2026-1042")
        self.assertEqual(res_clean["accounting_metadata"]["ice_maroc"], "001528941000042")
        self.assertEqual(res_clean["accounting_metadata"]["amount_ttc"], 60000.0)
        self.assertFalse(res_clean["quarantined"])

        # Document ambigu -> routage HITL DL (confiance < 0.80)
        res_hitl = dlp.classify_multimodal_document(
            tenant_id="restaurant-b",
            filename="ticket_scan_flou.png",
            mime_type="image/png",
            extracted_text="",
            ocr_text="Scan caisse soir montant 420 MAD",
        )
        self.assertEqual(res_hitl["remediation_action"], "HITL_REVIEW")
        self.assertFalse(res_hitl["quarantined"])

    def test_onnx_int8_quantization_and_hitl_cloudevent(self) -> None:
        qmod = load_module("services/dl-multimodal/onnx_int8_hitl.py", "clia_onnx_hitl")
        bench = qmod.benchmark_fp32_vs_int8(runs=5, seed=42)
        self.assertGreaterEqual(bench["weight_memory_reduction_pct"], 70.0)
        self.assertGreaterEqual(bench["logit_cosine_fidelity"], 0.99)

        routing = qmod.evaluate_hitl_routing(
            tenant_id="finance",
            document_id="doc-99887766",
            bucket="tenant-finance-hot",
            object_key="ambiguous/note.pdf",
            class_probs={"C0": 0.20, "C1": 0.45, "C2": 0.25, "C3": 0.10},
        )
        self.assertTrue(routing["route_to_hitl"])
        hitl_schema = json.loads((ROOT / "contracts/cloudevents/dl-hitl-review.schema.json").read_text(encoding="utf-8"))
        jsonschema.validate(instance=routing["cloudevent"], schema=hitl_schema)


class TestGrafanaDashboardsAndEvidentlyDrift(unittest.TestCase):
    def test_grafana_3_dashboards_and_evidently_drift_detection(self) -> None:
        dashboards = sorted((ROOT / "observability/grafana/dashboards").glob("*.json"))
        self.assertEqual(len(dashboards), 3)
        uids = set()
        for df in dashboards:
            payload = json.loads(df.read_text(encoding="utf-8"))
            self.assertGreaterEqual(payload["schemaVersion"], 38)
            self.assertGreaterEqual(len(payload["panels"]), 4)
            uids.add(payload["uid"])
        self.assertEqual(len(uids), 3)

        gen = load_module("services/finops-ml/generate_synthetic_data.py", "clia_gen_drift")
        drift_mod = load_module("observability/evidently/drift_report.py", "clia_drift")
        df = pd.DataFrame(gen.generate_finops_timeseries(days=30, seed=42))
        mid = len(df) // 2
        ref_df = df.iloc[:mid].copy()
        cur_stable = df.iloc[mid:].copy()

        stable_report = drift_mod.evaluate_data_drift(ref_df, cur_stable)
        self.assertFalse(stable_report["dataset_drift_detected"])

        # Injection d'une derive severe (+90% CPU, throttling & cout)
        cur_drifted = cur_stable.copy()
        cur_drifted["cpu_used_cores"] = cur_drifted["cpu_used_cores"] * 1.9
        cur_drifted["cpu_throttling_ratio"] = (cur_drifted["cpu_throttling_ratio"] + 0.35).clip(upper=1.0)
        cur_drifted["hourly_cost_usd"] = cur_drifted["hourly_cost_usd"] * 1.85
        drifted_report = drift_mod.evaluate_data_drift(ref_df, cur_drifted)
        self.assertTrue(drifted_report["dataset_drift_detected"])
        html_out = drift_mod.render_drift_html(drifted_report)
        self.assertIn("DRIFT DETECTED", html_out)


if __name__ == "__main__":
    unittest.main()
