"""Extraction et validation Zero-Trust du contexte locataire depuis les claims JWT Keycloak (CLIA-12)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

TENANT_SLUG_RE = re.compile(r"^[a-z0-9-]+$")


class TenantAuthError(PermissionError):
    """Erreur levee lorsque les claims OIDC multi-tenant sont manquants ou invalides."""


@dataclass(frozen=True)
class TenantContext:
    tenant_id: str
    cost_center: str
    subject: str
    roles: tuple[str, ...]
    user_id: str = ""
    login: str = ""
    company_id: str = ""
    display_name: str = ""

    def has_role(self, role: str) -> bool:
        return role in self.roles


def extract_tenant_context(claims: dict[str, Any]) -> TenantContext:
    """Construit un TenantContext strictement a partir des claims verifies du JWT OIDC.

    Regle Zero-Trust : n'accepte jamais un tenant_id ou company_id provenant du corps HTTP
    ou d'un header non signe, et rejette toute incoherence entre tenant_id et company_id.
    """
    tenant_id = claims.get("tenant_id")
    company_id = claims.get("company_id")
    cost_center = claims.get("cost_center")
    subject = claims.get("sub")

    if not isinstance(tenant_id, str) or not TENANT_SLUG_RE.match(tenant_id):
        raise TenantAuthError("Claim JWT 'tenant_id' absent ou invalide.")
    if company_id is not None:
        if not isinstance(company_id, str) or not TENANT_SLUG_RE.match(company_id) or company_id != tenant_id:
            raise TenantAuthError(
                f"Incoherence JWT : claim 'company_id' ('{company_id}') different de 'tenant_id' ('{tenant_id}')."
            )
    if not isinstance(cost_center, str) or len(cost_center.strip()) < 3:
        raise TenantAuthError("Claim JWT 'cost_center' obligatoire manquant.")
    if not isinstance(subject, str) or not subject.strip():
        raise TenantAuthError("Claim JWT 'sub' obligatoire manquant.")

    raw_user_id = claims.get("user_id")
    raw_login = claims.get("login")
    raw_display = claims.get("display_name")

    clean_sub = subject.strip()
    effective_login = raw_login.strip().lower() if isinstance(raw_login, str) and raw_login.strip() else clean_sub
    effective_user_id = raw_user_id.strip() if isinstance(raw_user_id, str) and raw_user_id.strip() else clean_sub
    effective_display = raw_display.strip() if isinstance(raw_display, str) and raw_display.strip() else effective_login

    realm_access = claims.get("realm_access") or {}
    raw_roles = realm_access.get("roles", []) if isinstance(realm_access, dict) else []
    roles = tuple(sorted({str(r) for r in raw_roles}))

    return TenantContext(
        tenant_id=tenant_id,
        cost_center=cost_center.strip(),
        subject=clean_sub,
        roles=roles,
        user_id=effective_user_id,
        login=effective_login,
        company_id=tenant_id,
        display_name=effective_display,
    )


def assert_tenant_match(ctx: TenantContext, requested_tenant_id: str) -> None:
    """Interdit l'acces cross-tenant sur les routes parametre par tenant_id."""
    if ctx.tenant_id != requested_tenant_id and not ctx.has_role("platform_admin"):
        raise TenantAuthError(
            f"Acces inter-locataire refuse : jeton='{ctx.tenant_id}', cible='{requested_tenant_id}'."
        )
