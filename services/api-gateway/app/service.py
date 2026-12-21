"""Couche metier unifiee de l'API Gateway CLIA (Multi-Locataires Facturation & Comptabilite).

Relie directement les 2 piliers IA (ML FinOps & DL Multimodal) et la collaboration temps reel :
- Deep Learning Multimodal, Classification Comptable/Facturation, DLP PII (RGPD / Loi 09-08),
  Quantification ONNX INT8 & Routage HITL d'incertitude DL (dl.hitl.review)
- Collaboration intra-equipe temps reel : multi-utilisateurs par societe, commentaires partages,
  validation comptable, centre de notifications et flux SSE strictement isole par tenant_id
- Machine Learning FinOps Predictif & Controle des Couts : Anti-Noisy Neighbor 3 modeles,
  Prevision J+30, Application live du Right-Sizing OpenTofu & Tiering S3 ILM, Data Drift KS/PSI
"""

from __future__ import annotations

import hashlib
import hmac
import importlib.util
import json
import queue
import re
import sys
import tempfile
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import jsonschema
import pandas as pd

if __package__:
    from .pdf_engine import (
        SUPERVISOR_ROLES,
        assert_pdf_access,
        assert_report_access,
        execute_pdf_analysis,
        issue_presigned_token,
        read_isolated_pdf,
        read_isolated_report,
        save_isolated_pdf,
        validate_pdf_upload,
    )
else:
    _gw_dir = str(Path(__file__).resolve().parents[1])
    if _gw_dir not in sys.path:
        sys.path.insert(0, _gw_dir)
    from app.pdf_engine import (
        SUPERVISOR_ROLES,
        assert_pdf_access,
        assert_report_access,
        execute_pdf_analysis,
        issue_presigned_token,
        read_isolated_pdf,
        read_isolated_report,
        save_isolated_pdf,
        validate_pdf_upload,
    )

_HERE = Path(__file__).resolve()
ROOT = _HERE.parents[3] if len(_HERE.parents) > 3 else _HERE.parents[-1]
TENANT_SLUG_RE = re.compile(r"^[a-z0-9-]+$")
LOGIN_RE = re.compile(r"^[a-z0-9._-]+@[a-z0-9.-]+\.[a-z]{2,}$")
CLIA_USER_UUID_NAMESPACE = uuid.UUID("a4b8c2d0-7e1f-4a9b-8c3d-1e2f3a4b5c6d")
DEFAULT_DEMO_PASSWORD = "1234"
PBKDF2_ITERATIONS = 10_000


def deterministic_user_uuid(tenant_id: str, login: str) -> str:
    """Genere un UUIDv5 deterministe globalement unique par couple (tenant_id, login)."""
    return str(uuid.uuid5(CLIA_USER_UUID_NAMESPACE, f"{tenant_id.strip().lower()}:{login.strip().lower()}"))


def hash_password(password: str, salt: str) -> str:
    """Hache un mot de passe via PBKDF2-HMAC-SHA256 avec sel unique."""
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verification en temps constant d'un mot de passe hache PBKDF2-HMAC-SHA256."""
    try:
        algo, iter_s, salt, expected_hex = stored_hash.split("$", 3)
        if algo != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), int(iter_s))
        return hmac.compare_digest(dk.hex(), expected_hex)
    except Exception:
        return False


SEEDED_PLATFORM_ADMINS: list[tuple[str, str, str, list[str]]] = [
    (
        "admin@clia-platform.ma",
        "Admin Plateforme CLIA",
        "Platform Admin Multi-Tenant",
        ["platform_admin", "finops_admin", "compliance_officer", "tenant_user"],
    ),
    (
        "zaitouniabdel@gmail.com",
        "Abdelilah Zaitouni",
        "Étudiant M1 · Cloud & Plateforme",
        ["platform_admin", "finops_admin", "compliance_officer", "tenant_user"],
    ),
    (
        "aissati689@gmail.com",
        "Équipe CLIA (M2)",
        "Étudiant M2 · SecOps & Zero-Trust",
        ["platform_admin", "finops_admin", "compliance_officer", "tenant_user"],
    ),
    (
        "afraklaabdelaziz@gmail.com",
        "Abdelaziz Afrakla",
        "Étudiant M3 · Deep Learning & DLP",
        ["platform_admin", "finops_admin", "compliance_officer", "tenant_user"],
    ),
    (
        "nouhaila.salami99@gmail.com",
        "Nouhaila Salami",
        "Étudiante M4 · ML & FinOps",
        ["platform_admin", "finops_admin", "compliance_officer", "tenant_user"],
    ),
]


SEEDED_COMPANY_USERS: dict[str, list[tuple[str, str, str, list[str]]]] = {
    "societe-ee": [
        ("sanae.benali@societe-ee.ma", "Sanae Benali", "Comptable", ["tenant_user"]),
        ("karim.tazi@societe-ee.ma", "Karim Tazi", "DAF & Conformité", ["tenant_user", "finops_admin", "compliance_officer"]),
        ("mehdi.alaoui@societe-ee.ma", "Mehdi Alaoui", "Contrôleur de Gestion", ["tenant_user", "finops_admin"]),
        ("salma.elidrissi@societe-ee.ma", "Salma El Idrissi", "Auditrice Interne", ["tenant_user", "compliance_officer"]),
        ("rachid.bennani@societe-ee.ma", "Rachid Bennani", "Responsable Achats", ["tenant_user"]),
        ("imane.chraibi@societe-ee.ma", "Imane Chraibi", "Comptable Fournisseurs", ["tenant_user"]),
        ("tarik.fassi@societe-ee.ma", "Tarik Fassi", "Trésorier", ["tenant_user", "finops_admin"]),
        ("houda.berrada@societe-ee.ma", "Houda Berrada", "Juriste RGPD", ["tenant_user", "compliance_officer"]),
        ("amine.kettani@societe-ee.ma", "Amine Kettani", "Ingénieur Facturation", ["tenant_user"]),
        ("laila.mansouri@societe-ee.ma", "Laila Mansouri", "Assistante Comptable", ["tenant_user"]),
    ],
    "telecom-a": [
        ("youssef.amrani@telecom-a.ma", "Youssef Amrani", "Chargé Facturation", ["tenant_user"]),
        ("nadia.idrissi@telecom-a.ma", "Nadia Idrissi", "DPO & FinOps Lead", ["tenant_user", "compliance_officer", "finops_admin"]),
        ("hamza.lahlou@telecom-a.ma", "Hamza Lahlou", "Analyste FinOps Cloud", ["tenant_user", "finops_admin"]),
        ("khadija.sqalli@telecom-a.ma", "Khadija Sqalli", "Responsable Conformité 09-08", ["tenant_user", "compliance_officer"]),
        ("othmane.bennis@telecom-a.ma", "Othmane Bennis", "Facturation B2B Fibre", ["tenant_user"]),
        ("zainab.tahar@telecom-a.ma", "Zainab Tahar", "Recouvrement Clients", ["tenant_user"]),
        ("adnane.elalami@telecom-a.ma", "Adnane El Alami", "Contrôleur Revenus", ["tenant_user", "finops_admin"]),
        ("meriem.ouazzani@telecom-a.ma", "Meriem Ouazzani", "Auditrice DLP & HITL", ["tenant_user", "compliance_officer"]),
        ("soufiane.raji@telecom-a.ma", "Soufiane Raji", "Gestionnaire Contrats 5G", ["tenant_user"]),
        ("fatima.zouhair@telecom-a.ma", "Fatima Zouhair", "Assistante Facturation", ["tenant_user"]),
    ],
    "restaurant-b": [
        ("omar.chraibi@restaurant-b.ma", "Omar Chraibi", "Responsable Caisse", ["tenant_user"]),
        ("salma.berrada@restaurant-b.ma", "Salma Berrada", "Gérante & Compta", ["tenant_user", "compliance_officer", "finops_admin"]),
        ("yassine.malki@restaurant-b.ma", "Yassine Malki", "Contrôleur Coûts F&B", ["tenant_user", "finops_admin"]),
        ("ghita.naciri@restaurant-b.ma", "Ghita Naciri", "Référente RGPD & Paie", ["tenant_user", "compliance_officer"]),
        ("bilal.kabbaj@restaurant-b.ma", "Bilal Kabbaj", "Économe & Achats", ["tenant_user"]),
        ("sara.filali@restaurant-b.ma", "Sara Filali", "Caissière Soir", ["tenant_user"]),
        ("nabil.hassani@restaurant-b.ma", "Nabil Hassani", "Assistant de Direction", ["tenant_user", "finops_admin"]),
        ("asmae.sabraoui@restaurant-b.ma", "Asmae Sabraoui", "Comptable Fournisseurs", ["tenant_user"]),
        ("driss.elmrini@restaurant-b.ma", "Driss El Mrini", "Superviseur Salle & Z", ["tenant_user"]),
        ("chaimae.bouzidi@restaurant-b.ma", "Chaimae Bouzidi", "Gestionnaire Stocks", ["tenant_user"]),
    ],
}

