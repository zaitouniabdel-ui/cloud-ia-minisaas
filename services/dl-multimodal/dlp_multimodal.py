"""Worker DL Multimodal, Classification Comptable/Facturation et DLP PII (RGPD & Loi marocaine n 09-08) [CLIA-19].

- Supporte l'ingestion texte (PDF/DOCX/MD) et vision/scan (OCR + tags visuels OpenCLIP)
- Classe les pieces comptables multi-secteurs (Facturation, Comptabilite, Paie_RH, Juridique_Fiscal, Technique)
- Extrait les metadonnees comptables structurees (numero facture, montants HT/TTC, TVA, devise, ICE 15 chiffres)
- Detecte les PII critiques : CIN marocaine, RIB/IBAN (24 chiffres / MA / FR), telephone marocain,
  email et carte bancaire (validation par algorithme de Luhn)
- Applique la remediation S3 active : tagging automatique ou quarantaine atomique vers tenant-<id>-quarantine
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

CIN_RE = re.compile(r"\b(?:CIN|C\.I\.N|CNIE)[\s:_-]*([A-Z]{1,2}\d{5,6})\b", re.IGNORECASE)
IBAN_MA_EU_RE = re.compile(r"\b(?:MA\d{26}|FR\d{2}[A-Z0-9]{23}|[0-9]{24})\b")
PHONE_MA_RE = re.compile(r"(?:\+212|00212|0)[567](?:[\s.-]?\d{2}){4}\b")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
CARD_CANDIDATE_RE = re.compile(r"\b(?:\d[ -]*?){13,19}\b")

ICE_RE = re.compile(r"\bICE[\s:_-]*(\d{15})\b", re.IGNORECASE)
INVOICE_NO_RE = re.compile(
    r"\b(?:FAC|INV|BC|TZ|AV)[-_]?\d{4}[-_]?\d{2,6}\b|(?:facture|ticket\s*z|avoir)\s*(?:n[°o#:]?\s*)([A-Z0-9-]{4,18})",
    re.IGNORECASE,
)
AMOUNT_TTC_RE = re.compile(
    r"(?:total\s*ttc|montant\s*ttc|ttc)[\s:]*([0-9][0-9\s.,]{0,14})\s*(MAD|DH|EUR|USD|€|\$)?",
    re.IGNORECASE,
)
AMOUNT_HT_RE = re.compile(
    r"(?:total\s*ht|montant\s*ht|ht)[\s:]*([0-9][0-9\s.,]{0,14})\s*(MAD|DH|EUR|USD|€|\$)?",
    re.IGNORECASE,
)
AMOUNT_GENERIC_RE = re.compile(
    r"\b([0-9]{1,3}(?:[\s,][0-9]{3})*(?:[.,][0-9]{1,2})?|[0-9]+(?:[.,][0-9]{1,2})?)\s*(MAD|DH|EUR|USD|€|\$)\b",
    re.IGNORECASE,
)
TVA_RE = re.compile(r"\bTVA[\s:@]*(\d{1,2}(?:[.,]\d)?)\s*%", re.IGNORECASE)

DOMAIN_KEYWORDS: dict[str, tuple[str, ...]] = {
    "Facturation": (
        "facture",
        "devis",
        "bon de commande",
        "ht",
        "ttc",
        "tva",
        "ticket z",
        "avoir",
        "abonnement",
        "redevance",
        "fournisseur",
    ),
    "Comptabilite": (
        "bilan",
        "grand livre",
        "journal",
        "exercice",
        "ecriture",
        "rapprochement",
        "amortissement",
        "finops",
        "budget",
        "tresorerie",
        "comptable",
        "iban",
        "rib",
        "cout",
    ),
    "Paie_RH": (
        "salaire",
        "paie",
        "bulletin",
        "cnss",
        "contrat",
        "employe",
        "cin",
        "recrutement",
        "conge",
    ),
    "Juridique_Fiscal": (
        "rgpd",
        "09-08",
        "cndp",
        "audit",
        "conformite",
        "declaration",
        "ice",
        "impot",
        "clause",
        "confidentialite",
    ),
    "Technique": (
        "kubernetes",
        "opentofu",
        "minio",
        "prometheus",
        "docker",
        "architecture",
        "api",
    ),
}

CRITICAL_PII_TYPES = {"CIN_MAROC", "RIB_IBAN", "CREDIT_CARD"}


@dataclass(frozen=True)
class PIIMatch:
    pii_type: str
    masked_value: str
    start: int
    end: int


def _luhn_valid(digits: str) -> bool:
    if not digits.isdigit() or not (13 <= len(digits) <= 19):
        return False
    total = 0
    rev = digits[::-1]
    for idx, ch in enumerate(rev):
        n = int(ch)
        if idx % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def _mask_secret(raw: str) -> str:
    clean = raw.strip()
    if len(clean) <= 4:
        return "****"
    return f"{clean[:2]}{'*' * max(4, len(clean) - 4)}{clean[-2:]}"


def _parse_amount(raw: str) -> float | None:
    cleaned = raw.replace(" ", "").replace("\u00a0", "")
    if "," in cleaned and "." in cleaned:
        cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        parts = cleaned.split(",")
        if len(parts[-1]) <= 2:
            cleaned = cleaned.replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    try:
        return round(float(cleaned), 2)
    except ValueError:
        return None


def _normalize_currency(raw: str | None) -> str:
    if not raw:
        return "MAD"
    token = raw.strip().upper()
    if token in {"DH", "MAD"}:
        return "MAD"
    if token in {"EUR", "€"}:
        return "EUR"
    if token in {"USD", "$"}:
        return "USD"
    return token


def extract_accounting_metadata(text: str, filename: str = "") -> dict[str, Any]:
    """Extrait les metadonnees comptables structurees (N facture, HT/TTC/TVA, devise, ICE)."""
    combined = f"{filename} {text}".strip()
    lower = combined.lower()

    inv_match = INVOICE_NO_RE.search(combined)
    invoice_number = None
    if inv_match:
        invoice_number = (inv_match.group(1) or inv_match.group(0)).upper()

    ice_match = ICE_RE.search(combined)
    ice_maroc = ice_match.group(1) if ice_match else None

    tva_match = TVA_RE.search(combined)
    tva_rate_pct = float(tva_match.group(1).replace(",", ".")) if tva_match else None

    amount_ttc = None
    amount_ht = None
    currency = "MAD"

    m_ttc = AMOUNT_TTC_RE.search(combined)
    if m_ttc:
        amount_ttc = _parse_amount(m_ttc.group(1))
        if m_ttc.group(2):
            currency = _normalize_currency(m_ttc.group(2))

    m_ht = AMOUNT_HT_RE.search(combined)
    if m_ht:
        amount_ht = _parse_amount(m_ht.group(1))
        if m_ht.group(2) and not m_ttc:
            currency = _normalize_currency(m_ht.group(2))

    if amount_ttc is None and amount_ht is None:
        m_gen = AMOUNT_GENERIC_RE.search(combined)
        if m_gen:
            amount_ttc = _parse_amount(m_gen.group(1))
            currency = _normalize_currency(m_gen.group(2))

    if amount_ttc is None and amount_ht is not None and tva_rate_pct is not None:
        amount_ttc = round(amount_ht * (1.0 + tva_rate_pct / 100.0), 2)
    elif amount_ht is None and amount_ttc is not None and tva_rate_pct is not None:
        amount_ht = round(amount_ttc / (1.0 + tva_rate_pct / 100.0), 2)

    if "ticket" in lower or "caisse" in lower or "tz-" in lower:
        doc_kind = "Ticket de caisse Z"
    elif "bulletin" in lower or "paie" in lower or "salaire" in lower:
        doc_kind = "Bulletin de paie"
    elif "bilan" in lower or "grand livre" in lower or "rapprochement" in lower:
        doc_kind = "Piece comptable / Bilan"
    elif "facture" in lower or "fac-" in lower or "inv-" in lower:
        doc_kind = "Facture"
    elif "contrat" in lower or "abonnement" in lower:
        doc_kind = "Contrat client"
    else:
        doc_kind = "Justificatif comptable"

    return {
        "document_kind": doc_kind,
        "invoice_number": invoice_number,
        "ice_maroc": ice_maroc,
        "amount_ht": amount_ht,
        "amount_ttc": amount_ttc,
        "tva_rate_pct": tva_rate_pct,
        "currency": currency,
    }


def detect_pii_rgpd_09_08(text: str) -> list[PIIMatch]:
    """Detecte les donnees a caractere personnel selon le RGPD et la Loi marocaine 09-08."""
    matches: list[PIIMatch] = []
    seen_spans: set[tuple[int, int]] = set()

    def _add(pii_type: str, raw: str, start: int, end: int) -> None:
        if (start, end) not in seen_spans:
            seen_spans.add((start, end))
            matches.append(PIIMatch(pii_type=pii_type, masked_value=_mask_secret(raw), start=start, end=end))

    for m in CIN_RE.finditer(text):
        _add("CIN_MAROC", m.group(1), m.start(1), m.end(1))
    for m in IBAN_MA_EU_RE.finditer(text):
        _add("RIB_IBAN", m.group(0), m.start(), m.end())
    for m in PHONE_MA_RE.finditer(text):
        _add("PHONE_MA", m.group(0), m.start(), m.end())
    for m in EMAIL_RE.finditer(text):
        _add("EMAIL", m.group(0), m.start(), m.end())
    for m in CARD_CANDIDATE_RE.finditer(text):
        digits = re.sub(r"[^0-9]", "", m.group(0))
        # Ignore les identifiants ICE 15 chiffres explicites qui ne sont pas des cartes bancaires
        prefix = text[max(0, m.start() - 6) : m.start()].upper()
        if "ICE" in prefix:
            continue
        if len(digits) <= 19 and _luhn_valid(digits):
            _add("CREDIT_CARD", digits, m.start(), m.end())

    return sorted(matches, key=lambda x: x.start)


def redact_pii(text: str) -> str:
    """Anonymise les PII avant tout traitement ou stockage aval (minimisation RGPD/09-08)."""
    matches = detect_pii_rgpd_09_08(text)
    if not matches:
        return text
    out = text
    for m in reversed(matches):
        out = f"{out[:m.start]}[REDACTED_{m.pii_type}]{out[m.end:]}"
    return out


def classify_multimodal_document(
    tenant_id: str,
    filename: str,
    mime_type: str,
    extracted_text: str,
    ocr_text: str = "",
    visual_tags: list[str] | None = None,
    confidence_override: float | None = None,
) -> dict[str, Any]:
    """Fusionne texte natif + OCR + tags visuels OpenCLIP, classe le document et decide la remediation S3."""
    tags = visual_tags or []
    combined = " ".join([filename, extracted_text, ocr_text, " ".join(tags)]).strip()
    lower = combined.lower()

    modality = "image_ocr_clip" if mime_type.startswith("image/") or bool(ocr_text) else "text_document"
    pii_matches = detect_pii_rgpd_09_08(combined)
    pii_types = sorted({m.pii_type for m in pii_matches})
    has_critical_pii = any(t in CRITICAL_PII_TYPES for t in pii_types)
    accounting_meta = extract_accounting_metadata(f"{extracted_text} {ocr_text}".strip(), filename=filename)

    # Classification domaine multi-axe
    domain_scores = {
        domain: sum(1 for kw in keywords if kw in lower)
        for domain, keywords in DOMAIN_KEYWORDS.items()
    }
    best_domain = max(domain_scores, key=lambda d: domain_scores[d])
    best_hits = domain_scores[best_domain]
    if best_hits == 0:
        best_domain = "General"

    if has_critical_pii or "piece_identite" in tags:
        sensitivity = "C3"
        base_conf = 0.96
    elif pii_matches or "confidentiel" in lower:
        sensitivity = "C2"
        base_conf = 0.88
    elif best_hits >= 2:
        sensitivity = "C1"
        base_conf = 0.91
    elif best_hits == 1:
        sensitivity = "C1"
        base_conf = 0.72  # Zone d'incertitude -> candidat HITL DL
    else:
        sensitivity = "C0"
        base_conf = 0.65

    confidence = confidence_override if confidence_override is not None else base_conf

    if sensitivity == "C3":
        action = "QUARANTINE"
        target_bucket = f"tenant-{tenant_id}-quarantine"
        quarantined = True
    elif confidence < 0.80:
        action = "HITL_REVIEW"
        target_bucket = f"tenant-{tenant_id}-hot"
        quarantined = False
    else:
        action = "STORE_CLASSIFIED"
        target_bucket = f"tenant-{tenant_id}-hot"
        quarantined = False

    return {
        "tenant_id": tenant_id,
        "filename": filename,
        "mime_type": mime_type,
        "modality": modality,
        "domain_label": best_domain,
        "sensitivity_level": sensitivity,
        "confidence_score": round(float(confidence), 4),
        "pii_detected": bool(pii_matches),
        "pii_types": pii_types,
        "pii_matches": [
            {"type": m.pii_type, "masked": m.masked_value}
            for m in pii_matches
        ],
        "redacted_preview": redact_pii(f"{extracted_text} {ocr_text}".strip()[:280]),
        "accounting_metadata": accounting_meta,
        "quarantined": quarantined,
        "remediation_action": action,
        "target_bucket": target_bucket,
        "s3_tags": {
            "domain": best_domain,
            "sensitivity": sensitivity,
            "pii_detected": str(bool(pii_matches)).lower(),
            "storage_tier": "quarantine" if quarantined else "hot",
            "status": "quarantined" if quarantined else ("pending_hitl" if action == "HITL_REVIEW" else "classified"),
        },
    }
