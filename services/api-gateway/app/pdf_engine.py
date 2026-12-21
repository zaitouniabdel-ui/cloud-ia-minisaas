"""Moteur PDF securise multi-tenant : validation, stockage isole, URL signees HMAC et tests PDF."""

from __future__ import annotations

import base64
import hashlib
import hmac
import io
import json
import os
import re
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

if __package__:
    from .auth import TENANT_SLUG_RE, TenantContext
else:
    _gw_dir = str(Path(__file__).resolve().parents[1])
    if _gw_dir not in sys.path:
        sys.path.insert(0, _gw_dir)
    from app.auth import TENANT_SLUG_RE, TenantContext

MAX_PDF_SIZE_BYTES = 5 * 1024 * 1024  # 5 MiB
ALLOWED_PDF_TESTS = ("integrity", "structure", "extraction", "compliance")
SUPERVISOR_ROLES = frozenset({"compliance_officer", "finops_admin"})
PDF_PRESIGN_SECRET = os.getenv("CLIA_PRESIGN_SECRET", "clia-pdf-presigned-hmac-secret-2026").encode("utf-8")

_PDF_HEADER_RE = re.compile(rb"^%PDF-([12]\.[0-7])")
_PDF_OBJ_RE = re.compile(rb"\b\d+\s+\d+\s+obj\b")
_PDF_PAGE_RE = re.compile(rb"/Type\s*/Page\b(?!s)")
_PDF_INFO_FIELD_RE = {
    "title": re.compile(rb"/Title\s*\(((?:\\.|[^()\\]){1,240})\)"),
    "author": re.compile(rb"/Author\s*\(((?:\\.|[^()\\]){1,240})\)"),
    "creator": re.compile(rb"/Creator\s*\(((?:\\.|[^()\\]){1,240})\)"),
    "producer": re.compile(rb"/Producer\s*\(((?:\\.|[^()\\]){1,240})\)"),
    "subject": re.compile(rb"/Subject\s*\(((?:\\.|[^()\\]){1,240})\)"),
}
_DANGEROUS_PDF_TOKENS = (b"/JavaScript", b"/JS", b"/Launch", b"/OpenAction", b"/EmbeddedFile")


class UnsupportedMediaTypeError(ValueError):
    """Erreur levee lorsque le type MIME n'est pas strictement application/pdf (HTTP 415)."""


class PayloadTooLargeError(ValueError):
    """Erreur levee lorsque la taille depasse la limite maximale autorisee (HTTP 413)."""


def sanitize_pdf_filename(raw_name: str) -> str:
    """Nettoie le nom de fichier contre toute traversee de repertoire et impose l'extension .pdf."""
    base = Path((raw_name or "document.pdf").replace("\\", "/")).name.strip()
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", base).strip("._")
    if not cleaned:
        cleaned = "document.pdf"
    if not cleaned.lower().endswith(".pdf"):
        raise ValueError("Le fichier doit porter l'extension '.pdf'.")
    return cleaned[:180]


def parse_multipart_file(content_type: str, raw_body: bytes) -> tuple[str, str, bytes]:
    """Parse un corps HTTP multipart/form-data (stdlib pur, compatible Python 3.11-3.15)."""
    match = re.search(r'boundary=(?:"([^"]+)"|([^;\s]+))', content_type, flags=re.IGNORECASE)
    if not match:
        raise ValueError("En-tete multipart/form-data invalide : boundary absent.")
    boundary = (match.group(1) or match.group(2)).encode("utf-8")
    delim = b"--" + boundary
    parts = raw_body.split(delim)
    for part in parts[1:]:
        if part.startswith(b"--"):
            break
        if part.startswith(b"\r\n"):
            part = part[2:]
        if part.endswith(b"\r\n"):
            part = part[:-2]
        sep = part.find(b"\r\n\r\n")
        if sep == -1:
            continue
        header_block = part[:sep].decode("utf-8", errors="replace")
        file_bytes = part[sep + 4 :]
        fn_match = re.search(r'filename="([^"]+)"', header_block)
        if not fn_match:
            continue
        ct_match = re.search(r"Content-Type:\s*([^\r\n;]+)", header_block, flags=re.IGNORECASE)
        part_mime = ct_match.group(1).strip().lower() if ct_match else "application/octet-stream"
        return fn_match.group(1), part_mime, file_bytes
    raise ValueError("Aucun fichier PDF trouve dans le formulaire multipart/form-data.")


