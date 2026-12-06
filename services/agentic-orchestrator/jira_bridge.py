"""Pont API REST v3 Jira Cloud Free pour l'Agent FinOps & SRE [CLIA-26].

- Construit des payloads Atlassian Document Format (ADF) conformes a POST /rest/api/3/issue
- Applique un garde-fou anti-spam (cooldown 24h par locataire) pour preserver le quota gratuit
  verifie de 150 automation steps / mois sur Jira Cloud Free
- Supporte dry_run=True par defaut pour l'execution deterministe hors-ligne et CI
"""

from __future__ import annotations

import base64
import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone
from typing import Any


class JiraFinOpsBridge:
    """Client leger Jira REST API v3 avec protection du quota Jira Free."""

    def __init__(
        self,
        site_url: str | None = None,
        project_key: str = "CLIA",
        cooldown_hours: int = 24,
        dry_run: bool = True,
    ) -> None:
        self.site_url = (site_url or os.getenv("JIRA_SITE_URL", "https://abdelilah-zaitouni.atlassian.net")).rstrip("/")
        self.project_key = project_key
        self.cooldown_hours = cooldown_hours
        self.dry_run = dry_run
        self._last_ticket_by_tenant: dict[str, datetime] = {}

    def can_create_ticket(self, tenant_id: str, now: datetime | None = None) -> bool:
        ts = now or datetime.now(timezone.utc)
        last = self._last_ticket_by_tenant.get(tenant_id)
        if last is None:
            return True
        return (ts - last) >= timedelta(hours=self.cooldown_hours)

    def build_issue_payload(
        self,
        tenant_id: str,
        summary: str,
        details: str,
        action_type: str,
        estimated_saving_usd: float,
    ) -> dict[str, Any]:
        return {
            "fields": {
                "project": {"key": self.project_key},
                "issuetype": {"name": "Task"},
                "summary": f"[FinOps-Agent] {tenant_id} - {summary}",
                "labels": ["finops-agent", f"tenant-{tenant_id}", action_type.lower()],
                "description": {
                    "type": "doc",
                    "version": 1,
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [
                                {
                                    "type": "text",
                                    "text": (
                                        f"Recommandation autonome FinOps (approbation HITL requise) "
                                        f"| Locataire: {tenant_id} "
                                        f"| Action: {action_type} "
                                        f"| Economie estimee: {estimated_saving_usd:.2f} USD/mois.\n\n{details}"
                                    ),
                                }
                            ],
                        }
                    ],
                },
            }
        }

    def create_finops_ticket(
        self,
        tenant_id: str,
        summary: str,
        details: str,
        action_type: str,
        estimated_saving_usd: float,
        now: datetime | None = None,
    ) -> dict[str, Any]:
        ts = now or datetime.now(timezone.utc)
        if not self.can_create_ticket(tenant_id, now=ts):
            return {
                "status": "SKIPPED_COOLDOWN",
                "reason": f"Cooldown {self.cooldown_hours}h actif pour '{tenant_id}' (protection quota Jira Free).",
                "issue_key": None,
            }

        payload = self.build_issue_payload(tenant_id, summary, details, action_type, estimated_saving_usd)
        self._last_ticket_by_tenant[tenant_id] = ts

        if self.dry_run:
            simulated_key = f"{self.project_key}-900"
            return {
                "status": "DRY_RUN_READY",
                "issue_key": simulated_key,
                "endpoint": f"{self.site_url}/rest/api/3/issue",
                "payload": payload,
            }

        email = os.getenv("JIRA_API_EMAIL", "")
        token = os.getenv("JIRA_API_TOKEN", "")
        if not email or not token:
            raise RuntimeError("JIRA_API_EMAIL et JIRA_API_TOKEN requis hors mode dry_run.")

        auth = base64.b64encode(f"{email}:{token}".encode("utf-8")).decode("ascii")
        req = urllib.request.Request(
            url=f"{self.site_url}/rest/api/3/issue",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Basic {auth}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        return {
            "status": "CREATED",
            "issue_key": body.get("key"),
            "endpoint": f"{self.site_url}/rest/api/3/issue",
        }
