"""Generateur de documents PDF vectoriels brandes par entreprise pour les tests CLIA Multi-Tenant.

Produit 12 vrais fichiers PDF 1.4 vectoriels (3 par entreprise : societe-ee, telecom-a,
restaurant-b, cabinet-audit-c) avec identite visuelle propre (palette, logo vectoriel,
en-tete corporate, tableaux structures, metadonnees /Info et texte indexable UTF/WinAnsi).
"""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
A4_W = 595.0
A4_H = 842.0


def _hex_to_rgb(hex_color: str) -> tuple[float, float, float]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0)


def _pdf_escape(text: str) -> bytes:
    """Encode en cp1252 (WinAnsiEncoding) et echappe les parentheses/antislash PDF."""
    raw = text.encode("cp1252", errors="replace")
    out = bytearray()
    for b in raw:
        if b in (ord("\\"), ord("("), ord(")")):
            out.append(ord("\\"))
        out.append(b)
    return bytes(out)


@dataclass(frozen=True)
class BrandIdentity:
    company_id: str
    company_name: str
    tagline: str
    sector: str
    cost_center: str
    ice: str
    rc: str
    address: str
    website: str
    monogram: str
    emblem_kind: str
    primary_dark: str
    accent: str
    tint_bg: str
    muted_text: str


BRANDS: dict[str, BrandIdentity] = {
    "societe-ee": BrandIdentity(
        company_id="societe-ee",
        company_name="Société E&E",
        tagline="Énergie, Ingénierie & Équipements Industriels B2B",
        sector="Énergie & Ingénierie",
        cost_center="cc-ee-01",
        ice="001528941000042",
        rc="RC Casablanca 418902",
        address="Technopark Casablanca, Route de Nouaceur, Maroc",
        website="www.societe-ee.ma",
        monogram="E&E",
        emblem_kind="bolt",
        primary_dark="#0F172A",
        accent="#0284C7",
        tint_bg="#E0F2FE",
        muted_text="#475569",
    ),
    "telecom-a": BrandIdentity(
        company_id="telecom-a",
        company_name="Opérateur Télécom A",
        tagline="Fibre Optique Entreprise, Cloud & Réseaux 5G",
        sector="Télécommunications",
        cost_center="cc-tel-01",
        ice="002310488000019",
        rc="RC Rabat 129440",
        address="Avenue Fal Ould Oumeir, Agdal, Rabat, Maroc",
        website="www.telecom-a.ma",
        monogram="TEL-A",
        emblem_kind="signal",
        primary_dark="#1E1B4B",
        accent="#7C3AED",
        tint_bg="#EDE9FE",
        muted_text="#4C1D95",
    ),
    "restaurant-b": BrandIdentity(
        company_id="restaurant-b",
        company_name="Restaurant B",
        tagline="Gastronomie, Restauration & Hôtellerie",
        sector="Restauration & Hôtellerie",
        cost_center="cc-resto-01",
        ice="001887412000077",
        rc="RC Marrakech 78412",
        address="Boulevard Mohammed V, Guéliz, Marrakech, Maroc",
        website="www.restaurant-b.ma",
        monogram="RB",
        emblem_kind="cloche",
        primary_dark="#292524",
        accent="#D97706",
        tint_bg="#FEF3C7",
        muted_text="#57534E",
    ),
    "cabinet-audit-c": BrandIdentity(
        company_id="cabinet-audit-c",
        company_name="Cabinet Audit C",
        tagline="Commissariat aux Comptes, Audit & Conseil FinOps",
        sector="Audit & Expertise Comptable",
        cost_center="cc-audit-01",
        ice="003194205000088",
        rc="RC Tanger 95321",
        address="Boulevard Mohammed VI, Marina Bay, Tanger, Maroc",
        website="www.cabinet-audit-c.ma",
        monogram="CAC",
        emblem_kind="shield",
        primary_dark="#064E3B",
        accent="#059669",
        tint_bg="#D1FAE5",
        muted_text="#334155",
    ),
}