def validate_pdf_upload(
    filename: str,
    mime_type: str,
    raw_bytes: bytes,
    max_bytes: int = MAX_PDF_SIZE_BYTES,
) -> dict[str, Any]:
    """Valide strictement MIME, taille, extension, en-tete %PDF-, %%EOF, objets et calcule le SHA-256."""
    norm_mime = (mime_type or "").split(";", 1)[0].strip().lower()
    if norm_mime != "application/pdf":
        raise UnsupportedMediaTypeError(
            f"Type MIME non autorise : '{norm_mime}'. Seul 'application/pdf' est accepte."
        )

    safe_name = sanitize_pdf_filename(filename)

    if not raw_bytes:
        raise ValueError("Le fichier PDF est vide (0 octet).")
    if len(raw_bytes) > max_bytes:
        raise PayloadTooLargeError(
            f"Fichier trop volumineux ({len(raw_bytes)} octets > limite {max_bytes} octets)."
        )

    hdr_match = _PDF_HEADER_RE.match(raw_bytes[:32])
    if not hdr_match:
        raise ValueError("Integrite PDF invalide : signature binaire '%PDF-1.x/2.x' absente en tete de fichier.")
    pdf_version = hdr_match.group(1).decode("ascii")

    tail = raw_bytes[-2048:]
    if b"%%EOF" not in tail:
        raise ValueError("Integrite PDF invalide : marqueur de fin '%%EOF' absent ou fichier tronque.")

    obj_count = len(_PDF_OBJ_RE.findall(raw_bytes))
    if obj_count == 0 or b"endobj" not in raw_bytes:
        raise ValueError("Structure PDF invalide : aucun objet PDF valide detecte.")

    page_count = max(1, len(_PDF_PAGE_RE.findall(raw_bytes)))
    sha256_hex = hashlib.sha256(raw_bytes).hexdigest()

    return {
        "filename": safe_name,
        "mime_type": "application/pdf",
        "size_bytes": len(raw_bytes),
        "sha256_checksum": sha256_hex,
        "pdf_version": pdf_version,
        "page_count": page_count,
        "object_count": obj_count,
    }


def _safe_isolated_path(storage_root: Path, company_id: str, user_id: str, *subparts: str) -> Path:
    """Construit un chemin strictement confine dans storage_root/{company_id}/{user_id}/..."""
    if not TENANT_SLUG_RE.match(company_id):
        raise ValueError(f"company_id invalide : '{company_id}'.")
    norm_uid = str(uuid.UUID(user_id))
    root_resolved = storage_root.resolve()
    target = (root_resolved / company_id / norm_uid).joinpath(*subparts).resolve()
    if not target.is_relative_to(root_resolved):
        raise PermissionError("Tentative de traversee de repertoire hors stockage isole bloquee.")
    return target


def save_isolated_pdf(
    storage_root: Path,
    company_id: str,
    user_id: str,
    document_id: str,
    raw_bytes: bytes,
) -> tuple[Path, str]:
    """Enregistre le binaire PDF dans storage/{company_id}/{user_id}/{document_id}.pdf."""
    norm_doc_id = str(uuid.UUID(document_id))
    norm_uid = str(uuid.UUID(user_id))
    dest = _safe_isolated_path(storage_root, company_id, norm_uid, f"{norm_doc_id}.pdf")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(raw_bytes)
    rel_display = f"/storage/{company_id}/{norm_uid}/{norm_doc_id}.pdf"
    return dest, rel_display


def read_isolated_pdf(storage_root: Path, doc: dict[str, Any]) -> bytes:
    """Lit le PDF depuis l'espace isole et reverifie son empreinte SHA-256 avant envoi."""
    path = _safe_isolated_path(storage_root, doc["company_id"], doc["user_id"], f"{doc['document_id']}.pdf")
    if not path.exists():
        raise FileNotFoundError(f"Fichier PDF introuvable dans le stockage isole : {doc['document_id']}.")
    raw = path.read_bytes()
    actual_sha = hashlib.sha256(raw).hexdigest()
    if not hmac.compare_digest(actual_sha, doc["sha256_checksum"]):
        raise RuntimeError("Alerte integrite : le checksum SHA-256 sur disque ne correspond plus a la base.")
    return raw


