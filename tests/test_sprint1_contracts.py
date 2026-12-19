"""Suite de tests automatises Sprint 1 — Validation IaC, Kyverno, RLS, CloudEvents, JWT & FinOps."""

from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parent.parent


def load_module(rel_path: str, module_name: str):
    spec = importlib.util.spec_from_file_location(module_name, ROOT / rel_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


class TestSprint1InfrastructureAndPolicies(unittest.TestCase):
    def test_k3d_cluster_config_valid(self) -> None:
        cfg = yaml.safe_load((ROOT / "infra/k3d/cluster-config.yaml").read_text(encoding="utf-8"))
        self.assertEqual(cfg["kind"], "Simple")
        self.assertEqual(cfg["metadata"]["name"], "clia-minisaas")
        self.assertEqual(cfg["servers"], 1)
        self.assertGreaterEqual(cfg["agents"], 2)

    def test_opentofu_tenant_module_contains_isolation_primitives(self) -> None:
        tf_text = (ROOT / "infra/opentofu/modules/tenant/main.tf").read_text(encoding="utf-8")
        for resource in (
            'resource "kubernetes_namespace"',
            'resource "kubernetes_resource_quota"',
            'resource "kubernetes_limit_range"',
            'resource "kubernetes_network_policy"',
            '"finops.cloud/tenant"',
            '"finops.cloud/cost-center"',
            "automount_service_account_token = false",
        ):
            self.assertIn(resource, tf_text)

    def test_kyverno_policies_are_valid_and_enforced(self) -> None:
        policy_files = sorted((ROOT / "infra/kyverno").glob("*.yaml"))
        self.assertEqual(len(policy_files), 3)
        for pf in policy_files:
            doc = yaml.safe_load(pf.read_text(encoding="utf-8"))
            self.assertEqual(doc["kind"], "ClusterPolicy")
            self.assertEqual(doc["spec"]["validationFailureAction"], "Enforce")
            self.assertTrue(doc["spec"]["rules"])

    def test_prometheus_finops_rules_valid(self) -> None:
        doc = yaml.safe_load((ROOT / "observability/prometheus/finops-rules.yaml").read_text(encoding="utf-8"))
        self.assertEqual(doc["kind"], "PrometheusRule")
        group_names = {g["name"] for g in doc["spec"]["groups"]}
        self.assertIn("clia.finops.recording", group_names)
        self.assertIn("clia.finops.alerts", group_names)

    def test_api_gateway_dockerfile_nonroot_and_pinned(self) -> None:
        df = (ROOT / "services/api-gateway/Dockerfile").read_text(encoding="utf-8")
        self.assertNotIn(":latest", df)
        self.assertIn("USER 10001:10001", df)
        self.assertIn("HEALTHCHECK", df)

    def test_github_actions_ci_workflow_valid(self) -> None:
        ci = yaml.safe_load((ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8"))
        self.assertIn("jobs", ci)
        required_jobs = {
            "lint-and-contracts",
            "opentofu-validate",
            "trivy-iac-security",
            "docker-build-and-scan",
            "jira-smart-commit-check",
        }
        self.assertTrue(required_jobs.issubset(set(ci["jobs"].keys())))
        self.assertEqual(ci["permissions"]["contents"], "read")

    def test_helm_values_zero_trust_finops_and_ram_budget(self) -> None:
        helm_files = sorted((ROOT / "infra/helm").glob("values-*.yaml"))
        self.assertEqual(len(helm_files), 6)

        def parse_mib(value: str) -> int:
            if value.endswith("Gi"):
                return int(float(value[:-2]) * 1024)
            if value.endswith("Mi"):
                return int(value[:-2])
            raise ValueError(f"Unsupported memory unit: {value}")

        def collect_resources(obj: object, reqs: list[int], lims: list[int]) -> None:
            if isinstance(obj, dict):
                if "requests" in obj and "limits" in obj and isinstance(obj["requests"], dict) and isinstance(obj["limits"], dict):
                    if "memory" in obj["requests"]:
                        reqs.append(parse_mib(str(obj["requests"]["memory"])))
                    if "memory" in obj["limits"]:
                        lims.append(parse_mib(str(obj["limits"]["memory"])))
                for v in obj.values():
                    collect_resources(v, reqs, lims)
            elif isinstance(obj, list):
                for item in obj:
                    collect_resources(item, reqs, lims)

        total_req_mib = 0
        total_lim_mib = 0
        for hf in helm_files:
            raw = hf.read_text(encoding="utf-8")
            doc = yaml.safe_load(raw)
            self.assertIsInstance(doc, dict)
            self.assertNotIn(":latest", raw)
            self.assertIn("finops.cloud/tenant", raw)
            self.assertIn("finops.cloud/cost-center", raw)
            self.assertIn("runAsNonRoot: true", raw)
            reqs: list[int] = []
            lims: list[int] = []
            collect_resources(doc, reqs, lims)
            self.assertGreater(len(reqs), 0, f"Missing memory requests in {hf.name}")
            self.assertGreater(len(lims), 0, f"Missing memory limits in {hf.name}")
            total_req_mib += sum(reqs)
            total_lim_mib += sum(lims)

        # La couche plateforme doit rester <= 2.5 GiB requests et <= 5.0 GiB limits pour tenir dans 12 GiB avec l'IA
        self.assertLessEqual(total_req_mib, 2560)
        self.assertLessEqual(total_lim_mib, 5120)

    def test_keycloak_realm_exports_tenant_and_cost_center_mappers(self) -> None:
        realm = json.loads((ROOT / "infra/data/keycloak/realm-clia-saas.json").read_text(encoding="utf-8"))
        self.assertEqual(realm["realm"], "clia-saas")
        groups = {g["name"] for g in realm["groups"]}
        self.assertTrue(
            {"tenant-societe-ee", "tenant-telecom-a", "tenant-restaurant-b", "tenant-cabinet-audit-c"}.issubset(groups)
        )
        mappers = {m["config"]["claim.name"] for m in realm["clients"][0]["protocolMappers"]}
        self.assertEqual(mappers, {"tenant_id", "cost_center"})

    def test_tenant_filebrowser_manifest_zero_trust_and_64mi(self) -> None:
        for rel_path, expected_ns in (
            ("infra/helm/tenant-filebrowser-template.yaml", "tenant-finance"),
            ("infra/helm/tenant-tech-filebrowser.yaml", "tenant-tech"),
        ):
            docs = list(yaml.safe_load_all((ROOT / rel_path).read_text(encoding="utf-8")))
            self.assertEqual(len(docs), 3)
            dep = docs[0]
            self.assertEqual(dep["kind"], "Deployment")
            self.assertEqual(dep["metadata"]["namespace"], expected_ns)
            pod_spec = dep["spec"]["template"]["spec"]
            self.assertFalse(pod_spec["automountServiceAccountToken"])
            self.assertTrue(pod_spec["securityContext"]["runAsNonRoot"])
            ctr = pod_spec["containers"][0]
            self.assertNotIn(":latest", ctr["image"])
            self.assertEqual(ctr["resources"]["requests"]["memory"], "64Mi")
            self.assertTrue(ctr["securityContext"]["readOnlyRootFilesystem"])

    def test_minio_ilm_policy_and_cloudflare_r2_script(self) -> None:
        ilm = json.loads((ROOT / "infra/data/minio/ilm-policy.json").read_text(encoding="utf-8"))
        rule_ids = {r["ID"] for r in ilm["Rules"]}
        self.assertTrue({"clia-ml-tiering-warm", "clia-ml-tiering-cold"}.issubset(rule_ids))
        r2_sh = (ROOT / "infra/data/minio/sync-cloudflare-r2.sh").read_text(encoding="utf-8")
        self.assertIn("r2.cloudflarestorage.com", r2_sh)
        self.assertIn("DRY_RUN", r2_sh)

    def test_devcontainer_codespaces_config_valid(self) -> None:
        dev = json.loads((ROOT / ".devcontainer/devcontainer.json").read_text(encoding="utf-8"))
        self.assertIn("python:3.11", dev["image"])
        self.assertIn("ghcr.io/devcontainers/features/docker-in-docker:2", dev["features"])
        self.assertEqual(dev["forwardPorts"], [8000, 8787])
        self.assertIn("post-create.sh", dev["postCreateCommand"])
        script = (ROOT / ".devcontainer/post-create.sh").read_text(encoding="utf-8")
        for tool in ("scikit-learn", "kubectl", "k3d", "helm", "tofu"):
            self.assertIn(tool, script)
        self.assertTrue((ROOT / ".devcontainer/start-demo.sh").exists())
        self.assertTrue((ROOT / "docs/index.html").exists())


class TestSprint1DataAndContracts(unittest.TestCase):
    def test_postgres_rls_enabled_and_forced_on_all_tenant_tables(self) -> None:
        sql = (ROOT / "infra/data/postgres/01_schema_rls.sql").read_text(encoding="utf-8")
        for table in ("documents", "hitl_reviews", "s3_access_events", "finops_forecasts"):
            self.assertRegex(sql, rf"ALTER TABLE {table}\s+ENABLE ROW LEVEL SECURITY;")
            self.assertRegex(sql, rf"ALTER TABLE {table}\s+FORCE\s+ROW LEVEL SECURITY;")
        self.assertIn("current_setting('app.current_tenant', true)", sql)

    def test_rabbitmq_definitions_have_dlx_and_dlq(self) -> None:
        defs = json.loads((ROOT / "infra/data/rabbitmq/definitions.json").read_text(encoding="utf-8"))
        exchanges = {e["name"] for e in defs["exchanges"]}
        queues = {q["name"]: q for q in defs["queues"]}
        self.assertIn("clia.events", exchanges)
        self.assertIn("clia.dlx", exchanges)
        self.assertIn("clia.dlq", queues)
        for qname in ("dl.ingest", "dl.hitl.review", "finops.anomalies"):
            self.assertEqual(queues[qname]["arguments"]["x-dead-letter-exchange"], "clia.dlx")

    def test_cloudevents_schemas_accept_valid_and_reject_invalid_payloads(self) -> None:
        doc_schema = json.loads((ROOT / "contracts/cloudevents/doc-uploaded.schema.json").read_text(encoding="utf-8"))
        valid_doc = {
            "specversion": "1.0",
            "id": "evt-12345678",
            "source": "minio://tenant-finance-hot",
            "type": "clia.doc.uploaded.v1",
            "time": "2026-12-05T14:22:10Z",
            "datacontenttype": "application/json",
            "data": {
                "tenant_id": "finance",
                "cost_center": "cc-fin-01",
                "bucket": "tenant-finance-hot",
                "object_key": "reports/q4.pdf",
                "etag": "abcdef0123456789",
                "size_bytes": 102400,
                "mime_type": "application/pdf",
                "uploader_sub": "oidc|fin-01",
            },
        }
        jsonschema.validate(instance=valid_doc, schema=doc_schema)

        invalid_doc = dict(valid_doc, data={**valid_doc["data"], "tenant_id": "INVALID TENANT!"})
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=invalid_doc, schema=doc_schema)

        hitl_schema = json.loads((ROOT / "contracts/cloudevents/dl-hitl-review.schema.json").read_text(encoding="utf-8"))
        valid_hitl = {
            "specversion": "1.0",
            "id": "evt-hitl-1234",
            "source": "clia://dl-worker",
            "type": "clia.dl.hitl.review.v1",
            "time": "2026-12-05T14:30:00Z",
            "datacontenttype": "application/json",
            "data": {
                "tenant_id": "finance",
                "document_id": "doc-12345678",
                "bucket": "tenant-finance-hot",
                "object_key": "notes/ambigu.pdf",
                "predicted_label": "C1",
                "confidence_score": 0.62,
                "normalized_entropy": 0.71,
                "reason": "LOW_CONFIDENCE",
            },
        }
        jsonschema.validate(instance=valid_hitl, schema=hitl_schema)

        invalid_hitl = dict(valid_hitl, data={**valid_hitl["data"], "confidence_score": 1.5})
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=invalid_hitl, schema=hitl_schema)

        anomaly_schema = json.loads((ROOT / "contracts/cloudevents/finops-anomaly.schema.json").read_text(encoding="utf-8"))
        valid_anomaly = {
            "specversion": "1.0",
            "id": "evt-anom-87654321",
            "source": "clia://finops-ml",
            "type": "clia.finops.anomaly.v1",
            "time": "2026-12-05T15:00:00Z",
            "datacontenttype": "application/json",
            "data": {
                "tenant_id": "tech",
                "cost_center": "cc-tech-01",
                "anomaly_type": "NOISY_NEIGHBOR_CPU",
                "model_name": "autoencoder_onnx",
                "anomaly_score": 4.82,
                "severity": "CRITICAL",
                "metrics_snapshot": {
                    "cpu_throttling_ratio": 0.64,
                    "ram_working_set_pct": 78.5,
                    "s3_put_ops_per_min": 42.0,
                    "hourly_cost_usd": 0.042,
                },
            },
        }
        jsonschema.validate(instance=valid_anomaly, schema=anomaly_schema)

        invalid_anomaly = dict(valid_anomaly, data={**valid_anomaly["data"], "model_name": "unknown_model"})
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=invalid_anomaly, schema=anomaly_schema)