class VectorPDFCanvas:
    """Mini-moteur de dessin vectoriel PDF 1.4 (WinAnsiEncoding, sans dependance externe)."""

    def __init__(self) -> None:
        self._ops: list[bytes] = []

    def _cmd(self, s: str) -> None:
        self._ops.append(s.encode("ascii") + b"\n")

    def fill_rect(self, x: float, y: float, w: float, h: float, hex_color: str) -> None:
        r, g, b = _hex_to_rgb(hex_color)
        self._cmd(f"{r:.3f} {g:.3f} {b:.3f} rg {x:.1f} {y:.1f} {w:.1f} {h:.1f} re f")

    def stroke_rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        hex_color: str,
        line_width: float = 0.8,
    ) -> None:
        r, g, b = _hex_to_rgb(hex_color)
        self._cmd(
            f"{line_width:.2f} w {r:.3f} {g:.3f} {b:.3f} RG {x:.1f} {y:.1f} {w:.1f} {h:.1f} re S"
        )

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        hex_color: str,
        line_width: float = 0.8,
    ) -> None:
        r, g, b = _hex_to_rgb(hex_color)
        self._cmd(
            f"{line_width:.2f} w {r:.3f} {g:.3f} {b:.3f} RG {x1:.1f} {y1:.1f} m {x2:.1f} {y2:.1f} l S"
        )

    def fill_polygon(self, points: list[tuple[float, float]], hex_color: str) -> None:
        if len(points) < 3:
            return
        r, g, b = _hex_to_rgb(hex_color)
        parts = [f"{r:.3f} {g:.3f} {b:.3f} rg", f"{points[0][0]:.1f} {points[0][1]:.1f} m"]
        for px, py in points[1:]:
            parts.append(f"{px:.1f} {py:.1f} l")
        parts.append("h f")
        self._cmd(" ".join(parts))

    def text(
        self,
        x: float,
        y: float,
        content: str,
        *,
        font: str = "F1",
        size: float = 10.0,
        color: str = "#0F172A",
    ) -> None:
        r, g, b = _hex_to_rgb(color)
        prefix = f"BT {r:.3f} {g:.3f} {b:.3f} rg /{font} {size:.1f} Tf {x:.1f} {y:.1f} Td (".encode("ascii")
        self._ops.append(prefix + _pdf_escape(content) + b") Tj ET\n")

    def draw_brand_emblem(self, brand: BrandIdentity, x: float, y: float) -> None:
        """Dessine un logo vectoriel distinctif 48x48 pt dans l'en-tete de chaque entreprise."""
        self.fill_rect(x, y, 48, 48, brand.accent)
        self.stroke_rect(x, y, 48, 48, "#FFFFFF", line_width=1.0)
        if brand.emblem_kind == "bolt":
            # Eclair energetique blanc pour Societe E&E
            self.fill_polygon(
                [
                    (x + 27, y + 41),
                    (x + 14, y + 23),
                    (x + 23, y + 23),
                    (x + 20, y + 7),
                    (x + 34, y + 26),
                    (x + 25, y + 26),
                ],
                "#FFFFFF",
            )
        elif brand.emblem_kind == "signal":
            # 4 barres de signal 5G ascendantes pour Operateur Telecom A
            for i, bh in enumerate((10, 17, 24, 31)):
                self.fill_rect(x + 8 + i * 9, y + 9, 6, bh, "#FFFFFF")
        elif brand.emblem_kind == "cloche":
            # Cloche gastronomique + plateau pour Restaurant B
            self.fill_polygon(
                [
                    (x + 10, y + 16),
                    (x + 14, y + 28),
                    (x + 24, y + 34),
                    (x + 34, y + 28),
                    (x + 38, y + 16),
                ],
                "#FFFFFF",
            )
            self.fill_rect(x + 21, y + 34, 6, 4, "#FFFFFF")
            self.fill_rect(x + 7, y + 11, 34, 3.5, "#FFFFFF")
        else:
            # Bouclier conformite pour Cabinet Audit C
            self.fill_polygon(
                [
                    (x + 24, y + 41),
                    (x + 38, y + 35),
                    (x + 36, y + 17),
                    (x + 24, y + 8),
                    (x + 12, y + 17),
                    (x + 10, y + 35),
                ],
                "#FFFFFF",
            )
            self.fill_polygon(
                [
                    (x + 24, y + 36),
                    (x + 33, y + 32),
                    (x + 31, y + 19),
                    (x + 24, y + 13),
                    (x + 17, y + 19),
                    (x + 15, y + 32),
                ],
                brand.primary_dark,
            )

    def build_pdf(self, *, title: str, author: str, subject: str) -> bytes:
        stream_bytes = b"".join(self._ops)
        objects = [
            b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
            b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
            (
                b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
                b"/Resources << /Font << /F1 4 0 R /F2 5 0 R /F3 6 0 R >> >> /Contents 7 0 R >>\nendobj\n"
            ),
            b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>\nendobj\n",
            b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>\nendobj\n",
            b"6 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >>\nendobj\n",
            (
                f"7 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii")
                + stream_bytes
                + b"endstream\nendobj\n"
            ),
            (
                b"8 0 obj\n<< /Title ("
                + _pdf_escape(title)
                + b") /Author ("
                + _pdf_escape(author)
                + b") /Subject ("
                + _pdf_escape(subject)
                + b") /Creator (CLIA Branded PDF Simulator v1.0) /Producer (CLIA Multi-Tenant Cloud-IA) >>\nendobj\n"
            ),
        ]

        buf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets = [0]
        for obj in objects:
            offsets.append(len(buf))
            buf.extend(obj)

        xref_pos = len(buf)
        buf.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
        buf.extend(b"0000000000 65535 f \n")
        for off in offsets[1:]:
            buf.extend(f"{off:010d} 00000 n \n".encode("ascii"))
        buf.extend(
            (
                f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R /Info 8 0 R >>\n"
                f"startxref\n{xref_pos}\n%%EOF\n"
            ).encode("ascii")
        )
        return bytes(buf)


