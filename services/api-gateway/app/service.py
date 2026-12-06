"""Couche metier unifiee de l'API Gateway CLIA (Section 5.4 du Cahier des Charges).

Relie directement les 3 piliers IA :
- Deep Learning Multimodal, DLP PII (RGPD / Loi 09-08) & RAG Hybride Multi-Tenant
- IA Agentique Gouvernee (MCP Zero-Trust, PromptShield OWASP LLM01, Porte HITL, Pont Jira Free)
- Machine Learning FinOps Predictif (Prevision J+30, Right-Sizing OpenTofu & Tiering S3 RFM)
"""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import uuid
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]


def _load_service_module(rel_path: str, module_name: str):
    if module_name in sys.modules:
        return sys.modules[module_name]
    agentic_dir = str(ROOT / "services/agentic-orchestrator")
    if agentic_dir not in sys.path:
        sys.path.insert(0, agentic_dir)
    spec = importlib.util.spec_from_file_location(module_name, ROOT / rel_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


class CLIAGatewayService:
    """Service applicatif unifie executant en memoire tous les flux Section 5.4."""

    def __init__(self) -> None:
        self.dlp = _load_service_module("services/dl-rag/dlp_multimodal.py", "clia_svc_dlp")
        self.rag_mod = _load_service_module("services/dl-rag/hybrid_rag.py", "clia_svc_rag")
        self.mcp = _load_service_module("services/agentic-orchestrator/mcp_tools.py", "mcp_tools")
        self.orch_mod = _load_service_module("services/agentic-orchestrator/orchestrator.py", "orchestrator")
        self.gen = _load_service_module("services/finops-ml/generate_synthetic_data.py", "clia_svc_gen")
        self.fc = _load_service_module("services/finops-ml/forecast_and_rightsizing.py", "clia_svc_fc")
        self.tier = _load_service_module("services/finops-ml/s3_tiering_ml.py", "clia_svc_tier")
        self.chaos = _load_service_module("tests/chaos/run_all_scenarios.py", "clia_svc_chaos")

        self.rag_index = self.rag_mod.MultiTenantHybridRAGIndex(rrf_k=60)
        self._seed_initial_documents()

        registry = self.orch_mod.build_default_registry(
            rag_handler=lambda actor, args: self.rag_index.synthesize_grounded_answer(
                verified_tenant_id=actor.tenant_id,
                query=str(args.get("query", "")),
                top_k=int(args.get("top_k", 5)),
            ),
            finops_handler=lambda actor, _args: self.get_finops_forecast(actor.tenant_id),
        )
        self.orchestrator = self.orch_mod.GovernedAgenticOrchestrator(registry=registry)
        self._forecast_cache: dict[str, Any] | None = None
        self._tiering_cache: dict[str, Any] | None = None

    def _seed_initial_documents(self) -> None:
        self.rag_index.index_document(
            tenant_id="finance",
            doc_id="doc-fin-q4-seed",
            filename="bilan_q4_2026.pdf",
            pages=[
                (
                    4,
                    "Le bilan Q4 finance identifie trois risques budgetaires : derive stockage froid de 28 pourcent, "
                    "sur-allocation de 45 pourcent des quotas CPU et absence de compression archives comptables.",
                )
            ],
            quarantined=False,
        )
        self.rag_index.index_document(
            tenant_id="tech",
            doc_id="doc-tech-k3d-seed",
            filename="architecture_k3d.md",
            pages=[
                (
                    1,
                    "Architecture Kubernetes k3d multi-locataires : NetworkPolicy Default-Deny, "
                    "Kyverno Enforce, OpenTofu declaratif et budget 4.5 Go RAM pour la couche plateforme.",
                )
            ],
            quarantined=False,
        )

    def _ensure_finops_models(self) -> None:
        if self._forecast_cache is not None and self._tiering_cache is not None:
            return
        with tempfile.TemporaryDirectory() as tmp:
            fin_csv = Path(tmp) / "finops.csv"
            rfm_csv = Path(tmp) / "rfm.csv"
            self.gen.write_csv(fin_csv, self.gen.generate_finops_timeseries(days=45, seed=42))
            self.gen.write_csv(rfm_csv, self.gen.generate_s3_rfm_objects(n_objects=250, seed=42))
            self._forecast_cache = self.fc.run_finops_forecast(fin_csv, horizon_days=30)
            self._tiering_cache = self.tier.run_s3_tiering_pipeline(rfm_csv, seed=42)

    def ingest_document(
        self,
        tenant_id: str,
        filename: str,
        mime_type: str,
        text: str,
        ocr_text: str = "",
        visual_tags: list[str] | None = None,
    ) -> dict[str, Any]:
        doc_id = f"doc-{uuid.uuid4().hex[:10]}"
        dlp_res = self.dlp.classify_multimodal_document(
            tenant_id=tenant_id,
            filename=filename,
            mime_type=mime_type,
            extracted_text=text,
            ocr_text=ocr_text,
            visual_tags=visual_tags,
        )
        chunks_indexed = 0
        if dlp_res["remediation_action"] == "INDEX_RAG":
            chunks_indexed = self.rag_index.index_document(
                tenant_id=tenant_id,
                doc_id=doc_id,
                filename=filename,
                pages=[(1, f"{text} {ocr_text}".strip())],
                quarantined=False,
            )
        return {
            "doc_id": doc_id,
            "chunks_indexed": chunks_indexed,
            **dlp_res,
        }

    def query_rag(
        self,
        actor_ctx: Any,
        query: str,
        top_k: int = 5,
    ) -> dict[str, Any]:
        actor = self.mcp.VerifiedActor(
            tenant_id=actor_ctx.tenant_id,
            cost_center=actor_ctx.cost_center,
            subject=actor_ctx.subject,
            roles=actor_ctx.roles,
        )
        rec = self.orchestrator.run(
            actor=actor,
            user_prompt=query,
            tool_arguments={"query": query, "top_k": top_k},
            forced_route=("doc-agent", "summarize_document_set"),
        )
        return {
            "execution_id": rec.execution_id,
            "tenant_id": rec.tenant_id,
            "agent": rec.agent_name,
            "answer": rec.result.get("answer", ""),
            "grounding_score": rec.result.get("grounding_score", 0.0),
            "citations": rec.result.get("citations", []),
            "model_used": rec.result.get("model_used", self.orchestrator.ollama_model),
            "latency_ms": rec.latency_ms,
        }

    def get_finops_forecast(self, tenant_id: str) -> dict[str, Any]:
        self._ensure_finops_models()
        assert self._forecast_cache is not None and self._tiering_cache is not None
        tenants_map = self._forecast_cache["tenants"]
        tenant_fc = tenants_map.get(tenant_id, next(iter(tenants_map.values())))
        tier_obj = self._tiering_cache["tier_distribution_objects"]
        return {
            **tenant_fc,
            "s3_tiering_summary": {
                "objects_hot": tier_obj["hot"],
                "objects_to_warm": tier_obj["warm"],
                "objects_to_cold": tier_obj["cold"],
                "estimated_saving_pct": self._tiering_cache["estimated_saving_pct"],
                "roc_auc": self._tiering_cache["model_metrics"]["roc_auc"],
            },
        }

    def propose_finops_action(self, actor_ctx: Any, prompt: str) -> dict[str, Any]:
        actor = self.mcp.VerifiedActor(
            tenant_id=actor_ctx.tenant_id,
            cost_center=actor_ctx.cost_center,
            subject=actor_ctx.subject,
            roles=actor_ctx.roles,
        )
        fc = self.get_finops_forecast(actor_ctx.tenant_id)
        rs = fc["recommended_rightsizing"]
        rec = self.orchestrator.run(
            actor=actor,
            user_prompt=prompt,
            tool_arguments={
                "opentofu_diff": rs["opentofu_diff"],
                "estimated_monthly_saving_usd": rs["estimated_monthly_saving_usd"],
            },
        )
        return {
            "execution_id": rec.execution_id,
            "tenant_id": rec.tenant_id,
            "agent": rec.agent_name,
            "approval_status": rec.approval_status,
            "jira_issue_key": rec.jira_issue_key,
            "cloudevent": rec.cloudevent,
            "result": rec.result,
        }

    def approve_finops_action(
        self,
        actor_ctx: Any,
        execution_id: str,
        decision: str,
        comment: str = "",
    ) -> dict[str, Any]:
        approver = self.mcp.VerifiedActor(
            tenant_id=actor_ctx.tenant_id,
            cost_center=actor_ctx.cost_center,
            subject=actor_ctx.subject,
            roles=actor_ctx.roles,
        )
        rec = self.orchestrator.approve_or_reject(
            execution_id=execution_id,
            approver=approver,
            decision=decision,
            comment=comment,
        )
        return {
            "execution_id": rec.execution_id,
            "status": rec.approval_status,
            "applied": rec.result.get("applied", False),
            "approved_by": rec.result.get("approved_by"),
            "jira_issue_key": rec.jira_issue_key,
        }

    def run_chaos_audit(self) -> dict[str, Any]:
        return self.chaos.run_all_chaos_scenarios()
