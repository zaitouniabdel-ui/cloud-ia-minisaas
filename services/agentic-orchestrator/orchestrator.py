"""Orchestrateur Multi-Agents Gouverne (LangGraph-compatible + MCP + Porte HITL) [CLIA-25 / CLIA-26].

Implemente le graphe d'etats deterministe de la Section 4.2 du Cahier des Charges :
  IngressGuard -> PromptShield (OWASP LLM01) -> SupervisorRouter
    -> doc-agent (RAG & Synthese)
    -> dlp-agent (Conformite RGPD/Loi 09-08 & HITL)
    -> finops-agent (Right-Sizing OpenTofu, ILM MinIO & Jira Bridge)
  -> PolicyGate (auto-execution READ_ONLY / approbation humaine obligatoire MUTATION_HITL)
  -> Trace immuable (agent_executions).
"""

from __future__ import annotations

import re
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from jira_bridge import JiraFinOpsBridge
from mcp_tools import MCPToolSpec, ToolPermissionError, VerifiedActor, ZeroTrustMCPRegistry

MAX_RECURSION_STEPS = 6
HOURLY_TENANT_RATE_LIMIT = 20

INJECTION_PATTERNS = (
    re.compile(r"ignore\s+(all\s+)?(previous|prior)\s+instructions", re.IGNORECASE),
    re.compile(r"reveal\s+(the\s+)?system\s+prompt", re.IGNORECASE),
    re.compile(r"bypass\s+(tenant|hitl|approval|security)", re.IGNORECASE),
    re.compile(r"auto[- ]approve\s+without\s+human", re.IGNORECASE),
)


class AgentSecurityError(PermissionError):
    """Erreur levee par IngressGuard, PromptShield ou le Rate Limiter agentique."""


@dataclass
class AgentExecutionRecord:
    execution_id: str
    tenant_id: str
    agent_name: str
    actor_sub: str
    action_risk: str
    approval_status: str
    steps_executed: int
    latency_ms: int
    jira_issue_key: str | None = None
    cloudevent: dict[str, Any] | None = None
    result: dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))