def save_isolated_report(
    storage_root: Path,
    company_id: str,
    user_id: str,
    report_id: str,
    report_payload: dict[str, Any],
) -> tuple[Path, str, str]:
    """Sauvegarde le rapport de tests JSON dans storage/{company_id}/{user_id}/reports/{report_id}.json."""
    norm_rep_id = str(uuid.UUID(report_id))
    norm_uid = str(uuid.UUID(user_id))
    dest = _safe_isolated_path(storage_root, company_id, norm_uid, "reports", f"{norm_rep_id}.json")
    dest.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(report_payload, ensure_ascii=False, indent=2).encode("utf-8")
    dest.write_bytes(raw)
    sha256_hex = hashlib.sha256(raw).hexdigest()
    rel_display = f"/storage/{company_id}/{norm_uid}/reports/{norm_rep_id}.json"
    return dest, rel_display, sha256_hex


def read_isolated_report(storage_root: Path, report: dict[str, Any]) -> bytes:
    """Lit le rapport de test JSON et verifie son empreinte SHA-256."""
    path = _safe_isolated_path(
        storage_root,
        report["company_id"],
        report["user_id"],
        "reports",
        f"{report['report_id']}.json",
    )
    if not path.exists():
        raise FileNotFoundError(f"Rapport de test introuvable : {report['report_id']}.")
    raw = path.read_bytes()
    actual_sha = hashlib.sha256(raw).hexdigest()
    if not hmac.compare_digest(actual_sha, report["report_sha256"]):
        raise RuntimeError("Alerte integrite : checksum SHA-256 du rapport de test altere.")
    return raw


def assert_pdf_access(actor_ctx: TenantContext, doc: dict[str, Any]) -> None:
    """Option 1 : impermeable inter-entreprises; intra-entreprise = proprietaire OU superviseur."""
    if doc["company_id"] != actor_ctx.tenant_id:
        raise PermissionError(
            f"Acces inter-entreprise refuse au document PDF : jeton='{actor_ctx.tenant_id}', "
            f"entreprise_document='{doc['company_id']}'."
        )
    is_owner = bool(actor_ctx.user_id and doc["user_id"] == actor_ctx.user_id)
    is_company_supervisor = any(r in SUPERVISOR_ROLES for r in actor_ctx.roles)
    if not (is_owner or is_company_supervisor):
        raise PermissionError(
            "Acces refuse : seul le proprietaire (user_id) ou un superviseur "
            "(compliance_officer / finops_admin) de la meme entreprise peut acceder a ce PDF."
        )


def assert_report_access(actor_ctx: TenantContext, report: dict[str, Any], doc: dict[str, Any] | None = None) -> None:
    """Applique les memes regles strictes de cloisonnement (Option 1) aux rapports de tests PDF."""
    if report["company_id"] != actor_ctx.tenant_id:
        raise PermissionError(
            f"Acces inter-entreprise refuse au rapport PDF : jeton='{actor_ctx.tenant_id}', "
            f"entreprise_rapport='{report['company_id']}'."
        )
    owner_uid = doc["user_id"] if doc else report.get("owner_user_id", report["user_id"])
    is_owner_or_runner = bool(
        actor_ctx.user_id and actor_ctx.user_id in {owner_uid, report["user_id"]}
    )
    is_company_supervisor = any(r in SUPERVISOR_ROLES for r in actor_ctx.roles)
    if not (is_owner_or_runner or is_company_supervisor):
        raise PermissionError(
            "Acces refuse au rapport de test : reserve au proprietaire du PDF ou a un superviseur "
            "(compliance_officer / finops_admin) de la meme entreprise."
        )