def render_branded_document(brand: BrandIdentity, spec: dict[str, Any]) -> bytes:
    """Rend une page A4 vectorielle complete avec en-tete corporate, tableau, encart totaux/DLP et pied de page."""
    cv = VectorPDFCanvas()

    # 1. Fond de page blanc + Bandeau d'en-tete corporate + Filet d'accent
    cv.fill_rect(0, 0, A4_W, A4_H, "#FFFFFF")
    cv.fill_rect(0, A4_H - 116, A4_W, 116, brand.primary_dark)
    cv.fill_rect(0, A4_H - 121, A4_W, 5, brand.accent)

    # Logo vectoriel + Identite entreprise (gauche, strictement confine x=102..376)
    cv.draw_brand_emblem(brand, 40, A4_H - 86)
    cv.text(102, A4_H - 52, brand.company_name, font="F2", size=19.5, color="#FFFFFF")
    cv.text(102, A4_H - 69, brand.tagline, font="F1", size=9.0, color="#CBD5E1")
    cv.text(
        102,
        A4_H - 85,
        f"ICE {brand.ice}  |  {brand.rc}",
        font="F3",
        size=7.8,
        color="#E2E8F0",
    )
    cv.text(
        102,
        A4_H - 99,
        f"Centre de cout FinOps : {brand.cost_center}  |  {brand.website}",
        font="F3",
        size=7.6,
        color="#94A3B8",
    )

    # Badge type document + reference (droite, x=394..555)
    badge_color = "#DC2626" if spec["is_pii"] else brand.accent
    cv.fill_rect(394, A4_H - 58, 161, 22, badge_color)
    cv.text(404, A4_H - 50, spec["doc_badge"], font="F2", size=8.4, color="#FFFFFF")
    cv.text(394, A4_H - 74, f"Ref : {spec['ref_code']}", font="F2", size=9.8, color="#FFFFFF")
    cv.text(394, A4_H - 88, f"Date : {spec['doc_date']}", font="F1", size=8.8, color="#CBD5E1")
    cv.text(394, A4_H - 101, f"Tenant : {brand.company_id}", font="F3", size=8.0, color="#94A3B8")

    # 2. Titre principal du document
    cv.text(40, A4_H - 152, spec["title"], font="F2", size=14.5, color=brand.primary_dark)
    cv.text(40, A4_H - 168, spec["subtitle"], font="F1", size=9.5, color=brand.muted_text)

    # 3. Deux cartes d'informations (Emetteur / Destinataire ou Sujet)
    card_y = A4_H - 266
    cv.fill_rect(40, card_y, 248, 84, brand.tint_bg)
    cv.stroke_rect(40, card_y, 248, 84, brand.accent, line_width=0.9)
    cv.text(52, card_y + 68, "EMETTEUR / ORGANISATION", font="F2", size=8.2, color=brand.accent)
    cv.text(52, card_y + 52, brand.company_name, font="F2", size=10.5, color=brand.primary_dark)
    cv.text(52, card_y + 38, brand.address, font="F1", size=8.2, color="#334155")
    cv.text(52, card_y + 24, f"ICE {brand.ice} - {brand.website}", font="F3", size=7.8, color="#334155")
    cv.text(52, card_y + 10, f"Secteur : {brand.sector}", font="F1", size=8.0, color=brand.muted_text)

    cv.fill_rect(306, card_y, 249, 84, "#F8FAFC")
    cv.stroke_rect(306, card_y, 249, 84, "#CBD5E1", line_width=0.9)
    cv.text(318, card_y + 68, spec["counterparty_label"], font="F2", size=8.2, color=brand.primary_dark)
    for idx, line_txt in enumerate(spec["counterparty_lines"][:4]):
        font_use = "F2" if idx == 0 else ("F3" if "CIN" in line_txt or "IBAN" in line_txt or "ICE" in line_txt else "F1")
        cv.text(318, card_y + 52 - idx * 14, line_txt, font=font_use, size=8.5 if idx > 0 else 10.0, color="#0F172A")

    # 4. Tableau structure des postes / rubriques
    tbl_top = card_y - 24
    col_x = [40, 290, 365, 445, 555]
    headers = spec["table_headers"]

    cv.fill_rect(40, tbl_top - 24, 515, 24, brand.primary_dark)
    cv.text(col_x[0] + 8, tbl_top - 15, headers[0], font="F2", size=8.5, color="#FFFFFF")
    cv.text(col_x[1] + 6, tbl_top - 15, headers[1], font="F2", size=8.5, color="#FFFFFF")
    cv.text(col_x[2] + 6, tbl_top - 15, headers[2], font="F2", size=8.5, color="#FFFFFF")
    cv.text(col_x[3] + 6, tbl_top - 15, headers[3], font="F2", size=8.5, color="#FFFFFF")

    row_y = tbl_top - 24
    for r_idx, row in enumerate(spec["table_rows"]):
        row_h = 26
        row_y -= row_h
        if r_idx % 2 == 1:
            cv.fill_rect(40, row_y, 515, row_h, "#F8FAFC")
        cv.stroke_rect(40, row_y, 515, row_h, "#E2E8F0", line_width=0.5)
        cv.text(col_x[0] + 8, row_y + 9, row[0], font="F1", size=8.6, color="#0F172A")
        cv.text(col_x[1] + 6, row_y + 9, row[1], font="F1", size=8.5, color="#334155")
        cv.text(col_x[2] + 6, row_y + 9, row[2], font="F1", size=8.5, color="#334155")
        cv.text(col_x[3] + 6, row_y + 9, row[3], font="F2", size=8.6, color=brand.primary_dark)

    # 5. Encart Synthese Financiere / Resume metier
    box_y = row_y - 110
    cv.fill_rect(40, box_y, 290, 92, "#F8FAFC")
    cv.stroke_rect(40, box_y, 290, 92, "#CBD5E1", line_width=0.8)
    cv.text(52, box_y + 74, "NOTES & REFERENCES COMPTABLES", font="F2", size=8.3, color=brand.primary_dark)
    for idx, note in enumerate(spec["notes_lines"][:4]):
        cv.text(52, box_y + 56 - idx * 14, note, font="F1", size=8.2, color="#334155")

    cv.fill_rect(344, box_y, 211, 92, brand.tint_bg)
    cv.stroke_rect(344, box_y, 211, 92, brand.accent, line_width=1.0)
    cv.text(356, box_y + 74, spec["summary_title"], font="F2", size=8.5, color=brand.accent)
    for idx, sline in enumerate(spec["summary_lines"][:4]):
        is_last = idx == len(spec["summary_lines"][:4]) - 1
        cv.text(
            356,
            box_y + 56 - idx * 15,
            sline,
            font="F2" if is_last else "F1",
            size=9.6 if is_last else 8.6,
            color=brand.primary_dark,
        )

    # 6. Encart Conformite / PII RGPD Loi 09-08 ou Validation Comptable
    sec_y = box_y - 114
    if spec["is_pii"]:
        cv.fill_rect(40, sec_y, 515, 96, "#FEF2F2")
        cv.stroke_rect(40, sec_y, 515, 96, "#DC2626", line_width=1.2)
        cv.text(52, sec_y + 78, "DONNEES PERSONNELLES SENSIBLES — CONTROLE DLP RGPD / LOI MAROCAINE 09-08", font="F2", size=8.6, color="#B91C1C")
        for idx, pline in enumerate(spec["compliance_lines"][:4]):
            cv.text(52, sec_y + 60 - idx * 15, pline, font="F3", size=8.3, color="#7F1D1D")
    else:
        cv.fill_rect(40, sec_y, 515, 96, "#F0FDF4")
        cv.stroke_rect(40, sec_y, 515, 96, "#16A34A", line_width=1.0)
        cv.text(52, sec_y + 78, "CONFORMITE MULTI-TENANT & CLASSIFICATION AUTOMATIQUE CLIA", font="F2", size=8.6, color="#15803D")
        for idx, cline in enumerate(spec["compliance_lines"][:4]):
            cv.text(52, sec_y + 60 - idx * 15, cline, font="F1", size=8.5, color="#14532D")

    # 7. Zone Signature / Approbation
    sig_y = 76
    cv.line(40, sig_y + 44, 285, sig_y + 44, "#CBD5E1", 0.7)
    cv.text(40, sig_y + 30, "Signataire autorise :", font="F2", size=8.2, color=brand.primary_dark)
    cv.text(40, sig_y + 18, spec["author"], font="F1", size=8.2, color="#0F172A")
    cv.text(40, sig_y + 6, f"Organisation : {brand.company_name} ({brand.company_id})", font="F1", size=7.8, color=brand.muted_text)

    cv.line(318, sig_y + 44, 555, sig_y + 44, "#CBD5E1", 0.7)
    cv.text(318, sig_y + 30, "Cachet electronique & Audit SHA-256", font="F2", size=8.2, color=brand.primary_dark)
    cv.text(318, sig_y + 18, f"Stockage : /storage/{brand.company_id}/<user_id>/", font="F3", size=7.1, color="#0F172A")
    cv.text(318, sig_y + 6, "Telechargement securise : URL signee HMAC (TTL 60s)", font="F1", size=7.6, color=brand.muted_text)

    # 8. Pied de page corporate
    cv.fill_rect(0, 0, A4_W, 46, brand.primary_dark)
    cv.fill_rect(0, 46, A4_W, 3, brand.accent)
    cv.text(
        40,
        24,
        f"{brand.company_name}  |  ICE {brand.ice}  |  {brand.address}",
        font="F1",
        size=8.0,
        color="#E2E8F0",
    )
    cv.text(
        40,
        11,
        f"Jeu de test officiel CLIA Mini-SaaS Multi-Tenant (company_id={brand.company_id}) — Page 1 / 1",
        font="F3",
        size=7.4,
        color="#94A3B8",
    )

    return cv.build_pdf(
        title=spec["pdf_meta_title"],
        author=spec["author"],
        subject=spec["pdf_meta_subject"],
    )