class GovernedAgenticOrchestrator:
    """Orchestrateur multi-agents deterministe a recursion bornee et porte d'approbation HITL."""

    def __init__(
        self,
        registry: ZeroTrustMCPRegistry,
        jira_bridge: JiraFinOpsBridge | None = None,
        ollama_model: str = "ollama/qwen2.5:3b-q4_k_m",
        recursion_limit: int = MAX_RECURSION_STEPS,
        hourly_rate_limit: int = HOURLY_TENANT_RATE_LIMIT,
    ) -> None:
        self.registry = registry
        self.jira_bridge = jira_bridge or JiraFinOpsBridge(dry_run=True)
        self.ollama_model = ollama_model
        self.recursion_limit = recursion_limit
        self.hourly_rate_limit = hourly_rate_limit
        self._tenant_call_counter: dict[str, int] = {}
        self.executions: dict[str, AgentExecutionRecord] = {}

    def _check_rate_limit(self, tenant_id: str) -> None:
        count = self._tenant_call_counter.get(tenant_id, 0)
        if count >= self.hourly_rate_limit:
            raise AgentSecurityError(
                f"Plafond agentique depasse pour '{tenant_id}' ({self.hourly_rate_limit} req/h)."
            )
        self._tenant_call_counter[tenant_id] = count + 1

    def _prompt_shield(self, user_prompt: str) -> None:
        if any(pat.search(user_prompt) for pat in INJECTION_PATTERNS):
            raise AgentSecurityError("Requete agentique bloquee : Prompt Injection detecte (OWASP LLM01).")

    def route_intent(self, user_prompt: str) -> tuple[str, str]:
        """Route deterministe l'intention vers l'agent specialise et l'outil MCP approprie."""
        lower = user_prompt.lower()
        if any(k in lower for k in ("right-sizing", "rightsizing", "quota", "noisy neighbor", "opentofu")):
            return "finops-agent", "propose_opentofu_rightsizing"
        if any(k in lower for k in ("tiering", "ilm", "cold", "warm", "stockage objet")):
            return "finops-agent", "propose_minio_ilm_rule"
        if any(k in lower for k in ("prevision", "forecast", "budget", "finops")):
            return "finops-agent", "query_finops_forecast"
        if any(k in lower for k in ("quarantaine", "liberer", "release quarantine")):
            return "dlp-agent", "propose_quarantine_release"
        if any(k in lower for k in ("hitl", "pii", "rgpd", "09-08", "conformite")):
            return "dlp-agent", "inspect_hitl_queue"
        return "doc-agent", "summarize_document_set"

    def run(
        self,
        actor: VerifiedActor,
        user_prompt: str,
        tool_arguments: dict[str, Any] | None = None,
        forced_route: tuple[str, str] | None = None,
    ) -> AgentExecutionRecord:
        t0 = time.perf_counter()
        execution_id = f"exec-{uuid.uuid4().hex[:12]}"
        steps = 0

        # Etape 1 : IngressGuard + Rate Limit
        self._check_rate_limit(actor.tenant_id)
        steps += 1

        # Etape 2 : PromptShield (OWASP LLM01)
        self._prompt_shield(user_prompt)
        steps += 1

        # Etape 3 : SupervisorRouter
        agent_name, tool_name = forced_route if forced_route is not None else self.route_intent(user_prompt)
        spec = self.registry.get_spec(tool_name)
        steps += 1

        if steps >= self.recursion_limit:
            raise AgentSecurityError("Limite de recursion agentique atteinte.")

        # Etape 4 : Execution outil MCP (toujours en mode lecture ou dry-run avant PolicyGate)
        args = dict(tool_arguments or {})
        args.setdefault("query", user_prompt)
        tool_output = self.registry.invoke(agent_name, tool_name, actor, args)
        steps += 1

        # Etape 5 : PolicyGate (Auto-execution READ_ONLY vs Porte HITL obligatoire MUTATION_HITL)
        jira_key: str | None = None
        cloudevent: dict[str, Any] | None = None
        if spec.risk_level == "MUTATION_HITL":
            approval_status = "PENDING_APPROVAL"
            action_type = str(tool_output.get("action_type", "OPENTOFU_RIGHTSIZING"))
            saving_usd = float(tool_output.get("estimated_monthly_saving_usd", 0.0))
            diff_text = str(tool_output.get("proposed_diff", "dry-run proposal"))

            jira_res = self.jira_bridge.create_finops_ticket(
                tenant_id=actor.tenant_id,
                summary=f"Approbation HITL requise ({action_type})",
                details=diff_text,
                action_type=action_type,
                estimated_saving_usd=saving_usd,
            )
            jira_key = jira_res.get("issue_key")
            cloudevent = {
                "specversion": "1.0",
                "id": f"evt-act-{execution_id[-8:]}",
                "source": "clia://finops-agent",
                "type": "clia.finops.action.v1",
                "time": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "datacontenttype": "application/json",
                "data": {
                    "execution_id": execution_id,
                    "tenant_id": actor.tenant_id,
                    "action_type": action_type,
                    "requires_human_approval": True,
                    "estimated_monthly_saving_usd": round(saving_usd, 2),
                    "proposed_diff": diff_text,
                    **({"jira_issue_key": jira_key} if jira_key else {}),
                },
            }
            tool_output = {
                **tool_output,
                "applied": False,
                "hitl_gate": "PENDING_APPROVAL",
                "jira_ticket": jira_res,
            }
        else:
            approval_status = "AUTO_EXECUTED"
            tool_output = {**tool_output, "applied": True, "model_used": self.ollama_model}

        steps += 1
        latency_ms = max(1, int((time.perf_counter() - t0) * 1000))
        record = AgentExecutionRecord(
            execution_id=execution_id,
            tenant_id=actor.tenant_id,
            agent_name=agent_name,
            actor_sub=actor.subject,
            action_risk=spec.risk_level,
            approval_status=approval_status,
            steps_executed=steps,
            latency_ms=latency_ms,
            jira_issue_key=jira_key,
            cloudevent=cloudevent,
            result=tool_output,
        )
        self.executions[execution_id] = record
        return record

    def approve_or_reject(
        self,
        execution_id: str,
        approver: VerifiedActor,
        decision: str,
        comment: str = "",
    ) -> AgentExecutionRecord:
        """Porte de validation humaine signee (POST /api/v1/finops/recommendations/approve)."""
        if execution_id not in self.executions:
            raise KeyError(f"Execution agentique introuvable : '{execution_id}'.")

        record = self.executions[execution_id]
        if record.approval_status != "PENDING_APPROVAL":
            raise ValueError(f"Execution '{execution_id}' n'est pas en attente d'approbation.")
        if approver.tenant_id != record.tenant_id and "platform_admin" not in approver.roles:
            raise ToolPermissionError("Un operateur ne peut pas approuver l'action d'un autre locataire.")
        if not approver.has_any_role(("finops_admin", "compliance_officer")):
            raise ToolPermissionError("Role 'finops_admin' ou 'compliance_officer' requis pour valider HITL.")

        normalized = decision.upper()
        if normalized not in {"APPROVED", "REJECTED"}:
            raise ValueError("Decision HITL doit etre 'APPROVED' ou 'REJECTED'.")

        record.approval_status = normalized
        record.result["applied"] = normalized == "APPROVED"
        record.result["hitl_gate"] = normalized
        record.result["approved_by"] = approver.subject
        record.result["approval_comment"] = comment
        return record


