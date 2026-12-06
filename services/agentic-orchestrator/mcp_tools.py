"""Registre d'outils Model Context Protocol (MCP) Zero-Trust Multi-Tenant [CLIA-25 / CLIA-26].

Garantit :
- Isolation serveur stricte (OWASP LLM06) : le tenant_id est injecte exclusivement depuis le JWT verifie,
  jamais depuis les arguments produits par le LLM
- Controle RBAC granulaire par agent et par outil (READ_ONLY vs MUTATION_HITL)
- Schemas d'outils compatibles MCP JSON-RPC / LangGraph tool binding
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable


class ToolPermissionError(PermissionError):
    """Levee lorsqu'un agent ou acteur tente d'invoquer un outil MCP hors de son perimetre RBAC."""


@dataclass(frozen=True)
class MCPToolSpec:
    name: str
    agent_owner: str
    description: str
    risk_level: str  # "READ_ONLY" ou "MUTATION_HITL"
    required_roles: tuple[str, ...]
    input_schema: dict[str, Any]


@dataclass(frozen=True)
class VerifiedActor:
    tenant_id: str
    cost_center: str
    subject: str
    roles: tuple[str, ...]

    def has_any_role(self, allowed: tuple[str, ...]) -> bool:
        if not allowed:
            return True
        return any(r in self.roles for r in allowed) or "platform_admin" in self.roles


class ZeroTrustMCPRegistry:
    """Serveur de registre d'outils MCP appliquant moindre privilege et cloisonnement locataire."""

    def __init__(self) -> None:
        self._specs: dict[str, MCPToolSpec] = {}
        self._handlers: dict[str, Callable[[VerifiedActor, dict[str, Any]], dict[str, Any]]] = {}

    def register(
        self,
        spec: MCPToolSpec,
        handler: Callable[[VerifiedActor, dict[str, Any]], dict[str, Any]],
    ) -> None:
        self._specs[spec.name] = spec
        self._handlers[spec.name] = handler

    def list_tools_for_agent(self, agent_name: str) -> list[dict[str, Any]]:
        return [
            {
                "name": s.name,
                "description": s.description,
                "risk_level": s.risk_level,
                "inputSchema": s.input_schema,
            }
            for s in self._specs.values()
            if s.agent_owner == agent_name
        ]

    def get_spec(self, tool_name: str) -> MCPToolSpec:
        if tool_name not in self._specs:
            raise ToolPermissionError(f"Outil MCP inconnu : '{tool_name}'.")
        return self._specs[tool_name]

    def invoke(
        self,
        agent_name: str,
        tool_name: str,
        actor: VerifiedActor,
        raw_arguments: dict[str, Any],
    ) -> dict[str, Any]:
        spec = self.get_spec(tool_name)
        if spec.agent_owner != agent_name:
            raise ToolPermissionError(
                f"Moindre privilege MCP viole : '{agent_name}' ne peut pas invoquer '{tool_name}' "
                f"(proprietaire: '{spec.agent_owner}')."
            )
        if not actor.has_any_role(spec.required_roles):
            raise ToolPermissionError(
                f"Role RBAC insuffisant pour '{tool_name}' (requis: {spec.required_roles})."
            )

        # Defense OWASP LLM06 : rejette toute tentative du LLM d'usurper un autre tenant_id
        if "tenant_id" in raw_arguments and raw_arguments["tenant_id"] != actor.tenant_id:
            raise ToolPermissionError(
                f"Usurpation cross-tenant bloquee dans l'outil MCP '{tool_name}' : "
                f"arg='{raw_arguments['tenant_id']}' != jwt='{actor.tenant_id}'."
            )

        sanitized_args = {k: v for k, v in raw_arguments.items() if k != "tenant_id"}
        return self._handlers[tool_name](actor, sanitized_args)