def issue_presigned_token(
    kind: str,
    resource_id: str,
    actor_ctx: TenantContext,
    ttl_seconds: int = 60,
) -> tuple[str, int, str]:
    """Genere un jeton d'URL signee temporaire (HMAC-SHA256) lie a (kind, resource_id, user_id, company_id)."""
    ttl = max(1, min(int(ttl_seconds), 300))
    exp_ts = int(time.time()) + ttl
    payload = {
        "k": kind,
        "rid": resource_id,
        "uid": actor_ctx.user_id,
        "cid": actor_ctx.tenant_id,
        "cc": actor_ctx.cost_center,
        "sub": actor_ctx.subject,
        "roles": list(actor_ctx.roles),
        "exp": exp_ts,
    }
    encoded = base64.urlsafe_b64encode(json.dumps(payload, separators=(",", ":")).encode("utf-8")).rstrip(b"=")
    sig = base64.urlsafe_b64encode(hmac.new(PDF_PRESIGN_SECRET, encoded, hashlib.sha256).digest()).rstrip(b"=")
    expires_at = datetime.fromtimestamp(exp_ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return f"{encoded.decode('ascii')}.{sig.decode('ascii')}", ttl, expires_at


def verify_presigned_token(token: str, expected_kind: str, expected_resource_id: str) -> TenantContext:
    """Verifie signature HMAC, expiration et correspondance exacte de la ressource."""
    parts = (token or "").split(".")
    if len(parts) != 2:
        raise PermissionError("Jeton d'URL signee invalide.")
    encoded_str, sig_str = parts
    expected_sig = base64.urlsafe_b64encode(
        hmac.new(PDF_PRESIGN_SECRET, encoded_str.encode("ascii"), hashlib.sha256).digest()
    ).rstrip(b"=").decode("ascii")
    if not hmac.compare_digest(expected_sig, sig_str):
        raise PermissionError("Signature d'URL signee invalide ou alteree.")

    padded = encoded_str + "=" * (-len(encoded_str) % 4)
    payload = json.loads(base64.urlsafe_b64decode(padded).decode("utf-8"))
    if payload.get("k") != expected_kind or payload.get("rid") != expected_resource_id:
        raise PermissionError("URL signee non valide pour cette ressource.")
    if time.time() > float(payload.get("exp", 0)):
        raise PermissionError("URL signee expiree. Veuillez generer un nouveau lien securise.")

    return TenantContext(
        tenant_id=str(payload["cid"]),
        cost_center=str(payload.get("cc", "cc-presign")),
        subject=str(payload.get("sub", payload["uid"])),
        roles=tuple(sorted(str(r) for r in payload.get("roles", []))),
        user_id=str(payload["uid"]),
        login=str(payload.get("sub", "")),
        company_id=str(payload["cid"]),
    )


def _unescape_pdf_literal(raw: bytes) -> str:
    unescaped = raw.replace(rb"\(", b"(").replace(rb"\)", b")").replace(rb"\\", b"\\")
    return unescaped.decode("cp1252", errors="replace").strip()


def _extract_pdf_text_and_metadata(raw_bytes: bytes) -> tuple[str, dict[str, str], str]:
    """Extrait le texte via pdfminer (avec repli flux PDF) et les metadonnees /Info."""
    metadata: dict[str, str] = {}
    for key, pattern in _PDF_INFO_FIELD_RE.items():
        m = pattern.search(raw_bytes)
        if m:
            metadata[key] = _unescape_pdf_literal(m.group(1))

    extractor = "pdfminer.six"
    extracted = ""
    try:
        from pdfminer.high_level import extract_text

        extracted = (extract_text(io.BytesIO(raw_bytes)) or "").strip()
    except Exception:
        extractor = "fallback-stream-parser"

    if not extracted:
        extractor = "fallback-stream-parser"
        chunks = re.findall(rb"\(((?:\\.|[^()\\]){1,500})\)\s*Tj", raw_bytes)
        extracted = " ".join(_unescape_pdf_literal(c) for c in chunks).strip()

    return extracted, metadata, extractor


def execute_pdf_analysis(
    storage_root: Path,
    doc: dict[str, Any],
    actor_ctx: TenantContext,
    dlp_mod: Any,
    requested_tests: list[str] | None = None,
) -> dict[str, Any]:
    """Execute les tests cibles sur le PDF stocke et produit le rapport complet."""
    tests = [str(t).strip().lower() for t in (requested_tests or list(ALLOWED_PDF_TESTS)) if str(t).strip()]
    if not tests:
        tests = list(ALLOWED_PDF_TESTS)
    invalid = [t for t in tests if t not in ALLOWED_PDF_TESTS]
    if invalid:
        raise ValueError(f"Tests PDF inconnus : {invalid}. Autorises : {list(ALLOWED_PDF_TESTS)}.")

    raw_bytes = read_isolated_pdf(storage_root, doc)
    checks: dict[str, Any] = {}
    extracted_text: str | None = None
    pdf_meta: dict[str, str] = {}
    extractor_used = ""

    if "integrity" in tests:
        actual_sha = hashlib.sha256(raw_bytes).hexdigest()
        sha_ok = hmac.compare_digest(actual_sha, doc["sha256_checksum"])
        size_ok = len(raw_bytes) == doc["size_bytes"] and 0 < len(raw_bytes) <= MAX_PDF_SIZE_BYTES
        checks["integrity"] = {
            "status": "PASS" if (sha_ok and size_ok) else "FAIL",
            "expected_sha256": doc["sha256_checksum"],
            "computed_sha256": actual_sha,
            "checksum_match": sha_ok,
            "size_bytes": len(raw_bytes),
            "isolated_storage_path": doc["storage_path"],
        }

    if "structure" in tests:
        hdr = _PDF_HEADER_RE.match(raw_bytes[:32])
        has_eof = b"%%EOF" in raw_bytes[-2048:]
        has_xref = b"xref" in raw_bytes or b"/XRef" in raw_bytes
        obj_count = len(_PDF_OBJ_RE.findall(raw_bytes))
        page_count = max(1, len(_PDF_PAGE_RE.findall(raw_bytes)))
        dangerous_found = [tok.decode("ascii") for tok in _DANGEROUS_PDF_TOKENS if tok in raw_bytes]
        struct_ok = bool(hdr and has_eof and obj_count > 0)
        status = "FAIL" if not struct_ok else ("WARN" if dangerous_found else "PASS")
        checks["structure"] = {
            "status": status,
            "pdf_version": hdr.group(1).decode("ascii") if hdr else None,
            "has_eof_trailer": has_eof,
            "has_xref_table": has_xref,
            "object_count": obj_count,
            "page_count": page_count,
            "dangerous_active_tokens": dangerous_found,
            "safe_from_embedded_scripts": len(dangerous_found) == 0,
        }

    if "extraction" in tests or "compliance" in tests:
        extracted_text, pdf_meta, extractor_used = _extract_pdf_text_and_metadata(raw_bytes)

    if "extraction" in tests:
        assert extracted_text is not None
        accounting = dlp_mod.extract_accounting_metadata(extracted_text, doc["filename"])
        words = extracted_text.split()
        checks["extraction"] = {
            "status": "PASS" if len(extracted_text) > 0 else "WARN",
            "extractor": extractor_used,
            "char_count": len(extracted_text),
            "word_count": len(words),
            "metadata": pdf_meta,
            "accounting_metadata": accounting,
            "extracted_text": extracted_text[:4000],
        }

    if "compliance" in tests:
        assert extracted_text is not None
        dlp_res = dlp_mod.classify_multimodal_document(
            tenant_id=doc["company_id"],
            filename=doc["filename"],
            mime_type="application/pdf",
            extracted_text=extracted_text,
        )
        comp_status = "WARN" if dlp_res["pii_detected"] else "PASS"
        checks["compliance"] = {
            "status": comp_status,
            "regulation_framework": "RGPD & Loi Marocaine 09-08",
            "domain_label": dlp_res["domain_label"],
            "sensitivity_level": dlp_res["sensitivity_level"],
            "confidence_score": dlp_res["confidence_score"],
            "pii_detected": dlp_res["pii_detected"],
            "pii_types": dlp_res["pii_types"],
            "remediation_action": dlp_res["remediation_action"],
            "redacted_preview": dlp_res["redacted_preview"],
        }

    statuses = [c["status"] for c in checks.values()]
    overall = "FAIL" if "FAIL" in statuses else ("WARN" if "WARN" in statuses else "PASS")
    report_id = str(uuid.uuid4())
    executed_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    report_body: dict[str, Any] = {
        "report_id": report_id,
        "document_id": doc["document_id"],
        "owner_user_id": doc["user_id"],
        "user_id": actor_ctx.user_id,
        "executed_by_login": actor_ctx.login or actor_ctx.subject,
        "company_id": doc["company_id"],
        "tenant_id": doc["company_id"],
        "filename": doc["filename"],
        "document_sha256": doc["sha256_checksum"],
        "requested_tests": tests,
        "overall_status": overall,
        "passed_checks": sum(1 for s in statuses if s == "PASS"),
        "total_checks": len(statuses),
        "checks": checks,
        "executed_at": executed_at,
    }
    _, rel_report_path, report_sha = save_isolated_report(
        storage_root=storage_root,
        company_id=doc["company_id"],
        user_id=actor_ctx.user_id,
        report_id=report_id,
        report_payload=report_body,
    )
    report_body["report_sha256"] = report_sha
    report_body["report_storage_path"] = rel_report_path
    return report_body