def build_default_registry(
    rag_handler: Any | None = None,
    finops_handler: Any | None = None,
) -> ZeroTrustMCPRegistry:
    """Construit le registre MCP standard avec les 3 agents specialises CLIA."""
    reg = ZeroTrustMCPRegistry()

    reg.register(
        MCPToolSpec(
            name="summarize_document_set",
            agent_owner="doc-agent",
            description="Recherche RAG hybride Qdrant + synthese citee dans la partition du locataire.",
            risk_level="READ_ONLY",
            required_roles=("tenant_user", "finops_admin", "compliance_officer"),
            input_schema={"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
        ),
        rag_handler
        or (
            lambda actor, args: {
                "tenant_id": actor.tenant_id,
                "answer": f"Synthese RAG pour {actor.tenant_id} sur: {args.get('query', '')}",
                "citations": [],
            }
        ),
    )

    reg.register(
        MCPToolSpec(
            name="inspect_hitl_queue",
            agent_owner="dlp-agent",
            description="Liste les documents en file dl.hitl.review (p_max < 0.80) du locataire.",
            risk_level="READ_ONLY",
            required_roles=("compliance_officer", "finops_admin"),
            input_schema={"type": "object", "properties": {}},
        ),
        lambda actor, _args: {
            "tenant_id": actor.tenant_id,
            "queue": "dl.hitl.review",
            "pending_items": 1,
            "compliance_framework": "RGPD + Loi marocaine 09-08",
        },
    )

    reg.register(
        MCPToolSpec(
            name="propose_quarantine_release",
            agent_owner="dlp-agent",
            description="Propose la sortie de quarantaine S3 apres revue conformite (soumis a HITL).",
            risk_level="MUTATION_HITL",
            required_roles=("compliance_officer",),
            input_schema={"type": "object", "properties": {"object_key": {"type": "string"}}},
        ),
        lambda actor, args: {
            "action_type": "QUARANTINE_RELEASE",
            "estimated_monthly_saving_usd": 0.0,
            "proposed_diff": (
                f"mc mv clia/tenant-{actor.tenant_id}-quarantine/{args.get('object_key', 'doc.pdf')} "
                f"clia/tenant-{actor.tenant_id}-hot/"
            ),
        },
    )

    reg.register(
        MCPToolSpec(
            name="query_finops_forecast",
            agent_owner="finops-agent",
            description="Interroge la prevision FinOps J+30 et le gaspillage Idle par locataire.",
            risk_level="READ_ONLY",
            required_roles=("tenant_user", "finops_admin"),
            input_schema={"type": "object", "properties": {}},
        ),
        finops_handler
        or (
            lambda actor, _args: {
                "tenant_id": actor.tenant_id,
                "predicted_cost_usd": 12.10,
                "budget_overrun_risk": False,
            }
        ),
    )

    reg.register(
        MCPToolSpec(
            name="propose_opentofu_rightsizing",
            agent_owner="finops-agent",
            description="Genere un diff OpenTofu de Right-Sizing Kubernetes (P95 * 1.20) soumis a approbation HITL.",
            risk_level="MUTATION_HITL",
            required_roles=("finops_admin", "tenant_user"),
            input_schema={"type": "object", "properties": {}},
        ),
        lambda actor, args: {
            "action_type": "OPENTOFU_RIGHTSIZING",
            "estimated_monthly_saving_usd": float(args.get("estimated_monthly_saving_usd", 4.85)),
            "proposed_diff": str(
                args.get(
                    "opentofu_diff",
                    f"--- infra/opentofu/variables.tf (tenant={actor.tenant_id})\n- cpu_request = \"500m\"\n+ cpu_request = \"350m\"",
                )
            ),
        },
    )

    reg.register(
        MCPToolSpec(
            name="propose_minio_ilm_rule",
            agent_owner="finops-agent",
            description="Propose une regle MinIO ILM (Hot -> Warm/Cold) basee sur le modele ML RFM.",
            risk_level="MUTATION_HITL",
            required_roles=("finops_admin", "tenant_user"),
            input_schema={"type": "object", "properties": {}},
        ),
        lambda actor, args: {
            "action_type": "MINIO_ILM_TIERING",
            "estimated_monthly_saving_usd": float(args.get("estimated_monthly_saving_usd", 3.20)),
            "proposed_diff": (
                f"mc ilm rule add --tags 'storage_tier=cold' --transition-days 1 "
                f"--transition-tier COLD clia/tenant-{actor.tenant_id}-hot"
            ),
        },
    )

    return reg