DOCUMENT_SPECS: dict[str, list[dict[str, Any]]] = {
    "societe-ee": [
        {
            "filename": "FAC-2026-2055_Societe_EE_Maintenance_HT.pdf",
            "expected_profile": "clean",
            "is_pii": False,
            "doc_badge": "FACTURE B2B",
            "ref_code": "FAC-2026-2055",
            "doc_date": "18/12/2026",
            "title": "Facture Fournisseur — Maintenance Poste Haute Tension",
            "subtitle": "Facture fournisseur FAC-2026-2055 ICE 001528941000042 bon de commande approuve",
            "pdf_meta_title": "Facture FAC-2026-2055 Societe E&E Maintenance HT",
            "pdf_meta_subject": "Facturation B2B propre Societe E&E",
            "author": "Karim Tazi (DAF Societe E&E)",
            "counterparty_label": "CLIENT / PROJET INDUSTRIEL",
            "counterparty_lines": [
                "Direction Technique — Site Industriel Lot 42",
                "Bon de commande : BC-2026-4209",
                "Devise de facturation : MAD (Dirham Marocain)",
                "Condition de reglement : Virement 30 jours fin de mois",
            ],
            "table_headers": ["Prestation / Equipement", "Qte", "PU HT (MAD)", "Total HT (MAD)"],
            "table_rows": [
                ["Maintenance preventive transformateur HT 630 kVA", "1", "38 000,00", "38 000,00"],
                ["Diagnostic thermographique & cellules HTA", "2", "11 500,00", "23 000,00"],
                ["Kit pieces de rechange & rapport conformite", "1", "11 000,00", "11 000,00"],
            ],
            "notes_lines": [
                "Bon de commande valide par la direction technique.",
                "Piece destinee au coffre comptable Societe E&E.",
                "Aucune donnee personnelle sensible (C1 interne).",
                "Stockage cible : tenant-societe-ee-hot.",
            ],
            "summary_title": "RECAPITULATIF FACTURE",
            "summary_lines": [
                "Montant HT : 72000 MAD",
                "TVA 20% : 14400 MAD",
                "Remise commerciale : 0 MAD",
                "Total TTC : 86400 MAD",
            ],
            "compliance_lines": [
                "Statut DLP attendu : STORE_CLASSIFIED (Sensibilite C1, Domaine Facturation).",
                "Verification comptable automatique : numero FAC-2026-2055, ICE 001528941000042.",
                "Integrite binaire PDF 1.4 sans scripts actifs embarques.",
                "Cloisonnement multi-tenant : company_id = societe-ee.",
            ],
        },
        {
            "filename": "PAIE-2026-12_Societe_EE_Bulletin_Ingenieur_PII.pdf",
            "expected_profile": "pii",
            "is_pii": True,
            "doc_badge": "PAIE RH — PII C3",
            "ref_code": "PAIE-2026-1208",
            "doc_date": "20/12/2026",
            "title": "Bulletin de Paie — Ingénieur Électrique Senior",
            "subtitle": "Bulletin de paie employe salaire net decembre 2026 — Document confidentiel RH",
            "pdf_meta_title": "Bulletin de Paie Decembre 2026 Societe E&E (PII)",
            "pdf_meta_subject": "Test DLP RGPD et Loi 09-08 Societe E&E",
            "author": "Direction RH Societe E&E",
            "counterparty_label": "SALARIE BENEFICIAIRE",
            "counterparty_lines": [
                "Amine Kettani — Ingenieur Facturation & Energie",
                "CIN AE778899",
                "Matricule CNSS : 194882019",
                "Tel +212661998877",
            ],
            "table_headers": ["Rubrique de Paie", "Base", "Taux", "Montant (MAD)"],
            "table_rows": [
                ["Salaire de base mensuel cadre", "26 j", "100%", "21 800,00"],
                ["Prime de technicite chantier HT", "1", "Forfait", "2 200,00"],
                ["Retenues CNSS / AMO / IR", "24 000", "18.75%", "-4 500,00"],
            ],
            "notes_lines": [
                "Document RH contenant des identifiants personnels.",
                "Virement bancaire salarie mensuel.",
                "Soumis a la Loi marocaine 09-08 et au RGPD.",
                "Confinement quarantaine C3 obligatoire.",
            ],
            "summary_title": "NET A PAYER SALARIE",
            "summary_lines": [
                "Salaire Brut : 24000 MAD",
                "Retenues sociales : 4500 MAD",
                "Mode : Virement bancaire",
                "Salaire net : 19500 MAD",
            ],
            "compliance_lines": [
                "Identifiant national salarie : CIN AE778899",
                "Coordonnees bancaires : IBAN MA64011519000001205000534921",
                "Contact direct salarie : Tel +212661998877",
                "Action DLP attendue : QUARANTINE (C3) dans tenant-societe-ee-quarantine.",
            ],
        },
        {
            "filename": "BILAN-Q4-2026_Societe_EE_Synthese_Financiere.pdf",
            "expected_profile": "clean",
            "is_pii": False,
            "doc_badge": "BILAN COMPTA Q4",
            "ref_code": "BILAN-EE-Q4-2026",
            "doc_date": "21/12/2026",
            "title": "Grand Livre & Synthèse Comptable FinOps — Q4 2026",
            "subtitle": "Grand livre comptable et bilan exercice Q4 Societe E&E rapprochement tresorerie budget finops",
            "pdf_meta_title": "Bilan Q4 2026 Societe E&E Synthese FinOps",
            "pdf_meta_subject": "Comptabilite et gouvernance FinOps Societe E&E",
            "author": "Karim Tazi (DAF Societe E&E)",
            "counterparty_label": "PERIMETRE FINANCIER",
            "counterparty_lines": [
                "Exercice comptable : T4 2026 (Oct - Dec)",
                "Centre de cout FinOps : cc-ee-01",
                "Budget Cloud mensuel virtuel : 16,00 USD",
                "Statut : Pret pour validation DAF",
            ],
            "table_headers": ["Compte / Poste Analytique", "Budget", "Realise", "Ecart"],
            "table_rows": [
                ["Achats equipements electriques (611)", "420 000 MAD", "398 500 MAD", "-5.1%"],
                ["Maintenance & chantiers B2B (613)", "185 000 MAD", "184 500 MAD", "-0.3%"],
                ["Infrastructure Cloud Kubernetes & S3", "48 USD/trim", "42 USD/trim", "-12.5%"],
            ],
            "notes_lines": [
                "Rapprochement bancaire Q4 verifie sans anomalie.",
                "Amortissements materiels industriels integres.",
                "Right-Sizing K8s recommande : CPU 500m -> 350m.",
                "Archive comptable classe C1 (sans PII).",
            ],
            "summary_title": "SYNTHESE EXERCICE Q4",
            "summary_lines": [
                "Chiffre d'affaires HT : 980000 MAD",
                "Charges exploitation : 583000 MAD",
                "TVA 20% collectee : 196000 MAD",
                "Total TTC suivi : 1176000 MAD",
            ],
            "compliance_lines": [
                "Statut DLP attendu : STORE_CLASSIFIED (Domaine Comptabilite, C1).",
                "Zero donnee personnelle (aucun CIN, IBAN ni telephone).",
                "Piece prete pour archivage Tiering S3 Cold apres cloture.",
                "Isolation stricte garantie pour company_id = societe-ee.",
            ],
        },
    ],
    "telecom-a": [
        {
            "filename": "FAC-2026-9910_Telecom_A_Fibre_Entreprise.pdf",
            "expected_profile": "clean",
            "is_pii": False,
            "doc_badge": "FACTURE FIBRE B2B",
            "ref_code": "FAC-2026-9910",
            "doc_date": "19/12/2026",
            "title": "Facture Mensuelle — Abonnements Fibre Optique Entreprise",
            "subtitle": "Facture mensuelle abonnement Fibre Entreprise FAC-2026-9910 ICE 002310488000019 redevance telecom",
            "pdf_meta_title": "Facture FAC-2026-9910 Operateur Telecom A Fibre B2B",
            "pdf_meta_subject": "Facturation Fibre B2B Operateur Telecom A",
            "author": "Youssef Amrani (Facturation Telecom A)",
            "counterparty_label": "LOT ENTREPRISES B2B",
            "counterparty_lines": [
                "Grands Comptes Fibre Dediee — Zone Rabat-Casa",
                "Contrat cadre : CC-FIBRE-2026-88",
                "SLA garanti : 99,95 % disponibilite",
                "Periode : Decembre 2026",
            ],
            "table_headers": ["Offre Telecom / Lien Dedie", "Sites", "PU HT (MAD)", "Total HT (MAD)"],
            "table_rows": [
                ["Fibre Optique Dediee Symetrique 1 Gbps", "12", "11 000,00", "132 000,00"],
                ["Backbone MPLS Redondant & IPv4 /29", "12", "4 500,00", "54 000,00"],
                ["Supervision NOC 24/7 & Anti-DDoS", "12", "2 000,00", "24 000,00"],
            ],
            "notes_lines": [
                "Facturation mensuelle lot entreprises B2B.",
                "Redevance telecom conforme au tarif homologue.",
                "Aucune donnee personnelle abonne dans cette facture.",
                "Stockage cible : tenant-telecom-a-hot.",
            ],
            "summary_title": "TOTAL FACTURE TELECOM",
            "summary_lines": [
                "Montant HT : 210000 MAD",
                "TVA 20% : 42000 MAD",
                "Frais mise en service : 0 MAD",
                "Total TTC : 252000 MAD",
            ],
            "compliance_lines": [
                "Statut DLP attendu : STORE_CLASSIFIED (Domaine Facturation, C1).",
                "Extraction comptable : FAC-2026-9910, ICE 002310488000019, 252000 MAD TTC.",
                "Structure PDF 1.4 propre, sans script embarque.",
                "Cloisonnement multi-tenant : company_id = telecom-a.",
            ],
        },
        {
            "filename": "CONTRAT-5G-2026_Telecom_A_Abonne_Pro_PII.pdf",
            "expected_profile": "pii",
            "is_pii": True,
            "doc_badge": "CONTRAT PII — C3",
            "ref_code": "CTR-5G-2026-774",
            "doc_date": "20/12/2026",
            "title": "Contrat d'Abonnement 5G Pro & Mandat Prélèvement",
            "subtitle": "Contrat abonnement 5G client professionnel avec pieces justificatives Loi 09-08",
            "pdf_meta_title": "Contrat 5G Pro Operateur Telecom A (PII Loi 09-08)",
            "pdf_meta_subject": "Test quarantaine DLP PII Operateur Telecom A",
            "author": "Nadia Idrissi (DPO Telecom A)",
            "counterparty_label": "TITULAIRE DE LA LIGNE 5G",
            "counterparty_lines": [
                "Client Abonne 5G Business — Agence Agdal",
                "CIN BK991122",
                "Tel +212662112233",
                "Email : abonne@telecom-a.ma",
            ],
            "table_headers": ["Forfait & Services Inclus", "Duree", "PU HT (MAD)", "Total TTC (MAD)"],
            "table_rows": [
                ["Forfait 5G Pro Illimite + 200 Go Data", "24 mois", "625,00", "750,00"],
                ["Option Roaming International Europe/Maghreb", "24 mois", "116,67", "140,00"],
                ["Carte SIM / eSIM securisee entreprise", "1", "Inclus", "0,00"],
            ],
            "notes_lines": [
                "Contrat contenant des PII critiques (CIN + IBAN).",
                "Prelevement automatique mensuel autorise.",
                "Soumis au confinement automatique DLP 09-08.",
                "Revue DPO requise avant tout archivage.",
            ],
            "summary_title": "ENGAGEMENT MENSUEL",
            "summary_lines": [
                "Montant HT : 741.67 MAD",
                "TVA 20% : 148.33 MAD",
                "Caution materiel : 0 MAD",
                "Total TTC : 890 MAD",
            ],
            "compliance_lines": [
                "Piece identite client : CIN BK991122",
                "Mandat prelevement : IBAN MA64011519000001205000534921",
                "Coordonnees abonne : Tel +212662112233 | abonne@telecom-a.ma",
                "Action DLP attendue : QUARANTINE (C3) dans tenant-telecom-a-quarantine.",
            ],
        },
        {
            "filename": "TVA-Q4-2026_Telecom_A_Journal_Rapprochement.pdf",
            "expected_profile": "clean",
            "is_pii": False,
            "doc_badge": "JOURNAL TVA Q4",
            "ref_code": "TVA-TEL-Q4-2026",
            "doc_date": "21/12/2026",
            "title": "Journal Comptable & Déclaration TVA — Exercice Q4",
            "subtitle": "Journal comptable et declaration TVA exercice Q4 Operateur Telecom A rapprochement ecriture",
            "pdf_meta_title": "Journal TVA Q4 2026 Operateur Telecom A",
            "pdf_meta_subject": "Rapprochement comptable et TVA Operateur Telecom A",
            "author": "Nadia Idrissi (FinOps & DPO Telecom A)",
            "counterparty_label": "DECLARATION FISCALE TVA",
            "counterparty_lines": [
                "Regime : Encaissement mensuel / Synthese Q4",
                "Centre de cout : cc-tel-01",
                "ICE 002310488000019",
                "Controle rapprochement : Equilibre",
            ],
            "table_headers": ["Journal / Compte TVA", "Base HT", "Taux", "TVA (MAD)"],
            "table_rows": [
                ["TVA Facturee Abonnements Fibre B2B (4455)", "630 000 MAD", "20%", "126 000 MAD"],
                ["TVA Recuperable Equipements Reseau (3455)", "215 000 MAD", "20%", "-43 000 MAD"],
                ["TVA Recuperable Services Cloud & NOC", "45 000 MAD", "20%", "-9 000 MAD"],
            ],
            "notes_lines": [
                "Ecritures comptables rapprochees avec le grand livre.",
                "Aucune donnee personnelle abonne incluse.",
                "Piece destinee a l'archivage comptable 10 ans.",
                "Budget Cloud FinOps : 22,00 USD/mois maitrise.",
            ],
            "summary_title": "SYNTHESE TVA Q4",
            "summary_lines": [
                "Montant HT declare : 630000 MAD",
                "TVA 20% nette due : 74000 MAD",
                "Credit TVA reporte : 0 MAD",
                "Total TTC encaisse : 756000 MAD",
            ],
            "compliance_lines": [
                "Statut DLP attendu : STORE_CLASSIFIED (Domaine Comptabilite, C1).",
                "Zero PII detectee — conforme a l'export fiscal interne.",
                "Verification integrite SHA-256 et structure PDF validee.",
                "Cloisonnement multi-tenant : company_id = telecom-a.",
            ],
        },
    ],
    "restaurant-b": [
        {
            "filename": "TZ-2026-1219_Restaurant_B_Ticket_Z_Service.pdf",
            "expected_profile": "clean",
            "is_pii": False,
            "doc_badge": "TICKET Z CAISSE",
            "ref_code": "TZ-2026-1219",
            "doc_date": "20/12/2026",
            "title": "Ticket Z — Clôture de Caisse Service Dimanche Soir",
            "subtitle": "Ticket Z caisse restaurant TZ-2026-1219 facture journaliere restauration TVA 10% Total TTC 22800 MAD",
            "pdf_meta_title": "Ticket Z TZ-2026-1219 Restaurant B Service Dimanche",
            "pdf_meta_subject": "Cloture de caisse journaliere Restaurant B",
            "author": "Omar Chraibi (Responsable Caisse Restaurant B)",
            "counterparty_label": "POINT DE VENTE & SERVICE",
            "counterparty_lines": [
                "Caisse Principale #01 — Salle & Terrasse",
                "Service : Dimanche Midi & Soir (194 couverts)",
                "Terminal TPE rapproche sans ecart",
                "Centre de cout : cc-resto-01",
            ],
            "table_headers": ["Categorie Ventes Restauration", "Couverts", "TVA", "Total TTC (MAD)"],
            "table_rows": [
                ["Entrees, Plats Signatures & Grillades", "194", "10%", "15 400,00"],
                ["Desserts Maison & Patisserie", "132", "10%", "3 950,00"],
                ["Boissons Chaudes & Jus Frais", "186", "10%", "3 450,00"],
            ],
            "notes_lines": [
                "Cloture Z quotidienne conforme au journal caisse.",
                "Fort afflux week-end — archivage S3 Cold apres 30j.",
                "Aucune donnee bancaire ou identite client.",
                "Stockage cible : tenant-restaurant-b-hot.",
            ],
            "summary_title": "CLOTURE CAISSE Z",
            "summary_lines": [
                "Montant HT : 20727.27 MAD",
                "TVA 10% : 2072.73 MAD",
                "Especes / TPE : 8200 / 14600",
                "Total TTC : 22800 MAD",
            ],
            "compliance_lines": [
                "Statut DLP attendu : STORE_CLASSIFIED (Domaine Facturation, C1).",
                "Extraction automatique : TZ-2026-1219, TVA 10%, 22800 MAD TTC.",
                "Integrite binaire et empreinte SHA-256 verifiees.",
                "Cloisonnement multi-tenant : company_id = restaurant-b.",
            ],
        },
        {
            "filename": "PAIE-2026-12_Restaurant_B_Chef_Cuisine_PII.pdf",
            "expected_profile": "pii",
            "is_pii": True,
            "doc_badge": "PAIE RH — PII C3",
            "ref_code": "PAIE-RB-2026-12",
            "doc_date": "20/12/2026",
            "title": "Fiche de Paie — Chef de Cuisine Principal",
            "subtitle": "Bulletin de salaire personnel cuisine decembre 2026 — Donnees confidentielles RH",
            "pdf_meta_title": "Fiche de Paie Chef de Cuisine Restaurant B (PII)",
            "pdf_meta_subject": "Test quarantaine DLP PII Restaurant B",
            "author": "Salma Berrada (Gerante Restaurant B)",
            "counterparty_label": "EMPLOYE CUISINE",
            "counterparty_lines": [
                "Poste : Chef de Cuisine — Equipe Soir",
                "CIN CD445566",
                "Matricule CNSS : 204991822",
                "Tel +212670554433",
            ],
            "table_headers": ["Element de Remuneration", "Base", "Taux", "Montant (MAD)"],
            "table_rows": [
                ["Salaire mensuel brut chef de cuisine", "26 j", "100%", "13 500,00"],
                ["Prime de service week-end & qualite", "1", "Forfait", "1 500,00"],
                ["Cotisations CNSS / AMO / IR", "15 000", "16.0%", "-2 400,00"],
            ],
            "notes_lines": [
                "Fiche de salaire individuelle confidentielle.",
                "Contient CIN, IBAN et telephone personnel.",
                "Doit declencher la quarantaine C3 Loi 09-08.",
                "Acces reserve a la gerante et au proprietaire.",
            ],
            "summary_title": "SALAIRE NET A PAYER",
            "summary_lines": [
                "Salaire Brut : 15000 MAD",
                "Retenues sociales : 2400 MAD",
                "Mode : Virement RIB",
                "Total net : 12600 MAD",
            ],
            "compliance_lines": [
                "Identifiant salarie : CIN CD445566",
                "RIB / IBAN virement : IBAN MA64011519000001205000534921",
                "Telephone personnel : Tel +212670554433",
                "Action DLP attendue : QUARANTINE (C3) dans tenant-restaurant-b-quarantine.",
            ],
        },
        {
            "filename": "FAC-2026-3319_Restaurant_B_Fournisseur_Marche_Gros.pdf",
            "expected_profile": "clean",
            "is_pii": False,
            "doc_badge": "FACTURE ACHATS",
            "ref_code": "FAC-2026-3319",
            "doc_date": "19/12/2026",
            "title": "Facture Fournisseur Alimentaire — Marché de Gros",
            "subtitle": "Facture fournisseur alimentaire FAC-2026-3319 ICE 001887412000077 bon de commande cuisine",
            "pdf_meta_title": "Facture FAC-2026-3319 Restaurant B Marche de Gros",
            "pdf_meta_subject": "Facture fournisseur alimentaire Restaurant B",
            "author": "Salma Berrada (Gerante Restaurant B)",
            "counterparty_label": "FOURNISSEUR APPROVISIONNEMENT",
            "counterparty_lines": [
                "Centrale Produits Frais & Epicerie Fine",
                "Bon de livraison cuisine : BL-2026-882",
                "Reception verifiee par l'econome",
                "Paiement : Cheque fournisseur 15 jours",
            ],
            "table_headers": ["Lot Denrees & Approvisionnement", "Unite", "PU HT (MAD)", "Total HT (MAD)"],
            "table_rows": [
                ["Viandes, Volailles & Poissons Frais (Lot A)", "45 kg", "120,00", "5 400,00"],
                ["Fruits, Legumes de Saison & Herbes", "120 kg", "22,50", "2 700,00"],
                ["Huile d'olive, Epices & Produits Laitiers", "1 lot", "2 400,00", "2 400,00"],
            ],
            "notes_lines": [
                "Conformite chaine du froid verifiee a la reception.",
                "Piece rattachee au compte achats cuisine (611).",
                "Zero donnee personnelle — classification C1.",
                "Archive eligible Tiering S3 Cold (-32,67%).",
            ],
            "summary_title": "TOTAL FOURNISSEUR",
            "summary_lines": [
                "Montant HT : 10500 MAD",
                "TVA 20% : 2100 MAD",
                "Transport frigo : 0 MAD",
                "Total TTC : 12600 MAD",
            ],
            "compliance_lines": [
                "Statut DLP attendu : STORE_CLASSIFIED (Domaine Facturation, C1).",
                "Extraction comptable : FAC-2026-3319, ICE 001887412000077, 12600 MAD TTC.",
                "Structure PDF 1.4 propre, sans script ni macro.",
                "Cloisonnement multi-tenant : company_id = restaurant-b.",
            ],
        },
    ],
    "cabinet-audit-c": [
        {
            "filename": "HON-2026-0412_Cabinet_Audit_C_Mission_CAC.pdf",
            "expected_profile": "clean",
            "is_pii": False,
            "doc_badge": "NOTE HONORAIRES",
            "ref_code": "FAC-2026-0412",
            "doc_date": "21/12/2026",
            "title": "Note d'Honoraires — Mission Commissariat aux Comptes",
            "subtitle": "Facture honoraires FAC-2026-0412 ICE 003194205000088 audit legal et revue FinOps",
            "pdf_meta_title": "Note Honoraires FAC-2026-0412 Cabinet Audit C",
            "pdf_meta_subject": "Honoraires mission CAC Cabinet Audit C",
            "author": "Samira Hakimi (Directrice Financiere Cabinet Audit C)",
            "counterparty_label": "CLIENT MISSION AUDIT",
            "counterparty_lines": [
                "Groupe Industriel Nord — Direction Financiere",
                "Lettre de mission : LM-CAC-2026-14",
                "Centre de cout : cc-audit-01",
                "Reglement : Virement 30 jours",
            ],
            "table_headers": ["Phase Mission Audit & Conseil", "Jours", "TJM HT (MAD)", "Total HT (MAD)"],
            "table_rows": [
                ["Revue controle interne & procedures comptables", "4 j", "5 000,00", "20 000,00"],
                ["Audit conformite fiscale & rapprochement TVA", "2 j", "5 000,00", "10 000,00"],
                ["Rapport de synthese FinOps & gouvernance", "1 j", "5 000,00", "5 000,00"],
            ],
            "notes_lines": [
                "Jeu de test destine au 4e locataire onboarde en live.",
                "Mission realisee selon normes d'audit en vigueur.",
                "Aucune donnee personnelle dans la note d'honoraires.",
                "Stockage cible : tenant-cabinet-audit-c-hot.",
            ],
            "summary_title": "TOTAL HONORAIRES",
            "summary_lines": [
                "Montant HT : 35000 MAD",
                "TVA 20% : 7000 MAD",
                "Debours refactures : 0 MAD",
                "Total TTC : 42000 MAD",
            ],
            "compliance_lines": [
                "Statut DLP attendu : STORE_CLASSIFIED (Domaine Facturation, C1).",
                "Extraction automatique : FAC-2026-0412, ICE 003194205000088, 42000 MAD TTC.",
                "Structure PDF 1.4 validee sans contenu actif.",
                "Cloisonnement multi-tenant : company_id = cabinet-audit-c.",
            ],
        },
        {
            "filename": "MANDAT-2026_Cabinet_Audit_C_Client_KYC_PII.pdf",
            "expected_profile": "pii",
            "is_pii": True,
            "doc_badge": "KYC CONFIDENTIEL C3",
            "ref_code": "KYC-CAC-2026-09",
            "doc_date": "21/12/2026",
            "title": "Dossier Mandat KYC — Identification Dirigeant Client",
            "subtitle": "Contrat mandat audit KYC contenant piece identite CIN et coordonnees bancaires 09-08",
            "pdf_meta_title": "Dossier Mandat KYC Cabinet Audit C (PII)",
            "pdf_meta_subject": "Test DLP Loi 09-08 Cabinet Audit C",
            "author": "Ines Cherkaoui (DPO Cabinet Audit C)",
            "counterparty_label": "BENEFICIAIRE EFFECTIF (KYC)",
            "counterparty_lines": [
                "Dirigeant Mandataire Social — Dossier #09",
                "CIN EE334455",
                "Tel +212661445566",
                "Verification conformite CNDP / Loi 09-08",
            ],
            "table_headers": ["Piece Justificative KYC", "Statut", "Niveau", "Conservation"],
            "table_rows": [
                ["Verification identite dirigeant (CIN)", "Verifiee", "C3 PII", "Quarantaine"],
                ["Releve identite bancaire (IBAN MA)", "Verifiee", "C3 PII", "Quarantaine"],
                ["Attestation conformite anti-blanchiment", "Signee", "C2", "Chiffre S3"],
            ],
            "notes_lines": [
                "Dossier reglementaire KYC tres sensible.",
                "Contient CIN + IBAN + telephone personnel.",
                "Doit etre confine automatiquement par DLP 09-08.",
                "Consultation limitee au DPO et au proprietaire.",
            ],
            "summary_title": "STATUT CONFORMITE",
            "summary_lines": [
                "Cadre : RGPD & Loi 09-08",
                "Sensibilite : C3 Critique",
                "PII detectables : 3 types",
                "Action : QUARANTINE",
            ],
            "compliance_lines": [
                "Piece identite dirigeant : CIN EE334455",
                "Compte de reglement : IBAN MA64011519000001205000534921",
                "Telephone dirigeant : Tel +212661445566",
                "Action DLP attendue : QUARANTINE (C3) dans tenant-cabinet-audit-c-quarantine.",
            ],
        },
        {
            "filename": "RAPPORT-Q4-2026_Cabinet_Audit_C_Conformite_IGOV.pdf",
            "expected_profile": "clean",
            "is_pii": False,
            "doc_badge": "AUDIT IGOV Q4",
            "ref_code": "IGOV-CAC-Q4-2026",
            "doc_date": "21/12/2026",
            "title": "Rapport d'Audit Conformité IGOV & Sécurité Multi-Tenant",
            "subtitle": "Audit conformite RGPD 09-08 CNDP et isolation Zero-Trust Cabinet Audit C exercice Q4",
            "pdf_meta_title": "Rapport Audit IGOV Q4 2026 Cabinet Audit C",
            "pdf_meta_subject": "Audit conformite et gouvernance Cabinet Audit C",
            "author": "Ines Cherkaoui (DPO & Audit Cabinet Audit C)",
            "counterparty_label": "PERIMETRE AUDIT IGOV",
            "counterparty_lines": [
                "Cible : Plateforme CLIA Multi-Tenant",
                "Referentiels : RGPD, Loi 09-08, FinOps FOCUS",
                "Isolation DB : PostgreSQL 16 FORCE RLS",
                "Verdict global : Conforme (4/4 Chaos PASS)",
            ],
            "table_headers": ["Domaine Audite", "Controle", "Resultat", "Statut"],
            "table_rows": [
                ["Isolation reseau & RBAC (JWT + RLS)", "Cross-tenant 403", "100% bloque", "CONFORME"],
                ["Chiffrement & Integrite Coffre PDF", "SHA-256 + Presign", "Verifie", "CONFORME"],
                ["Sobriete Deep Learning ONNX INT8", "Compression poids", "-74.74%", "CONFORME"],
            ],
            "notes_lines": [
                "Synthese d'audit destinee au comite de gouvernance.",
                "Aucune donnee personnelle identifiante.",
                "Conserve dans l'espace isole cabinet-audit-c.",
                "Compatible tests structure, extraction et conformite.",
            ],
            "summary_title": "VERDICT AUDIT IGOV",
            "summary_lines": [
                "Controles reussis : 37 / 37",
                "Scenarios Chaos : 4 / 4 PASS",
                "Fuites cross-tenant : 0",
                "Avis : CERTIFIE CONFORME",
            ],
            "compliance_lines": [
                "Statut DLP attendu : STORE_CLASSIFIED (Domaine Juridique_Fiscal, C1).",
                "Zero PII critique detectee sur le rapport public interne.",
                "Structure PDF 1.4 propre, texte indexable et SHA-256 stable.",
                "Cloisonnement multi-tenant : company_id = cabinet-audit-c.",
            ],
        },
    ],
}