ONBOARD_USER_PROFILES: list[tuple[str, str, str, list[str]]] = [
    ("anis.boudali", "Anis Boudali", "Comptable Principal", ["tenant_user"]),
    ("samira.hakimi", "Samira Hakimi", "Directrice Financière & FinOps", ["tenant_user", "finops_admin", "compliance_officer"]),
    ("walid.taleb", "Walid Taleb", "Contrôleur FinOps", ["tenant_user", "finops_admin"]),
    ("ines.cherkaoui", "Ines Cherkaoui", "DPO & Audit 09-08", ["tenant_user", "compliance_officer"]),
    ("mourad.sekkat", "Mourad Sekkat", "Responsable Facturation", ["tenant_user"]),
    ("hanae.lazaar", "Hanae Lazaar", "Comptable Clients", ["tenant_user"]),
    ("khalid.ziani", "Khalid Ziani", "Trésorier Adjoint", ["tenant_user", "finops_admin"]),
    ("meryem.bahloul", "Meryem Bahloul", "Analyste Conformité", ["tenant_user", "compliance_officer"]),
    ("reda.tahiri", "Reda Tahiri", "Chargé Achats & BDC", ["tenant_user"]),
    ("kenza.elmansouri", "Kenza El Mansouri", "Assistante Comptable", ["tenant_user"]),
]