class TestSprint1AuthAndFinOpsGenerator(unittest.TestCase):
    def test_jwt_tenant_extraction_and_cross_tenant_block(self) -> None:
        auth = load_module("services/api-gateway/app/auth.py", "clia_auth")
        ctx = auth.extract_tenant_context(
            {
                "sub": "user-fin-01",
                "tenant_id": "finance",
                "cost_center": "cc-fin-01",
                "realm_access": {"roles": ["tenant_user"]},
            }
        )
        self.assertEqual(ctx.tenant_id, "finance")
        auth.assert_tenant_match(ctx, "finance")
        with self.assertRaises(auth.TenantAuthError):
            auth.assert_tenant_match(ctx, "tech")

        with self.assertRaises(auth.TenantAuthError):
            auth.extract_tenant_context({"sub": "u1", "tenant_id": "BAD SLUG", "cost_center": "cc-1"})

    def test_synthetic_finops_and_s3_rfm_generator(self) -> None:
        gen = load_module("services/finops-ml/generate_synthetic_data.py", "finops_gen")
        ts = gen.generate_finops_timeseries(days=60, seed=42)
        self.assertEqual(len(ts), 60 * 24 * 3)
        self.assertEqual({r["tenant_id"] for r in ts}, {"societe-ee", "telecom-a", "restaurant-b"})
        anomalies = [r for r in ts if r["is_anomaly"] == 1]
        self.assertGreater(len(anomalies), 45)

        rfm = gen.generate_s3_rfm_objects(n_objects=300, seed=42)
        self.assertEqual(len(rfm), 300)
        self.assertEqual({r["tenant_id"] for r in rfm}, {"societe-ee", "telecom-a", "restaurant-b"})
        tiers = {r["recommended_tier"] for r in rfm}
        self.assertEqual(tiers, {"hot", "warm", "cold"})


if __name__ == "__main__":
    unittest.main()