def generate_all_sample_pdfs(output_dir: Path) -> list[dict[str, Any]]:
    manifest: list[dict[str, Any]] = []
    for company_id, specs in DOCUMENT_SPECS.items():
        brand = BRANDS[company_id]
        company_dir = output_dir / company_id
        company_dir.mkdir(parents=True, exist_ok=True)
        for spec in specs:
            pdf_bytes = render_branded_document(brand, spec)
            out_path = company_dir / spec["filename"]
            out_path.write_bytes(pdf_bytes)
            manifest.append(
                {
                    "company_id": company_id,
                    "company_name": brand.company_name,
                    "filename": spec["filename"],
                    "relative_path": f"data/sample_pdfs/{company_id}/{spec['filename']}",
                    "expected_profile": spec["expected_profile"],
                    "is_pii": spec["is_pii"],
                    "size_bytes": len(pdf_bytes),
                    "sha256": hashlib.sha256(pdf_bytes).hexdigest(),
                    "brand_colors": {
                        "primary_dark": brand.primary_dark,
                        "accent": brand.accent,
                        "tint_bg": brand.tint_bg,
                    },
                }
            )
    (output_dir / "manifest.json").write_text(
        json.dumps({"total_files": len(manifest), "documents": manifest}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Genere les 12 PDF vectoriels brandes par entreprise.")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data/sample_pdfs")
    args = parser.parse_args()
    manifest = generate_all_sample_pdfs(args.output_dir)
    print(f"[CLIA] {len(manifest)} documents PDF brandes generes dans {args.output_dir}")
    for entry in manifest:
        print(
            f"  - {entry['relative_path']} ({entry['size_bytes']} o, "
            f"profile={entry['expected_profile']}, sha256={entry['sha256'][:12]}...)"
        )


if __name__ == "__main__":
    main()