def _load_service_module(rel_path: str, module_name: str):
    if module_name in sys.modules:
        return sys.modules[module_name]
    spec = importlib.util.spec_from_file_location(module_name, ROOT / rel_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


def _build_opentofu_hcl(tenant: dict[str, Any]) -> str:
    tid = tenant["tenant_id"]
    return (
        f'extra_tenants = {{\n'
        f'  "{tid}" = {{\n'
        f'    cost_center = "{tenant["cost_center"]}"\n'
        f'    cpu_request = "{tenant["cpu_request"]}"\n'
        f'    cpu_limit   = "{tenant["cpu_limit"]}"\n'
        f'    ram_request = "{tenant["ram_request"]}"\n'
        f'    ram_limit   = "{tenant["ram_limit"]}"\n'
        f'    max_pods    = {tenant["max_pods"]}\n'
        f'  }}\n'
        f'}}'
    )


class CLIAGatewayService:
    """Service applicatif unifie executant en memoire les flux ML FinOps, DL Multimodal & Collaboration."""

    def __init__(self, storage_root: Path | None = None) -> None:
        self.storage_root = (storage_root or (ROOT / "storage")).resolve()
        self.dlp = _load_service_module("services/dl-multimodal/dlp_multimodal.py", "clia_svc_dlp")
        self.onnx = _load_service_module("services/dl-multimodal/onnx_int8_hitl.py", "clia_svc_onnx")
        self.gen = _load_service_module("services/finops-ml/generate_synthetic_data.py", "clia_svc_gen")
        self.nn = _load_service_module("services/finops-ml/noisy_neighbor_benchmark.py", "clia_svc_nn")
        self.fc = _load_service_module("services/finops-ml/forecast_and_rightsizing.py", "clia_svc_fc")
        self.tier = _load_service_module("services/finops-ml/s3_tiering_ml.py", "clia_svc_tier")
        self.drift = _load_service_module("observability/evidently/drift_report.py", "clia_svc_drift")
        self.chaos = _load_service_module("tests/chaos/run_all_scenarios.py", "clia_svc_chaos")

        self._finops_rows: list[dict[str, Any]] | None = None
        self._forecast_cache: dict[str, Any] | None = None
        self._tiering_cache: dict[str, Any] | None = None
        self._anomalies_cache: dict[str, Any] | None = None
        self._dl_bench_cache: dict[str, Any] | None = None
        self._last_simulated_anomaly: dict[str, Any] | None = None

        # Coffre PDF securise & rapports de tests cloisonnes par (document_id, user_id, company_id)
        self._pdf_lock = threading.Lock()
        self._pdf_documents: dict[str, dict[str, Any]] = {}
        self._pdf_reports: dict[str, dict[str, Any]] = {}

        # Bus collaboratif temps reel (SSE + historique notifications cloisonne par tenant)
        self._event_lock = threading.Lock()
        self._subscribers: dict[str, list[queue.Queue[dict[str, Any]]]] = {}
        self._notifications: dict[str, list[dict[str, Any]]] = {}

        # Etat du controle FinOps ML applique par locataire (Right-Sizing & S3 ILM)
        self._finops_controls: dict[str, dict[str, Any]] = {}

        # Registres globaux d'identites garantissant l'unicite stricte des UUID et logins
        self._users_by_id: dict[str, dict[str, Any]] = {}
        self._users_by_login: dict[str, dict[str, Any]] = {}
        self._users_by_tenant: dict[str, list[dict[str, Any]]] = {}

        self._tenants: dict[str, dict[str, Any]] = {
            "societe-ee": {
                "tenant_id": "societe-ee",
                "company_id": "societe-ee",
                "name": "Société E&E",
                "sector": "Énergie, Ingénierie & Équipements (B2B)",
                "cost_center": "cc-ee-01",
                "monthly_budget_usd": 16.0,
                "cpu_request": "500m",
                "cpu_limit": "1000m",
                "ram_request": "512Mi",
                "ram_limit": "1Gi",
                "max_pods": 6,
                "color": "#38bdf8",
                "workload_profile": "Charge bureau B2B lun–ven & archivage PDF comptables",
                "buckets": ["tenant-societe-ee-hot", "tenant-societe-ee-cold", "tenant-societe-ee-quarantine"],
                "dynamic_onboarded": False,
                "created_at": "2026-12-01T08:00:00Z",
                "team_members": [],
            },
            "telecom-a": {
                "tenant_id": "telecom-a",
                "company_id": "telecom-a",
                "name": "Opérateur Télécom A",
                "sector": "Télécommunications (B2B/B2C haut volume)",
                "cost_center": "cc-tel-01",
                "monthly_budget_usd": 22.0,
                "cpu_request": "750m",
                "cpu_limit": "1500m",
                "ram_request": "768Mi",
                "ram_limit": "1536Mi",
                "max_pods": 8,
                "color": "#a78bfa",
                "workload_profile": "Pics de facturation fin de mois & contrats PII (Loi 09-08)",
                "buckets": ["tenant-telecom-a-hot", "tenant-telecom-a-cold", "tenant-telecom-a-quarantine"],
                "dynamic_onboarded": False,
                "created_at": "2026-12-01T08:00:00Z",
                "team_members": [],
            },
            "restaurant-b": {
                "tenant_id": "restaurant-b",
                "company_id": "restaurant-b",
                "name": "Restaurant B",
                "sector": "Restauration & Hôtellerie (PME)",
                "cost_center": "cc-resto-01",
                "monthly_budget_usd": 14.0,
                "cpu_request": "500m",
                "cpu_limit": "1000m",
                "ram_request": "512Mi",
                "ram_limit": "1Gi",
                "max_pods": 6,
                "color": "#f59e0b",
                "workload_profile": "Saisonnalité soirées/week-ends & archives tickets Z (S3 Cold)",
                "buckets": ["tenant-restaurant-b-hot", "tenant-restaurant-b-cold", "tenant-restaurant-b-quarantine"],
                "dynamic_onboarded": False,
                "created_at": "2026-12-01T08:00:00Z",
                "team_members": [],
            },
        }
        for tid in self._tenants:
            self._users_by_tenant[tid] = []
            self._finops_controls[tid] = {
                "autopilot_enabled": False,
                "rightsizing_applied": False,
                "rightsizing_applied_at": None,
                "rightsizing_applied_by": None,
                "applied_rightsizing_saving_usd": 0.0,
                "s3_tiering_applied": False,
                "s3_tiering_applied_at": None,
                "s3_tiering_applied_by": None,
                "applied_s3_saving_pct": 0.0,
            }
            self._notifications[tid] = []

        self._seed_users()
        self._documents: dict[str, list[dict[str, Any]]] = {tid: [] for tid in self._tenants}
        self._seed_demo_documents()

    # -------------------------------------------------------------------------
    # Annuaire Utilisateurs Multi-Tenant (10 utilisateurs uniques / entreprise)
    # -------------------------------------------------------------------------
    @staticmethod
    def _public_user(user: dict[str, Any]) -> dict[str, Any]:
        """Retourne une vue securisee d'un utilisateur sans jamais exposer password_hash."""
        return {k: v for k, v in user.items() if k != "password_hash"}

    def register_user(
        self,
        tenant_id: str,
        login: str,
        display_name: str,
        title: str,
        roles: list[str],
        password: str = DEFAULT_DEMO_PASSWORD,
        user_id: str | None = None,
        is_platform_admin: bool = False,
        cost_center_override: str | None = None,
    ) -> dict[str, Any]:
        """Enregistre un utilisateur avec garantie stricte d'unicite UUID et login multi-entreprise."""
        norm_tenant = tenant_id.strip().lower()
        if not is_platform_admin and norm_tenant not in self._tenants:
            raise KeyError(f"Entreprise inconnue : '{norm_tenant}'.")

        norm_login = login.strip().lower()
        if not LOGIN_RE.match(norm_login):
            raise ValueError(f"Format de login invalide : '{login}'.")
        if norm_login in self._users_by_login:
            raise ValueError(f"Conflit d'unicite : le login '{norm_login}' existe deja.")

        uid_scope = "platform" if is_platform_admin else norm_tenant
        uid = user_id.strip() if user_id else deterministic_user_uuid(uid_scope, norm_login)
        # Validation stricte du format UUID RFC 4122
        uid = str(uuid.UUID(uid))
        if uid in self._users_by_id:
            raise ValueError(f"Conflit d'unicite : l'identifiant UUID '{uid}' existe deja.")

        if is_platform_admin:
            cc = cost_center_override or "cc-platform-00"
        else:
            cc = self._tenants[norm_tenant]["cost_center"]

        user_key = f"{norm_tenant}_{norm_login.split('@')[0].replace('.', '_')}"
        record = {
            "id": uid,
            "user_id": uid,
            "user_key": user_key,
            "login": norm_login,
            "sub": norm_login,
            "tenant_id": norm_tenant,
            "company_id": norm_tenant,
            "cost_center": cc,
            "display_name": display_name.strip(),
            "title": title.strip(),
            "roles": list(dict.fromkeys(roles)),
            "is_platform_admin": bool(is_platform_admin),
            "password_hash": hash_password(password, uid),
            "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        self._users_by_id[uid] = record
        self._users_by_login[norm_login] = record

        pub = self._public_user(record)
        if not is_platform_admin:
            self._users_by_tenant.setdefault(norm_tenant, []).append(record)
            self._tenants[norm_tenant].setdefault("team_members", []).append(pub)
        return pub

    def _seed_users(self) -> None:
        # Comptes plateforme & equipe etudiante (gouvernance multi-tenant & onboarding)
        for login, display_name, title, roles in SEEDED_PLATFORM_ADMINS:
            self.register_user(
                tenant_id="societe-ee",
                login=login,
                display_name=display_name,
                title=title,
                roles=roles,
                password=DEFAULT_DEMO_PASSWORD,
                is_platform_admin=True,
                cost_center_override="cc-platform-00",
            )
        # 10 utilisateurs distincts par entreprise pre-provisionnee
        for tid, members in SEEDED_COMPANY_USERS.items():
            for login, display_name, title, roles in members:
                self.register_user(
                    tenant_id=tid,
                    login=login,
                    display_name=display_name,
                    title=title,
                    roles=roles,
                    password=DEFAULT_DEMO_PASSWORD,
                )

    def authenticate_user(self, login: str, password: str) -> dict[str, Any]:
        """Authentifie un utilisateur via login + mot de passe hache PBKDF2-SHA256."""
        norm_login = (login or "").strip().lower()
        user = self._users_by_login.get(norm_login)
        if user is None or not isinstance(password, str) or not verify_password(password, user["password_hash"]):
            raise PermissionError("Identifiant ou mot de passe invalide.")
        return self._public_user(user)

    def list_public_auth_directory(self) -> dict[str, Any]:
        """Annuaire non sensible des comptes de demonstration (sans jeton ni hash)."""
        companies = []
        for tid, meta in self._tenants.items():
            users = [
                {
                    "id": u["id"],
                    "login": u["login"],
                    "display_name": u["display_name"],
                    "title": u["title"],
                    "roles": list(u["roles"]),
                    "tenant_id": tid,
                    "company_id": tid,
                }
                for u in self._users_by_tenant.get(tid, [])
            ]
            companies.append(
                {
                    "tenant_id": tid,
                    "company_id": tid,
                    "name": meta["name"],
                    "sector": meta["sector"],
                    "cost_center": meta["cost_center"],
                    "color": meta["color"],
                    "users_count": len(users),
                    "users": users,
                }
            )
        platform_admins = []
        for login, _, _, _ in SEEDED_PLATFORM_ADMINS:
            rec = self._users_by_login.get(login.lower())
            if rec:
                platform_admins.append(
                    {
                        "id": rec["id"],
                        "login": rec["login"],
                        "display_name": rec["display_name"],
                        "title": rec["title"],
                        "roles": list(rec["roles"]),
                    }
                )
        admin_pub = platform_admins[0] if platform_admins else None
        return {
            "default_password_hint": DEFAULT_DEMO_PASSWORD,
            "total_companies": len(companies),
            "total_company_users": sum(c["users_count"] for c in companies),
            "companies": companies,
            "platform_admin": admin_pub,
            "platform_admins": platform_admins,
        }

    def list_tenant_users(self, actor_ctx: Any, tenant_id: str | None = None) -> dict[str, Any]:
        """Retourne uniquement les utilisateurs rattaches a l'entreprise autorisee (isolation stricte)."""
        target_tid = (tenant_id or actor_ctx.tenant_id).strip().lower()
        if target_tid != actor_ctx.tenant_id and "platform_admin" not in actor_ctx.roles:
            raise PermissionError(
                f"Acces inter-locataire refuse aux utilisateurs : jeton='{actor_ctx.tenant_id}', cible='{target_tid}'."
            )
        if target_tid not in self._tenants:
            raise KeyError(f"Locataire inconnu : '{target_tid}'.")
        # Filtrage systematique par company_id / tenant_id
        scoped_users = [
            self._public_user(u)
            for u in self._users_by_tenant.get(target_tid, [])
            if u["tenant_id"] == target_tid and u["company_id"] == target_tid
        ]
        return {
            "tenant_id": target_tid,
            "company_id": target_tid,
            "company_name": self._tenants[target_tid]["name"],
            "count": len(scoped_users),
            "users": scoped_users,
        }

    # -------------------------------------------------------------------------
    # Temps reel (SSE Pub/Sub strictement cloisonne par tenant_id)
    # -------------------------------------------------------------------------
    def subscribe_events(self, tenant_id: str) -> queue.Queue[dict[str, Any]]:
        q: queue.Queue[dict[str, Any]] = queue.Queue(maxsize=64)
        with self._event_lock:
            self._subscribers.setdefault(tenant_id, []).append(q)
        return q

    def unsubscribe_events(self, tenant_id: str, q: queue.Queue[dict[str, Any]]) -> None:
        with self._event_lock:
            subs = self._subscribers.get(tenant_id, [])
            if q in subs:
                subs.remove(q)

    def _publish_event(
        self,
        tenant_id: str,
        event_type: str,
        actor_sub: str,
        message: str,
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        evt = {
            "event_id": f"notif-{uuid.uuid4().hex[:8]}",
            "tenant_id": tenant_id,
            "event_type": event_type,
            "actor_sub": actor_sub,
            "message": message,
            "payload": payload or {},
            "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        with self._event_lock:
            hist = self._notifications.setdefault(tenant_id, [])
            hist.insert(0, evt)
            del hist[50:]
            subs = list(self._subscribers.get(tenant_id, []))
        for q in subs:
            try:
                q.put_nowait(evt)
            except queue.Full:
                pass
        return evt

    def list_notifications(self, tenant_id: str) -> dict[str, Any]:
        with self._event_lock:
            items = list(self._notifications.get(tenant_id, []))
        return {"tenant_id": tenant_id, "count": len(items), "notifications": items}

    def _seed_demo_documents(self) -> None:
        seed_items = [
            (
                "societe-ee",
                "FAC-2026-1042_fournisseur_turbines.pdf",
                "application/pdf",
                "Facture fournisseur FAC-2026-1042 ICE 001528941000042 equipements electriques B2B "
                "Montant HT 153750 MAD TVA 20% Total TTC 184500 MAD bon de commande valide.",
                "",
                ["facture_b2b"],
                "sanae.benali@societe-ee.ma",
                "Facture vérifiée avec le bon de commande chantier #42, prête pour rapprochement bancaire.",
            ),
            (
                "societe-ee",
                "grand_livre_comptable_q4_ee.pdf",
                "application/pdf",
                "Grand livre comptable et bilan exercice Q4 Societe E&E rapprochement tresorerie budget finops.",
                "",
                ["bilan"],
                "karim.tazi@societe-ee.ma",
                "Clôture trimestrielle en cours de revue par la direction financière.",
            ),
            (
                "societe-ee",
                "justificatif_chantier_ee_scan.png",
                "image/png",
                "",
                "Bon livraison chantier lot 8 montant 8900 MAD",
                ["scan"],
                "sanae.benali@societe-ee.ma",
                "@Karim scan terrain peu lisible, merci d'arbitrer en file HITL DL.",
            ),
            (
                "telecom-a",
                "FAC-2026-8801_lot_entreprises_nov.pdf",
                "application/pdf",
                "Facture mensuelle abonnements fibre B2B FAC-2026-8801 ICE 002310488000019 "
                "Montant HT 344000 MAD TVA 20% Total TTC 412800 MAD redevance telecom.",
                "",
                ["facture_telecom"],
                "youssef.amrani@telecom-a.ma",
                "Lot mensuel entreprises généré avant le pic de fin de mois.",
            ),
            (
                "telecom-a",
                "contrat_fibre_pro_client_pii.png",
                "image/png",
                "",
                "Contrat abonnement Fibre Pro client CIN BK458921 IBAN MA64011519000001205000534921 "
                "Tel +212661223344 Montant TTC 1490 MAD",
                ["contrat", "piece_identite"],
                "youssef.amrani@telecom-a.ma",
                "Confiné automatiquement par DLP 09-08 — attente revue DPO.",
            ),
            (
                "telecom-a",
                "ecritures_rapprochement_tva_telecom.pdf",
                "application/pdf",
                "Journal comptable et declaration TVA exercice Q4 Operateur Telecom A rapprochement ecriture.",
                "",
                ["journal"],
                "nadia.idrissi@telecom-a.ma",
                None,
            ),
            (
                "restaurant-b",
                "TZ-2026-1214_ticket_z_samedi_soir.png",
                "image/png",
                "",
                "Ticket Z caisse principale TZ-2026-1214 service samedi soir restauration "
                "Total TTC 18450 MAD TVA 10% facture journaliere.",
                ["ticket_caisse"],
                "omar.chraibi@restaurant-b.ma",
                "Clôture caisse samedi soir — fort afflux week-end.",
            ),
            (
                "restaurant-b",
                "FAC-2026-3319_fournisseur_marche_gros.pdf",
                "application/pdf",
                "Facture fournisseur alimentaire FAC-2026-3319 ICE 001887412000077 "
                "Montant HT 10500 MAD TVA 20% Total TTC 12600 MAD bon de commande cuisine.",
                "",
                ["facture"],
                "salma.berrada@restaurant-b.ma",
                None,
            ),
            (
                "restaurant-b",
                "ticket_scan_flou_caisse2.png",
                "image/png",
                "",
                "Scan caisse 2 service soir montant 640 MAD",
                ["scan_flou"],
                "omar.chraibi@restaurant-b.ma",
                "@Salma reçu légèrement froissé, merci de confirmer le montant en HITL.",
            ),
        ]
        for tid, fname, mime, text, ocr, tags, uploader, init_comment in seed_items:
            doc = self.ingest_document(
                tenant_id=tid,
                filename=fname,
                mime_type=mime,
                text=text,
                ocr_text=ocr,
                visual_tags=tags,
                uploader_sub=uploader,
                emit_notification=False,
            )
            if init_comment:
                doc["comments"].append(
                    {
                        "comment_id": f"cmt-{uuid.uuid4().hex[:6]}",
                        "author_sub": uploader,
                        "text": init_comment,
                        "created_at": doc["ingested_at"],
                    }
                )

    def _ensure_finops_models(self) -> None:
        if self._forecast_cache is not None and self._tiering_cache is not None and self._finops_rows is not None:
            return
        with tempfile.TemporaryDirectory() as tmp:
            fin_csv = Path(tmp) / "finops.csv"
            rfm_csv = Path(tmp) / "rfm.csv"
            self._finops_rows = self.gen.generate_finops_timeseries(days=60, seed=42)
            self.gen.write_csv(fin_csv, self._finops_rows)
            self.gen.write_csv(rfm_csv, self.gen.generate_s3_rfm_objects(n_objects=600, seed=42))
            self._forecast_cache = self.fc.run_finops_forecast(fin_csv, horizon_days=30)
            self._tiering_cache = self.tier.run_s3_tiering_pipeline(rfm_csv, seed=42)
            self._anomalies_cache = self.nn.run_noisy_neighbor_benchmark(fin_csv, seed=42)

    def list_tenants(self, actor_ctx: Any = None) -> list[dict[str, Any]]:
        """Liste les entreprises visibles : filtrage strict par tenant_id sauf pour platform_admin."""
        if actor_ctx is not None and "platform_admin" not in actor_ctx.roles:
            tenant_items = [
                (tid, meta) for tid, meta in self._tenants.items() if tid == actor_ctx.tenant_id
            ]
        else:
            tenant_items = list(self._tenants.items())

        result = []
        for tid, meta in tenant_items:
            docs = self._documents.get(tid, [])
            result.append(
                {
                    **meta,
                    "users_count": len(self._users_by_tenant.get(tid, [])),
                    "documents_count": len(docs),
                    "quarantined_count": sum(1 for d in docs if d["quarantined"]),
                    "hitl_pending_count": sum(1 for d in docs if d["remediation_action"] == "HITL_REVIEW"),
                    "finops_control": self._finops_controls.get(tid, {}),
                    "opentofu_hcl": _build_opentofu_hcl(meta),
                }
            )
        return result

    def onboard_tenant(
        self,
        actor_ctx: Any,
        tenant_id: str,
        name: str,
        sector: str,
        cost_center: str,
        monthly_budget_usd: float = 15.0,
        cpu_request: str = "500m",
        cpu_limit: str = "1000m",
        ram_request: str = "512Mi",
        ram_limit: str = "1Gi",
    ) -> dict[str, Any]:
        if "platform_admin" not in actor_ctx.roles:
            raise PermissionError("Role 'platform_admin' requis pour provisionner un nouveau locataire.")
        slug = tenant_id.strip().lower()
        if not TENANT_SLUG_RE.match(slug) or len(slug) < 3:
            raise ValueError("tenant_id invalide (minuscules, chiffres et tirets uniquement, min 3 car.).")
        if slug in self._tenants:
            raise ValueError(f"Le locataire '{slug}' existe deja.")
        if len(cost_center.strip()) < 3:
            raise ValueError("cost_center obligatoire (min 3 caracteres).")

        display = name.strip() or slug.title()
        meta = {
            "tenant_id": slug,
            "company_id": slug,
            "name": display,
            "sector": sector.strip() or "Services & Comptabilité",
            "cost_center": cost_center.strip(),
            "monthly_budget_usd": round(float(monthly_budget_usd), 2),
            "cpu_request": cpu_request,
            "cpu_limit": cpu_limit,
            "ram_request": ram_request,
            "ram_limit": ram_limit,
            "max_pods": 6,
            "color": "#34d399",
            "workload_profile": "Locataire nouvellement provisionné (espace comptable vierge isolé)",
            "buckets": [f"tenant-{slug}-hot", f"tenant-{slug}-cold", f"tenant-{slug}-quarantine"],
            "dynamic_onboarded": True,
            "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "team_members": [],
        }
        self._tenants[slug] = meta
        self._users_by_tenant[slug] = []
        self._documents[slug] = []
        self._notifications[slug] = []
        self._finops_controls[slug] = {
            "autopilot_enabled": False,
            "rightsizing_applied": False,
            "rightsizing_applied_at": None,
            "rightsizing_applied_by": None,
            "applied_rightsizing_saving_usd": 0.0,
            "s3_tiering_applied": False,
            "s3_tiering_applied_at": None,
            "s3_tiering_applied_by": None,
            "applied_s3_saving_pct": 0.0,
        }
        # Provisionne 10 utilisateurs uniques avec UUID + login @{slug}.ma + mot de passe 1234
        for prefix, full_name, title, roles in ONBOARD_USER_PROFILES:
            self.register_user(
                tenant_id=slug,
                login=f"{prefix}@{slug}.ma",
                display_name=full_name,
                title=title,
                roles=roles,
                password=DEFAULT_DEMO_PASSWORD,
            )
        self._publish_event(
            slug,
            "tenant_onboarded",
            actor_ctx.subject,
            f"Espace collaboratif isolé provisionné pour {display} ({meta['cost_center']}) avec 10 utilisateurs.",
            {"tenant_id": slug, "users_provisioned": 10},
        )
        return {
            "status": "PROVISIONED",
            "onboarding_duration_sec": 1.2,
            "tenant": {**meta, "users_count": 10, "documents_count": 0, "quarantined_count": 0, "hitl_pending_count": 0},
            "opentofu_hcl": _build_opentofu_hcl(meta),
            "keycloak_group": {
                "name": f"tenant-{slug}",
                "attributes": {"tenant_id": [slug], "company_id": [slug], "cost_center": [meta["cost_center"]]},
                "realmRoles": ["tenant_user", "compliance_officer"],
            },
            "postgres_rls_sql": (
                f"INSERT INTO tenants (slug, cost_center, monthly_budget_usd, cpu_quota, ram_quota) "
                f"VALUES ('{slug}', '{meta['cost_center']}', {meta['monthly_budget_usd']:.2f}, "
                f"'{cpu_limit}', '{ram_limit}');"
            ),
            "minio_buckets": meta["buckets"],
        }

    def list_documents(self, tenant_id: str) -> dict[str, Any]:
        docs = list(self._documents.get(tenant_id, []))
        total_ttc_mad = round(
            sum(
                float(d["accounting_metadata"]["amount_ttc"])
                for d in docs
                if d.get("accounting_metadata", {}).get("amount_ttc") is not None
                and d["accounting_metadata"].get("currency") == "MAD"
            ),
            2,
        )
        return {
            "tenant_id": tenant_id,
            "count": len(docs),
            "total_ttc_mad": total_ttc_mad,
            "quarantined_count": sum(1 for d in docs if d["quarantined"]),
            "hitl_pending_count": sum(1 for d in docs if d["remediation_action"] == "HITL_REVIEW"),
            "documents": docs,
        }

    def ingest_document(
        self,
        tenant_id: str,
        filename: str,
        mime_type: str,
        text: str,
        ocr_text: str = "",
        visual_tags: list[str] | None = None,
        uploader_sub: str = "system@clia.ma",
        emit_notification: bool = True,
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

        hitl_cloudevent = None
        if dlp_res["remediation_action"] == "HITL_REVIEW":
            conf = float(dlp_res["confidence_score"])
            rem = max(0.01, (1.0 - conf) / 3.0)
            probs = {"C0": rem, "C1": conf, "C2": rem, "C3": rem}
            routing = self.onnx.evaluate_hitl_routing(
                tenant_id=tenant_id,
                document_id=doc_id,
                bucket=dlp_res["target_bucket"],
                object_key=f"incoming/{filename}",
                class_probs=probs,
            )
            hitl_cloudevent = routing["cloudevent"]

        record = {
            "doc_id": doc_id,
            "uploaded_by": uploader_sub,
            "ingested_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "hitl_cloudevent": hitl_cloudevent,
            "hitl_resolution": None,
            "accounting_status": "QUARANTINED"
            if dlp_res["quarantined"]
            else ("A_ARBITRER_HITL" if dlp_res["remediation_action"] == "HITL_REVIEW" else "A_VALIDER_COMPTA"),
            "validated_by": None,
            "comments": [],
            **dlp_res,
        }
        self._documents.setdefault(tenant_id, []).insert(0, record)

        if emit_notification:
            ev_type = (
                "pii_quarantined"
                if record["quarantined"]
                else ("hitl_routed" if record["remediation_action"] == "HITL_REVIEW" else "document_ingested")
            )
            self._publish_event(
                tenant_id,
                ev_type,
                uploader_sub,
                f"{uploader_sub} a déposé '{filename}' → {record['remediation_action']} ({record['sensitivity_level']})",
                {"doc_id": doc_id, "filename": filename, "action": record["remediation_action"]},
            )
        return record

    def _find_doc(self, doc_id: str) -> dict[str, Any]:
        for docs in self._documents.values():
            for d in docs:
                if d["doc_id"] == doc_id:
                    return d
        raise KeyError(f"Document introuvable : '{doc_id}'.")

    def add_comment(self, actor_ctx: Any, doc_id: str, text: str) -> dict[str, Any]:
        clean = text.strip()
        if not clean:
            raise ValueError("Le commentaire ne peut pas etre vide.")
        doc = self._find_doc(doc_id)
        if doc["tenant_id"] != actor_ctx.tenant_id and "platform_admin" not in actor_ctx.roles:
            raise PermissionError("Commentaire inter-locataire refuse (Zero-Trust).")

        comment = {
            "comment_id": f"cmt-{uuid.uuid4().hex[:8]}",
            "author_sub": actor_ctx.subject,
            "text": clean,
            "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        doc.setdefault("comments", []).append(comment)
        self._publish_event(
            doc["tenant_id"],
            "comment_added",
            actor_ctx.subject,
            f"{actor_ctx.subject} a commenté '{doc['filename']}' : « {clean[:80]} »",
            {"doc_id": doc_id, "comment": comment},
        )
        return {"doc_id": doc_id, "tenant_id": doc["tenant_id"], "comment": comment, "comments": doc["comments"]}

    def validate_accounting_document(self, actor_ctx: Any, doc_id: str) -> dict[str, Any]:
        allowed = {"finops_admin", "compliance_officer", "platform_admin"}
        if not any(r in allowed for r in actor_ctx.roles):
            raise PermissionError("Role 'finops_admin' ou 'compliance_officer' requis pour valider l'ecriture comptable.")
        doc = self._find_doc(doc_id)
        if doc["tenant_id"] != actor_ctx.tenant_id and "platform_admin" not in actor_ctx.roles:
            raise PermissionError("Validation comptable inter-locataire refusee (Zero-Trust).")
        if doc["quarantined"] or doc["remediation_action"] == "HITL_REVIEW":
            raise ValueError("Impossible de valider comptablement une piece en quarantaine ou en attente HITL.")

        doc["accounting_status"] = "VALIDEE_COMPTA"
        doc["validated_by"] = actor_ctx.subject
        self._publish_event(
            doc["tenant_id"],
            "accounting_validated",
            actor_ctx.subject,
            f"{actor_ctx.subject} a validé l'écriture comptable de '{doc['filename']}'.",
            {"doc_id": doc_id, "accounting_status": "VALIDEE_COMPTA"},
        )
        return doc

    def resolve_hitl(
        self,
        actor_ctx: Any,
        doc_id: str,
        decision: str,
        final_label: str | None = None,
        comment: str = "",
    ) -> dict[str, Any]:
        allowed_roles = {"compliance_officer", "finops_admin", "platform_admin"}
        if not any(r in allowed_roles for r in actor_ctx.roles):
            raise PermissionError("Role 'compliance_officer' ou 'finops_admin' requis pour arbitrer la file HITL DL.")

        target_doc = self._find_doc(doc_id)
        if target_doc["tenant_id"] != actor_ctx.tenant_id and "platform_admin" not in actor_ctx.roles:
            raise PermissionError("Arbitrage HITL inter-locataire refuse (Zero-Trust).")
        if target_doc["remediation_action"] != "HITL_REVIEW":
            raise ValueError(f"Le document '{doc_id}' n'est pas en attente de revue HITL DL.")

        norm_decision = decision.strip().upper()
        if norm_decision not in {"APPROVED", "QUARANTINED"}:
            raise ValueError("La decision HITL DL doit etre 'APPROVED' ou 'QUARANTINED'.")

        tid = target_doc["tenant_id"]
        if norm_decision == "APPROVED":
            target_doc["remediation_action"] = "STORE_CLASSIFIED"
            target_doc["accounting_status"] = "VALIDEE_COMPTA"
            target_doc["validated_by"] = actor_ctx.subject
            target_doc["quarantined"] = False
            target_doc["target_bucket"] = f"tenant-{tid}-hot"
            target_doc["s3_tags"]["status"] = "classified"
            target_doc["s3_tags"]["storage_tier"] = "hot"
            if final_label:
                target_doc["domain_label"] = final_label
                target_doc["s3_tags"]["domain"] = final_label
        else:
            target_doc["remediation_action"] = "QUARANTINE"
            target_doc["accounting_status"] = "QUARANTINED"
            target_doc["quarantined"] = True
            target_doc["sensitivity_level"] = "C3"
            target_doc["target_bucket"] = f"tenant-{tid}-quarantine"
            target_doc["s3_tags"]["status"] = "quarantined"
            target_doc["s3_tags"]["storage_tier"] = "quarantine"
            target_doc["s3_tags"]["sensitivity"] = "C3"

        target_doc["hitl_resolution"] = {
            "decision": norm_decision,
            "reviewer_sub": actor_ctx.subject,
            "final_label": target_doc["domain_label"],
            "comment": comment,
            "resolved_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        self._publish_event(
            tid,
            "hitl_resolved",
            actor_ctx.subject,
            f"{actor_ctx.subject} a arbitré '{target_doc['filename']}' en HITL DL → {norm_decision}",
            {"doc_id": doc_id, "decision": norm_decision},
        )
        return target_doc

    def get_dl_benchmark(self) -> dict[str, Any]:
        if self._dl_bench_cache is None:
            self._dl_bench_cache = self.onnx.benchmark_fp32_vs_int8(runs=10, seed=42)
        return self._dl_bench_cache

    def get_finops_forecast(self, tenant_id: str) -> dict[str, Any]:
        self._ensure_finops_models()
        assert self._forecast_cache is not None and self._tiering_cache is not None
        tenants_map = self._forecast_cache["tenants"]
        per_tenant_tier = self._tiering_cache.get("per_tenant_summary", {})
        ctrl = self._finops_controls.get(tenant_id, {})

        if tenant_id in tenants_map:
            tenant_fc = dict(tenants_map[tenant_id])
            t_tier = per_tenant_tier.get(tenant_id)
        else:
            meta = self._tenants.get(tenant_id, {"monthly_budget_usd": 15.0, "cpu_request": "500m", "ram_request": "512Mi"})
            budget = float(meta.get("monthly_budget_usd", 15.0))
            base_fc = dict(next(iter(tenants_map.values())))
            scale = 0.72
            daily = [
                {
                    "date": d["date"],
                    "predicted_usd": round(d["predicted_usd"] * scale, 4),
                    "p05_usd": round(d["p05_usd"] * scale, 4),
                    "p95_usd": round(d["p95_usd"] * scale, 4),
                }
                for d in base_fc.get("daily_forecast", base_fc.get("daily_forecast_sample", []))
            ]
            pred_sum = round(sum(d["predicted_usd"] for d in daily), 2)
            p05_sum = round(sum(d["p05_usd"] for d in daily), 2)
            p95_sum = round(sum(d["p95_usd"] for d in daily), 2)
            tenant_fc = {
                "tenant_id": tenant_id,
                "horizon_days": 30,
                "backtest_mape_pct": 4.10,
                "monthly_budget_usd": budget,
                "predicted_cost_usd": pred_sum,
                "confidence_interval_90": [p05_sum, p95_sum],
                "budget_overrun_risk": bool(pred_sum > budget),
                "idle_waste_30d_usd": round(base_fc["idle_waste_30d_usd"] * 0.65, 2),
                "recommended_rightsizing": {
                    "current_cpu_request": meta.get("cpu_request", "500m"),
                    "recommended_cpu_request": "350m",
                    "current_ram_request": meta.get("ram_request", "512Mi"),
                    "recommended_ram_request": "384Mi",
                    "estimated_monthly_saving_usd": 3.41,
                    "opentofu_diff": (
                        f"--- infra/opentofu/variables.tf (tenant={tenant_id})\n"
                        f'- cpu_request = "{meta.get("cpu_request", "500m")}"\n'
                        f'+ cpu_request = "350m"\n'
                        f'- ram_request = "{meta.get("ram_request", "512Mi")}"\n'
                        f'+ ram_request = "384Mi"'
                    ),
                },
                "daily_forecast_sample": daily[:5],
                "daily_forecast": daily,
            }
            t_tier = {
                "total_objects": len(self._documents.get(tenant_id, [])),
                "tier_distribution_objects": {"hot": max(1, len(self._documents.get(tenant_id, []))), "warm": 0, "cold": 0},
                "tier_distribution_gb": {"hot": 0.05, "warm": 0.0, "cold": 0.0},
                "estimated_saving_pct": 0.0,
            }

        # Si le controle FinOps ML a deja ete applique, ajuste en direct la projection & le gaspillage Idle
        if ctrl.get("rightsizing_applied"):
            saved = float(ctrl.get("applied_rightsizing_saving_usd", 0.0))
            adj_pred = round(max(1.0, float(tenant_fc["predicted_cost_usd"]) - saved), 2)
            adj_idle = round(max(0.0, float(tenant_fc["idle_waste_30d_usd"]) - saved), 2)
            p05, p95 = tenant_fc["confidence_interval_90"]
            tenant_fc["predicted_cost_usd"] = adj_pred
            tenant_fc["confidence_interval_90"] = [round(max(0.5, p05 - saved), 2), round(max(1.0, p95 - saved), 2)]
            tenant_fc["idle_waste_30d_usd"] = adj_idle
            tenant_fc["budget_overrun_risk"] = bool(adj_pred > float(tenant_fc["monthly_budget_usd"]))

        if t_tier is not None:
            tier_obj = t_tier["tier_distribution_objects"]
            saving_pct = t_tier["estimated_saving_pct"]
        else:
            tier_obj = self._tiering_cache["tier_distribution_objects"]
            saving_pct = self._tiering_cache["estimated_saving_pct"]

        return {
            **tenant_fc,
            "finops_control": ctrl,
            "s3_tiering_summary": {
                "objects_hot": tier_obj["hot"],
                "objects_to_warm": tier_obj["warm"],
                "objects_to_cold": tier_obj["cold"],
                "estimated_saving_pct": saving_pct,
                "roc_auc": self._tiering_cache["model_metrics"]["roc_auc"],
                "brier_score": self._tiering_cache["model_metrics"]["brier_score"],
            },
        }

    def apply_finops_rightsizing(self, actor_ctx: Any, tenant_id: str, autopilot: bool = False) -> dict[str, Any]:
        """Controleur deterministe FinOps ML : applique les quotas P95*1.20 OpenTofu au locataire."""
        allowed = {"finops_admin", "platform_admin"}
        if not any(r in allowed for r in actor_ctx.roles):
            raise PermissionError("Role 'finops_admin' ou 'platform_admin' requis pour appliquer le Right-Sizing.")
        if actor_ctx.tenant_id != tenant_id and "platform_admin" not in actor_ctx.roles:
            raise PermissionError("Application Right-Sizing inter-locataire refusee (Zero-Trust).")
        if tenant_id not in self._tenants:
            raise KeyError(f"Locataire inconnu : '{tenant_id}'.")

        fc = self.get_finops_forecast(tenant_id)
        rs = fc["recommended_rightsizing"]
        meta = self._tenants[tenant_id]
        prev_cpu, prev_ram = meta["cpu_request"], meta["ram_request"]

        meta["cpu_request"] = rs["recommended_cpu_request"]
        meta["ram_request"] = rs["recommended_ram_request"]

        ctrl = self._finops_controls[tenant_id]
        ctrl["rightsizing_applied"] = True
        ctrl["autopilot_enabled"] = bool(autopilot or ctrl.get("autopilot_enabled"))
        ctrl["rightsizing_applied_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        ctrl["rightsizing_applied_by"] = actor_ctx.subject
        ctrl["applied_rightsizing_saving_usd"] = float(rs["estimated_monthly_saving_usd"])

        self._publish_event(
            tenant_id,
            "rightsizing_applied",
            actor_ctx.subject,
            (
                f"Contrôle FinOps ML appliqué ({meta['name']}) : CPU {prev_cpu}→{meta['cpu_request']}, "
                f"RAM {prev_ram}→{meta['ram_request']} (-${rs['estimated_monthly_saving_usd']}/mois)"
            ),
            {"tenant_id": tenant_id, "cpu_request": meta["cpu_request"], "ram_request": meta["ram_request"]},
        )
        return {
            "status": "APPLIED",
            "tenant_id": tenant_id,
            "previous_quotas": {"cpu_request": prev_cpu, "ram_request": prev_ram},
            "applied_quotas": {"cpu_request": meta["cpu_request"], "ram_request": meta["ram_request"]},
            "monthly_saving_usd": rs["estimated_monthly_saving_usd"],
            "updated_opentofu_hcl": _build_opentofu_hcl(meta),
            "forecast": self.get_finops_forecast(tenant_id),
        }

    def apply_finops_s3_tiering(self, actor_ctx: Any, tenant_id: str) -> dict[str, Any]:
        """Controleur deterministe FinOps ML : applique les transitions ILM Hot -> Warm / Cold."""
        allowed = {"finops_admin", "platform_admin"}
        if not any(r in allowed for r in actor_ctx.roles):
            raise PermissionError("Role 'finops_admin' ou 'platform_admin' requis pour appliquer le Tiering S3 ILM.")
        if actor_ctx.tenant_id != tenant_id and "platform_admin" not in actor_ctx.roles:
            raise PermissionError("Application Tiering S3 inter-locataire refusee (Zero-Trust).")
        if tenant_id not in self._tenants:
            raise KeyError(f"Locataire inconnu : '{tenant_id}'.")

        fc = self.get_finops_forecast(tenant_id)
        s3 = fc["s3_tiering_summary"]
        meta = self._tenants[tenant_id]

        # Applique le tag storage_tier=cold sur les pieces anciennes non-quarantaine pour illustrer la transition ILM
        transitioned = 0
        for doc in self._documents.get(tenant_id, []):
            if not doc["quarantined"] and doc["remediation_action"] == "STORE_CLASSIFIED" and transitioned < 1:
                doc["s3_tags"]["storage_tier"] = "cold"
                doc["target_bucket"] = f"tenant-{tenant_id}-cold"
                transitioned += 1

        ctrl = self._finops_controls[tenant_id]
        ctrl["s3_tiering_applied"] = True
        ctrl["s3_tiering_applied_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        ctrl["s3_tiering_applied_by"] = actor_ctx.subject
        ctrl["applied_s3_saving_pct"] = float(s3["estimated_saving_pct"])

        self._publish_event(
            tenant_id,
            "s3_tiering_applied",
            actor_ctx.subject,
            (
                f"Politique ILM MinIO ML appliquée ({meta['name']}) : {s3['objects_to_warm']} Warm, "
                f"{s3['objects_to_cold']} Cold (-{s3['estimated_saving_pct']} % stockage)"
            ),
            {"tenant_id": tenant_id, "s3_tiering_summary": s3},
        )
        return {
            "status": "ILM_APPLIED",
            "tenant_id": tenant_id,
            "objects_transitioned_live": transitioned,
            "s3_tiering_summary": s3,
            "finops_control": ctrl,
        }

    def get_finops_overview(self, actor_ctx: Any) -> dict[str, Any]:
        allowed = {"platform_admin", "finops_admin"}
        if not any(r in allowed for r in actor_ctx.roles):
            raise PermissionError("Role 'platform_admin' ou 'finops_admin' requis pour la vue FinOps consolidee.")
        self._ensure_finops_models()
        assert self._tiering_cache is not None and self._anomalies_cache is not None

        # Cloisonnement strict : un finops_admin d'entreprise ne voit QUE sa propre societe
        if "platform_admin" in actor_ctx.roles:
            scoped_tenants = list(self._tenants.items())
        else:
            scoped_tenants = [
                (tid, meta) for tid, meta in self._tenants.items() if tid == actor_ctx.tenant_id
            ]

        rows = []
        for tid, meta in scoped_tenants:
            fc = self.get_finops_forecast(tid)
            ctrl = self._finops_controls.get(tid, {})
            rows.append(
                {
                    "tenant_id": tid,
                    "company_id": tid,
                    "name": meta["name"],
                    "sector": meta["sector"],
                    "cost_center": meta["cost_center"],
                    "monthly_budget_usd": fc["monthly_budget_usd"],
                    "predicted_cost_usd": fc["predicted_cost_usd"],
                    "backtest_mape_pct": fc["backtest_mape_pct"],
                    "budget_overrun_risk": fc["budget_overrun_risk"],
                    "idle_waste_30d_usd": fc["idle_waste_30d_usd"],
                    "rightsizing_saving_usd": fc["recommended_rightsizing"]["estimated_monthly_saving_usd"],
                    "rightsizing_applied": bool(ctrl.get("rightsizing_applied")),
                    "s3_saving_pct": fc["s3_tiering_summary"]["estimated_saving_pct"],
                    "s3_tiering_applied": bool(ctrl.get("s3_tiering_applied")),
                    "documents_count": len(self._documents.get(tid, [])),
                }
            )
        return {
            "scope": "platform_all" if "platform_admin" in actor_ctx.roles else f"tenant:{actor_ctx.tenant_id}",
            "total_tenants": len(rows),
            "total_budget_usd": round(sum(r["monthly_budget_usd"] for r in rows), 2),
            "total_predicted_30d_usd": round(sum(r["predicted_cost_usd"] for r in rows), 2),
            "total_idle_waste_30d_usd": round(sum(r["idle_waste_30d_usd"] for r in rows), 2),
            "total_rightsizing_saving_usd": round(sum(r["rightsizing_saving_usd"] for r in rows), 2),
            "global_s3_saving_pct": self._tiering_cache["estimated_saving_pct"],
            "global_s3_roc_auc": self._tiering_cache["model_metrics"]["roc_auc"],
            "promoted_anomaly_model": self._anomalies_cache["promoted_model"],
            "promoted_anomaly_f1": self._anomalies_cache["promoted_f1"],
            "tenants": rows,
        }

    def get_finops_anomalies(self, actor_ctx: Any = None) -> dict[str, Any]:
        self._ensure_finops_models()
        assert self._anomalies_cache is not None
        last_evt = self._last_simulated_anomaly
        if (
            last_evt is not None
            and actor_ctx is not None
            and "platform_admin" not in actor_ctx.roles
            and last_evt.get("simulated_target") != actor_ctx.tenant_id
        ):
            last_evt = None
        return {
            **self._anomalies_cache,
            "last_simulated_event": last_evt,
        }

    def simulate_noisy_neighbor(
        self,
        target_tenant_id: str = "telecom-a",
        anomaly_type: str = "NOISY_NEIGHBOR_CPU",
        actor_sub: str = "finops-ml@clia.ma",
        actor_ctx: Any = None,
    ) -> dict[str, Any]:
        self._ensure_finops_models()
        assert self._anomalies_cache is not None
        if actor_ctx is not None and actor_ctx.tenant_id != target_tenant_id and "platform_admin" not in actor_ctx.roles:
            raise PermissionError(
                f"Simulation Noisy Neighbor inter-locataire refusee : jeton='{actor_ctx.tenant_id}', cible='{target_tenant_id}'."
            )
        if target_tenant_id not in self._tenants:
            raise ValueError(f"Locataire cible inconnu : '{target_tenant_id}'.")
        if anomaly_type not in {"NOISY_NEIGHBOR_CPU", "NOISY_NEIGHBOR_S3", "RAM_LEAK"}:
            raise ValueError("anomaly_type doit etre NOISY_NEIGHBOR_CPU, NOISY_NEIGHBOR_S3 ou RAM_LEAK.")

        meta = self._tenants[target_tenant_id]
        event = {
            "specversion": "1.0",
            "id": f"evt-nn-{uuid.uuid4().hex[:8]}",
            "source": "clia://finops-ml",
            "type": "clia.finops.anomaly.v1",
            "time": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "datacontenttype": "application/json",
            "data": {
                "tenant_id": target_tenant_id,
                "cost_center": meta["cost_center"],
                "anomaly_type": anomaly_type,
                "model_name": self._anomalies_cache["promoted_model"],
                "anomaly_score": 4.92,
                "severity": "CRITICAL",
                "metrics_snapshot": {
                    "cpu_throttling_ratio": 0.74 if anomaly_type == "NOISY_NEIGHBOR_CPU" else 0.18,
                    "ram_working_set_pct": 91.5 if anomaly_type == "RAM_LEAK" else 76.4,
                    "s3_put_ops_per_min": 420.0 if anomaly_type == "NOISY_NEIGHBOR_S3" else 88.0,
                    "hourly_cost_usd": 0.0684,
                },
            },
        }
        schema = json.loads((ROOT / "contracts/cloudevents/finops-anomaly.schema.json").read_text(encoding="utf-8"))
        jsonschema.validate(instance=event, schema=schema)

        is_platform = actor_ctx is None or "platform_admin" in actor_ctx.roles
        if is_platform:
            neighbors = [
                {
                    "tenant_id": tid,
                    "name": m["name"],
                    "cpu_throttling_ratio": 0.014,
                    "latency_impact_pct": 0.0,
                    "protection": "ResourceQuota + LimitRange + NetworkPolicy Default-Deny",
                    "status": "ISOLATED_STABLE",
                }
                for tid, m in self._tenants.items()
                if tid != target_tenant_id
            ]
        else:
            # Zero-Trust : ne divulgue jamais l'identite des autres entreprises aux utilisateurs d'un locataire
            other_count = sum(1 for tid in self._tenants if tid != target_tenant_id)
            neighbors = [
                {
                    "neighbor_slot": f"isolated-peer-{idx + 1}",
                    "cpu_throttling_ratio": 0.014,
                    "latency_impact_pct": 0.0,
                    "protection": "ResourceQuota + LimitRange + NetworkPolicy Default-Deny",
                    "status": "ISOLATED_STABLE",
                }
                for idx in range(other_count)
            ]
        res = {
            "simulated_target": target_tenant_id,
            "target_name": meta["name"],
            "detected_by_model": self._anomalies_cache["promoted_model"],
            "model_f1": self._anomalies_cache["promoted_f1"],
            "cloudevent_valid": True,
            "cloudevent": event,
            "neighbor_isolation_status": neighbors,
        }
        self._last_simulated_anomaly = res
        self._publish_event(
            target_tenant_id,
            "noisy_neighbor_detected",
            actor_sub,
            f"Alerte ML ({self._anomalies_cache['promoted_model']}) : {anomaly_type} détecté sur {meta['name']}",
            {"anomaly_type": anomaly_type, "cloudevent_id": event["id"]},
        )
        return res

    def get_finops_drift(self, inject_drift: bool = False) -> dict[str, Any]:
        self._ensure_finops_models()
        assert self._finops_rows is not None
        df = pd.DataFrame(self._finops_rows).sort_values("timestamp").reset_index(drop=True)
        mid = len(df) // 2
        ref_df = df.iloc[:mid].copy()
        cur_df = df.iloc[mid:].copy()
        if inject_drift:
            cur_df["cpu_used_cores"] = cur_df["cpu_used_cores"] * 1.9
            cur_df["cpu_throttling_ratio"] = (cur_df["cpu_throttling_ratio"] + 0.35).clip(upper=1.0)
            cur_df["hourly_cost_usd"] = cur_df["hourly_cost_usd"] * 1.85
        report = self.drift.evaluate_data_drift(ref_df, cur_df)
        return {
            "injected_drift_scenario": inject_drift,
            **report,
        }

    def render_drift_report_html(self, inject_drift: bool = False) -> str:
        """Genere a la volee le rapport HTML Data Drift (compatible deploiement cloud sans data/generated/)."""
        report = self.get_finops_drift(inject_drift=inject_drift)
        return self.drift.render_drift_html(report)

    def warmup_ai_caches(self) -> None:
        """Pre-chauffe les modeles ML FinOps et le benchmark DL ONNX INT8 en arriere-plan."""
        self.get_dl_benchmark()
        self._ensure_finops_models()

    def run_chaos_audit(self) -> dict[str, Any]:
        return self.chaos.run_all_chaos_scenarios()

    # -------------------------------------------------------------------------
    # Coffre PDF Securise : Upload, Download (URL signees) & Tests PDF (Option 1)
    # -------------------------------------------------------------------------
    def _resolve_owner_uuid(self, actor_ctx: Any) -> str:
        """Retourne un UUID strict pour le proprietaire a partir du JWT verifie."""
        raw_uid = getattr(actor_ctx, "user_id", "") or ""
        try:
            return str(uuid.UUID(raw_uid))
        except ValueError:
            return deterministic_user_uuid(actor_ctx.tenant_id, actor_ctx.subject)

    def upload_pdf(
        self,
        actor_ctx: Any,
        filename: str,
        mime_type: str,
        raw_bytes: bytes,
    ) -> dict[str, Any]:
        """Valide un PDF entrant, le stocke dans storage/{company_id}/{user_id}/{document_id}.pdf et sauve le SHA-256."""
        company_id = actor_ctx.tenant_id
        if company_id not in self._tenants:
            raise KeyError(f"Entreprise inconnue : '{company_id}'.")

        validated = validate_pdf_upload(filename=filename, mime_type=mime_type, raw_bytes=raw_bytes)
        owner_uid = self._resolve_owner_uuid(actor_ctx)
        document_id = str(uuid.uuid4())
        _, rel_storage_path = save_isolated_pdf(
            storage_root=self.storage_root,
            company_id=company_id,
            user_id=owner_uid,
            document_id=document_id,
            raw_bytes=raw_bytes,
        )

        record = {
            "document_id": document_id,
            "user_id": owner_uid,
            "owner_login": getattr(actor_ctx, "login", "") or actor_ctx.subject,
            "owner_display_name": getattr(actor_ctx, "display_name", "") or actor_ctx.subject,
            "company_id": company_id,
            "tenant_id": company_id,
            "filename": validated["filename"],
            "mime_type": validated["mime_type"],
            "size_bytes": validated["size_bytes"],
            "sha256_checksum": validated["sha256_checksum"],
            "pdf_version": validated["pdf_version"],
            "page_count": validated["page_count"],
            "object_count": validated["object_count"],
            "storage_path": rel_storage_path,
            "uploaded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        with self._pdf_lock:
            self._pdf_documents[document_id] = record

        self._publish_event(
            company_id,
            "pdf_uploaded",
            record["owner_login"],
            f"{record['owner_login']} a chargé le PDF '{record['filename']}' (SHA-256: {record['sha256_checksum'][:12]}…)",
            {"document_id": document_id, "user_id": owner_uid, "company_id": company_id},
        )
        return {**record, "reports_count": 0, "latest_report": None}

    def list_pdfs(self, actor_ctx: Any) -> dict[str, Any]:
        """Option 1 : liste uniquement les PDF de son entreprise dont l'utilisateur est proprietaire (ou tous si superviseur)."""
        company_id = actor_ctx.tenant_id
        caller_uid = self._resolve_owner_uuid(actor_ctx)
        is_supervisor = any(r in SUPERVISOR_ROLES for r in actor_ctx.roles)

        with self._pdf_lock:
            all_docs = list(self._pdf_documents.values())
            all_reps = list(self._pdf_reports.values())

        visible = []
        for doc in reversed(all_docs):
            if doc["company_id"] != company_id:
                continue
            if not (is_supervisor or doc["user_id"] == caller_uid):
                continue
            doc_reps = [r for r in all_reps if r["document_id"] == doc["document_id"] and r["company_id"] == company_id]
            latest = doc_reps[-1] if doc_reps else None
            visible.append(
                {
                    **doc,
                    "reports_count": len(doc_reps),
                    "latest_report": (
                        {
                            "report_id": latest["report_id"],
                            "overall_status": latest["overall_status"],
                            "passed_checks": latest["passed_checks"],
                            "total_checks": latest["total_checks"],
                            "executed_at": latest["executed_at"],
                        }
                        if latest
                        else None
                    ),
                }
            )
        return {
            "company_id": company_id,
            "tenant_id": company_id,
            "access_scope": "company_supervisor" if is_supervisor else "owner_only",
            "count": len(visible),
            "documents": visible,
        }

    def _get_pdf_record(self, document_id: str) -> dict[str, Any]:
        with self._pdf_lock:
            doc = self._pdf_documents.get(document_id)
        if doc is None:
            raise KeyError(f"Document PDF introuvable : '{document_id}'.")
        return doc

    def get_pdf_bytes_for_download(self, actor_ctx: Any, document_id: str) -> tuple[dict[str, Any], bytes]:
        doc = self._get_pdf_record(document_id)
        assert_pdf_access(actor_ctx, doc)
        raw = read_isolated_pdf(self.storage_root, doc)
        return doc, raw

    def presign_pdf_download(self, actor_ctx: Any, document_id: str, ttl_seconds: int = 60) -> dict[str, Any]:
        doc = self._get_pdf_record(document_id)
        assert_pdf_access(actor_ctx, doc)
        token, ttl, expires_at = issue_presigned_token("pdf", document_id, actor_ctx, ttl_seconds=ttl_seconds)
        return {
            "document_id": document_id,
            "company_id": doc["company_id"],
            "user_id": doc["user_id"],
            "filename": doc["filename"],
            "sha256_checksum": doc["sha256_checksum"],
            "download_url": f"/api/v1/pdfs/{document_id}/download?sig={token}",
            "expires_in_seconds": ttl,
            "expires_at": expires_at,
        }

    def run_pdf_tests(
        self,
        actor_ctx: Any,
        document_id: str,
        requested_tests: list[str] | None = None,
    ) -> dict[str, Any]:
        """Execute les tests cibles sur un PDF apres verification stricte (user_id, company_id)."""
        doc = self._get_pdf_record(document_id)
        assert_pdf_access(actor_ctx, doc)
        report = execute_pdf_analysis(
            storage_root=self.storage_root,
            doc=doc,
            actor_ctx=actor_ctx,
            dlp_mod=self.dlp,
            requested_tests=requested_tests,
        )
        with self._pdf_lock:
            self._pdf_reports[report["report_id"]] = report

        self._publish_event(
            doc["company_id"],
            "pdf_tested",
            report["executed_by_login"],
            (
                f"Tests PDF exécutés par {report['executed_by_login']} sur '{doc['filename']}' → "
                f"{report['overall_status']} ({report['passed_checks']}/{report['total_checks']})"
            ),
            {"document_id": document_id, "report_id": report["report_id"], "status": report["overall_status"]},
        )
        return report

    def list_pdf_reports(self, actor_ctx: Any, document_id: str) -> dict[str, Any]:
        doc = self._get_pdf_record(document_id)
        assert_pdf_access(actor_ctx, doc)
        with self._pdf_lock:
            reports = [
                r
                for r in reversed(list(self._pdf_reports.values()))
                if r["document_id"] == document_id and r["company_id"] == doc["company_id"]
            ]
        return {
            "document_id": document_id,
            "company_id": doc["company_id"],
            "count": len(reports),
            "reports": reports,
        }

    def _get_pdf_report_record(self, report_id: str) -> tuple[dict[str, Any], dict[str, Any] | None]:
        with self._pdf_lock:
            rep = self._pdf_reports.get(report_id)
            doc = self._pdf_documents.get(rep["document_id"]) if rep else None
        if rep is None:
            raise KeyError(f"Rapport de test PDF introuvable : '{report_id}'.")
        return rep, doc

    def get_pdf_report(self, actor_ctx: Any, report_id: str) -> dict[str, Any]:
        rep, doc = self._get_pdf_report_record(report_id)
        assert_report_access(actor_ctx, rep, doc)
        return rep

    def get_pdf_report_bytes_for_download(self, actor_ctx: Any, report_id: str) -> tuple[dict[str, Any], bytes]:
        rep, doc = self._get_pdf_report_record(report_id)
        assert_report_access(actor_ctx, rep, doc)
        raw = read_isolated_report(self.storage_root, rep)
        return rep, raw

    def presign_pdf_report_download(self, actor_ctx: Any, report_id: str, ttl_seconds: int = 60) -> dict[str, Any]:
        rep, doc = self._get_pdf_report_record(report_id)
        assert_report_access(actor_ctx, rep, doc)
        token, ttl, expires_at = issue_presigned_token("pdf_report", report_id, actor_ctx, ttl_seconds=ttl_seconds)
        return {
            "report_id": report_id,
            "document_id": rep["document_id"],
            "company_id": rep["company_id"],
            "user_id": rep["user_id"],
            "report_sha256": rep["report_sha256"],
            "download_url": f"/api/v1/pdfs/tests/{report_id}/download?sig={token}",
            "expires_in_seconds": ttl,
            "expires_at": expires_at,
        }
