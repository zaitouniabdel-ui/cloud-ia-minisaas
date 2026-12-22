"""Genere la presentation PowerPoint Cloud Computing (16 slides) du projet CLIA Mini-SaaS.

Caracteristiques (V2 — Soutenance Optimisee) :
- 16 slides widescreen 16:9 focalisees 100 % sur le Cloud Computing
- SEULEMENT les 2 premiers tests sont executes en temps reel lors de la presentation (Slides 8 et 9)
- Les 5 autres tests (#3 a #7, Slides 10 a 14) sont presentes via des captures haute resolution pre-executees
- Utilite technique + justification pertinente du choix de CHAQUE technique Cloud sur toutes les slides
- Dernier slide (Slide 16) dedie aux limites actuelles du projet et aux ameliorations prochaines (Feuille de route V2)
- Liens directs cliquables sur chaque slide (GitHub Codespaces HTTPS + secours PC Local :8000 + GitHub/Jira)

Usage :
    python scripts/generate_cloud_presentation.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "docs" / "assets"
SLIDES_IMG = ASSETS / "slides"
OUT_PPTX = ROOT / "docs" / "CLIA_Presentation_Cloud_Computing_16_Slides.pptx"

# URLs live verifiees et permanentes (0 EUR, sans carte bancaire)
URL_CODESPACE = "https://literate-barnacle-r7g56j749g492pwg5-8000.app.github.dev"
URL_LOCAL = "http://127.0.0.1:8000"
URL_GITHUB = "https://github.com/zaitouniabdel-ui/cloud-ia-minisaas"
URL_GH_ACTIONS = f"{URL_GITHUB}/actions"
URL_JIRA = "https://abdelilah-zaitouni.atlassian.net/jira/software/projects/CLIA/boards/1"
URL_CS_IDE = "https://literate-barnacle-r7g56j749g492pwg5.github.dev/"

# Palette Executive Cloud-Native Dark Theme
BG_DARK = RGBColor(11, 17, 32)       # #0B1120
CARD_BG = RGBColor(17, 28, 51)       # #111C33
CARD_ALT = RGBColor(22, 34, 61)      # #16223D
CARD_DEEP = RGBColor(12, 22, 41)     # #0C1629
BORDER_SUB = RGBColor(38, 56, 89)    # #263859
TEXT_MAIN = RGBColor(248, 250, 252)  # #F8FAFC
TEXT_BODY = RGBColor(203, 213, 225)  # #CBD5E1
TEXT_MUTED = RGBColor(148, 163, 184) # #94A3B8

SKY = RGBColor(56, 189, 248)         # #38BDF8
EMERALD = RGBColor(16, 185, 129)     # #10B981
VIOLET = RGBColor(167, 139, 250)     # #A78BFA
AMBER = RGBColor(245, 158, 11)       # #F59E0B
ROSE = RGBColor(244, 63, 94)         # #F43F5E
LINK_BLUE = RGBColor(125, 211, 252)  # #7DD3FC

FONT_NAME = "Segoe UI"


def set_slide_bg(slide, color: RGBColor = BG_DARK) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    fill_color: RGBColor,
    border_color: RGBColor | None = None,
    border_pt: float = 1.0,
    rounded: bool = True,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            shp.adjustments[0] = 0.04
        except Exception:
            pass
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if border_color is not None:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    return shp


def add_text(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    size: float = 12,
    color: RGBColor = TEXT_MAIN,
    bold: bool = False,
    align=PP_ALIGN.LEFT,
    font_name: str = FONT_NAME,
    hyperlink: str | None = None,
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.03)
    tf.margin_right = Inches(0.03)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font_name
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    if hyperlink:
        r.hyperlink.address = hyperlink
    return tb


def add_bullets(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    items: list[tuple[str, str]],
    size: float = 10.0,
    accent: RGBColor = SKY,
    space_after: float = 4.2,
) -> None:
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.03)
    tf.margin_right = Inches(0.03)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.12
        r_dot = p.add_run()
        r_dot.text = "▸ "
        r_dot.font.name = FONT_NAME
        r_dot.font.size = Pt(size)
        r_dot.font.bold = True
        r_dot.font.color.rgb = accent

        if lead:
            r_lead = p.add_run()
            r_lead.text = f"{lead} : " if body else lead
            r_lead.font.name = FONT_NAME
            r_lead.font.size = Pt(size)
            r_lead.font.bold = True
            r_lead.font.color.rgb = TEXT_MAIN

        if body:
            r_body = p.add_run()
            r_body.text = body
            r_body.font.name = FONT_NAME
            r_body.font.size = Pt(size)
            r_body.font.color.rgb = TEXT_BODY


def add_tech_rationale_list(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    entries: list[tuple[str, str, str]],
    accent: RGBColor = SKY,
    size: float = 9.4,
    space_after: float = 4.2,
) -> None:
    """Affiche une liste structuree Technique -> Utilite + Choix pertinent."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.03)
    tf.margin_right = Inches(0.03)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)

    for idx, (tech, utility, choice) in enumerate(entries):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.10

        r_tag = p.add_run()
        r_tag.text = f"◆ {tech} — "
        r_tag.font.name = FONT_NAME
        r_tag.font.size = Pt(size)
        r_tag.font.bold = True
        r_tag.font.color.rgb = accent

        r_ulbl = p.add_run()
        r_ulbl.text = "Utilité : "
        r_ulbl.font.name = FONT_NAME
        r_ulbl.font.size = Pt(size)
        r_ulbl.font.bold = True
        r_ulbl.font.color.rgb = TEXT_MAIN

        r_u = p.add_run()
        r_u.text = f"{utility}  "
        r_u.font.name = FONT_NAME
        r_u.font.size = Pt(size)
        r_u.font.color.rgb = TEXT_BODY

        r_clbl = p.add_run()
        r_clbl.text = "Choix : "
        r_clbl.font.name = FONT_NAME
        r_clbl.font.size = Pt(size)
        r_clbl.font.bold = True
        r_clbl.font.color.rgb = AMBER

        r_c = p.add_run()
        r_c.text = choice
        r_c.font.name = FONT_NAME
        r_c.font.size = Pt(size)
        r_c.font.color.rgb = TEXT_BODY


def add_mode_pill(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    label: str,
    accent: RGBColor,
    bg_color: RGBColor = CARD_ALT,
) -> None:
    shp = add_rect(slide, x, y, w, h, bg_color, border_color=accent, border_pt=1.3)
    tf = shp.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name = FONT_NAME
    r.font.size = Pt(8.6)
    r.font.bold = True
    r.font.color.rgb = accent


def add_header_and_footer(
    slide,
    slide_num: int,
    section_tag: str,
    title: str,
    subtitle: str,
    accent: RGBColor = SKY,
    right_pill: tuple[str, RGBColor] | None = None,
) -> None:
    set_slide_bg(slide)
    add_rect(slide, 0.0, 0.0, 13.333, 0.07, accent, rounded=False)

    pill_w = min(4.8, max(2.0, len(section_tag) * 0.092 + 0.45))
    add_mode_pill(slide, 0.45, 0.20, pill_w, 0.29, section_tag.upper(), accent, CARD_ALT)

    if right_pill is not None:
        r_label, r_col = right_pill
        rw = min(4.3, max(2.3, len(r_label) * 0.088 + 0.48))
        add_mode_pill(slide, 12.88 - rw, 0.20, rw, 0.29, r_label, r_col, CARD_DEEP)

    add_text(slide, 0.45, 0.54, 12.43, 0.44, title, size=20.2, color=TEXT_MAIN, bold=True)
    add_text(slide, 0.45, 0.98, 12.43, 0.30, subtitle, size=10.5, color=TEXT_MUTED)
    add_rect(slide, 0.45, 1.32, 12.43, 0.015, BORDER_SUB, rounded=False)

    # Footer bar
    add_rect(slide, 0.0, 7.12, 13.333, 0.38, RGBColor(8, 13, 25), rounded=False)
    add_rect(slide, 0.0, 7.12, 13.333, 0.012, BORDER_SUB, rounded=False)
    add_text(
        slide,
        0.45,
        7.17,
        6.5,
        0.26,
        "CLIA Mini-SaaS · Module Cloud Computing (S3) · Équipe M1–M4 · Budget 0,00 €",
        size=8.6,
        color=TEXT_MUTED,
    )
    add_text(
        slide,
        7.2,
        7.17,
        4.6,
        0.26,
        "Portail Live : Codespaces HTTPS (/demo & /3d-cloud) · Secours Local :8000",
        size=8.6,
        color=LINK_BLUE,
        align=PP_ALIGN.RIGHT,
        hyperlink=f"{URL_CODESPACE}/demo",
    )
    add_text(
        slide,
        11.95,
        7.17,
        0.95,
        0.26,
        f"{slide_num:02d} / 16",
        size=9.4,
        color=accent,
        bold=True,
        align=PP_ALIGN.RIGHT,
    )


def add_fitted_image_card(
    slide,
    img_path: Path,
    x: float,
    y: float,
    w: float,
    h: float,
    caption: str,
    border_color: RGBColor = BORDER_SUB,
    caption_color: RGBColor = TEXT_MUTED,
) -> None:
    add_rect(slide, x, y, w, h, CARD_BG, border_color=border_color, border_pt=1.3)
    cap_h = 0.36 if caption else 0.0
    pad = 0.09
    avail_w = w - 2 * pad
    avail_h = h - 2 * pad - cap_h

    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    if avail_w / avail_h > ratio:
        disp_h = avail_h
        disp_w = disp_h * ratio
    else:
        disp_w = avail_w
        disp_h = disp_w / ratio

    img_x = x + (w - disp_w) / 2.0
    img_y = y + pad + (avail_h - disp_h) / 2.0
    slide.shapes.add_picture(str(img_path), Inches(img_x), Inches(img_y), width=Inches(disp_w), height=Inches(disp_h))

    if caption:
        add_text(
            slide,
            x + 0.08,
            y + h - cap_h - 0.02,
            w - 0.16,
            cap_h,
            caption,
            size=8.3,
            color=caption_color,
            align=PP_ALIGN.CENTER,
        )


def add_direct_link_bar(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    primary_label: str,
    primary_url: str,
    secondary_label: str | None = None,
    secondary_url: str | None = None,
    meta_note: str | None = None,
    accent: RGBColor = EMERALD,
) -> None:
    add_rect(slide, x, y, w, h, RGBColor(10, 26, 44), border_color=accent, border_pt=1.3)
    tb = slide.shapes.add_textbox(Inches(x + 0.14), Inches(y + 0.05), Inches(w - 0.28), Inches(h - 0.08))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0.01)

    p1 = tf.paragraphs[0]
    p1.space_after = Pt(2)
    r0 = p1.add_run()
    r0.text = f"🔗 {primary_label} : "
    r0.font.name = FONT_NAME
    r0.font.size = Pt(9.0)
    r0.font.bold = True
    r0.font.color.rgb = accent

    r1 = p1.add_run()
    r1.text = primary_url
    r1.font.name = "Consolas"
    r1.font.size = Pt(8.5)
    r1.font.bold = True
    r1.font.color.rgb = LINK_BLUE
    r1.hyperlink.address = primary_url

    if secondary_label and secondary_url:
        p2 = tf.add_paragraph()
        p2.space_after = Pt(2)
        r2a = p2.add_run()
        r2a.text = f"⚡ {secondary_label} : "
        r2a.font.name = FONT_NAME
        r2a.font.size = Pt(8.6)
        r2a.font.bold = True
        r2a.font.color.rgb = AMBER

        r2b = p2.add_run()
        r2b.text = secondary_url
        r2b.font.name = "Consolas"
        r2b.font.size = Pt(8.2)
        r2b.font.color.rgb = TEXT_BODY
        r2b.hyperlink.address = secondary_url

    if meta_note:
        p3 = tf.add_paragraph()
        r3 = p3.add_run()
        r3.text = meta_note
        r3.font.name = FONT_NAME
        r3.font.size = Pt(8.4)
        r3.font.color.rgb = TEXT_MUTED


def add_kpi_chip(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    value: str,
    label: str,
    accent: RGBColor = SKY,
) -> None:
    add_rect(slide, x, y, w, h, CARD_ALT, border_color=accent, border_pt=1.1)
    add_text(slide, x + 0.06, y + 0.06, w - 0.12, 0.34, value, size=15.0, color=accent, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, x + 0.06, y + 0.40, w - 0.12, h - 0.44, label, size=8.4, color=TEXT_BODY, align=PP_ALIGN.CENTER)


def build_presentation() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1 — PAGE DE TITRE (HERO CLOUD COMPUTING + PLAN DE DÉMO)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1)
    add_rect(s1, 0.0, 0.0, 13.333, 0.10, SKY, rounded=False)

    add_mode_pill(s1, 0.55, 0.42, 4.60, 0.34, "MODULE CLOUD COMPUTING (S3) · SOUTENANCE", SKY, CARD_ALT)

    add_text(s1, 0.55, 0.86, 6.1, 1.56, "CLIA Mini-SaaS\nArchitecture Cloud-Native\nMulti-Locataires", size=25.5, color=TEXT_MAIN, bold=True)
    add_text(
        s1,
        0.55,
        2.44,
        6.1,
        0.92,
        "Isolation Zero-Trust 4 couches · OpenTofu & Kyverno · Stockage S3 & Coffre PDF HMAC · Collaboration SSE · FinOps FOCUS · Chaos 4/4 · Limites & Feuille de Route V2",
        size=11.0,
        color=TEXT_BODY,
    )

    add_kpi_chip(s1, 0.55, 3.54, 1.42, 0.84, "0,00 €", "Budget Cloud\n(0 CB · OSS)", EMERALD)
    add_kpi_chip(s1, 2.09, 3.54, 1.42, 0.84, "≤ 3,5 Go", "Helm 6 Charts\nsur k3d 3 nœuds", SKY)
    add_kpi_chip(s1, 3.63, 3.54, 1.42, 0.84, "2 LIVE + 5", "Tests direct +\n5 captures", VIOLET)
    add_kpi_chip(s1, 5.17, 3.54, 1.42, 0.84, "41 / 41", "Tests TDD &\n8/8 3D Cloud", AMBER)

    add_rect(s1, 0.55, 4.58, 6.04, 1.18, CARD_BG, border_color=BORDER_SUB, border_pt=1.1)
    add_text(s1, 0.72, 4.66, 5.7, 0.26, "ÉQUIPE PROJET (4 ÉTUDIANTS · ACCÈS LIVE PARTAGÉ)", size=9.2, color=SKY, bold=True)
    add_text(
        s1,
        0.72,
        4.94,
        5.7,
        0.74,
        "M1 : Abdelilah Zaitouni (zaitouniabdel@gmail.com) · M2 : aissati689@gmail.com\nM3 : Abdelaziz Afrakla (afraklaabdelaziz@gmail.com) · M4 : Nouhaila Salami (nouhaila.salami99@gmail.com)",
        size=9.2,
        color=TEXT_BODY,
    )

    add_direct_link_bar(
        s1,
        0.55,
        5.94,
        6.04,
        0.98,
        "Portail Cloud Codespaces",
        f"{URL_CODESPACE}/demo",
        "Studio 3D Cloud (8/8 PASS)",
        f"{URL_CODESPACE}/3d-cloud",
        f"Secours PC Local : {URL_LOCAL}/demo  |  GitHub : zaitouniabdel-ui/cloud-ia-minisaas (mdp : 1234)",
        accent=EMERALD,
    )

    add_fitted_image_card(
        s1,
        SLIDES_IMG / "s01_studio_3d_cloud_live.png",
        6.82,
        0.44,
        6.06,
        4.00,
        "Capture live Codespaces (/3d-cloud) : Studio 3D Cloud Computing 4 couches — 8 / 8 PASS",
        border_color=SKY,
        caption_color=TEXT_BODY,
    )
    add_rect(s1, 6.82, 4.58, 6.06, 2.34, CARD_BG, border_color=EMERALD, border_pt=1.2)
    add_text(s1, 7.00, 4.68, 5.7, 0.28, "FORMAT DE SOUTENANCE — 2 TESTS EN DIRECT + 5 PREUVES CAPTURÉES", size=9.2, color=EMERALD, bold=True)
    add_bullets(
        s1,
        7.00,
        4.98,
        5.7,
        1.86,
        [
            ("Slides 2–7 (Architecture & Choix)", "Utilité technique et justification (ADR) de chaque brique Cloud retenue."),
            ("Slides 8–9 (⚡ 2 TESTS LIVE)", "Exécutés en temps réel devant le jury : #1 Isolation 401/403 (90 s) & #2 Coffre PDF HMAC (2 min)."),
            ("Slides 10–15 (📸 5 Tests & CI/CD)", "Onboarding, SSE/RBAC, PDF Option 1, FinOps/Noisy Neighbor, Chaos 4/4 & DevSecOps en captures vérifiées."),
            ("Slide 16 (Limites & V2)", "Analyse critique honnête des limites actuelles et feuille de route d'améliorations prioritaires."),
        ],
        size=9.2,
        accent=EMERALD,
        space_after=3.8,
    )
    add_text(s1, 11.95, 7.17, 0.95, 0.26, "01 / 16", size=9.4, color=SKY, bold=True, align=PP_ALIGN.RIGHT)

    # =========================================================================
    # SLIDE 2 — STRATÉGIE CLOUD : REPLATFORM/REFACTOR & BRIDGE-SILO (ADR-02)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s2,
        2,
        "01 · Stratégie & Concepts Cloud",
        "Du Lift-and-Shift au Modèle Cloud-Native Bridge-Silo",
        "Utilité et justification de la stratégie de migration, des 4 couches Cloud et du cloisonnement hybride (ADR-02)",
        accent=SKY,
        right_pill=("ADR-02 · BRIDGE-SILO", SKY),
    )

    add_rect(s2, 0.45, 1.48, 5.55, 4.50, CARD_BG, border_color=BORDER_SUB)
    add_text(s2, 0.63, 1.58, 5.2, 0.28, "Techniques Cloud : Utilité & Justification du Choix", size=11.6, color=SKY, bold=True)
    add_tech_rationale_list(
        s2,
        0.63,
        1.90,
        5.18,
        3.98,
        [
            (
                "Replatform + Refactor (vs Lift-and-Shift)",
                "Découple le stockage objet (S3), l'IAM (OIDC) et le bus événementiel au lieu de copier un monolithe POSIX.",
                "Élimine le couplage disque local et l'absence d'isolation inter-clients inhérents au Rehost.",
            ),
            (
                "Architecture Bridge-Silo (ADR-02)",
                "Mutualise le Control Plane (Keycloak, MinIO, RabbitMQ) tout en cloisonnant chaque client par Namespace, NetworkPolicy, Bucket et FORCE RLS.",
                "Compromis optimal vs Silo pur (1 cluster/client : RAM explosive) et Pool pur (risque fuite cross-tenant).",
            ),
            (
                "Pile IaaS → CaaS → PaaS → SaaS",
                "Sépare responsabilités matérielles (Docker/Codespaces), orchestration (k3d), services managés (PG/MinIO/RMQ) et portail (/demo).",
                "Permet de remplacer n'importe quelle couche (ex. k3d → Oracle OKE) sans réécrire le code métier.",
            ),
            (
                "Local-First Cloud-Portable & 12-Factor",
                "Reproduit localement les API CNCF standards (K8s, S3, OIDC, AMQP, PromQL) avec configuration externalisée.",
                "Garantit 0 € de dépense, zéro vendor lock-in et immunité aux coupures de crédits Cloud gratuits.",
            ),
        ],
        accent=SKY,
        size=9.3,
        space_after=5.5,
    )

    add_fitted_image_card(
        s2,
        SLIDES_IMG / "s02_cloud_layers.png",
        6.18,
        1.48,
        6.70,
        4.50,
        "Architecture Cloud 4 couches (Bridge-Silo) : 4 barrières indépendantes de Defense-in-Depth",
        border_color=SKY,
    )

    add_direct_link_bar(
        s2,
        0.45,
        6.10,
        12.43,
        0.88,
        "Explorer les 4 couches en 3D Cloud (Codespaces)",
        f"{URL_CODESPACE}/3d-cloud",
        "Secours PC Local",
        f"{URL_LOCAL}/3d-cloud",
        "Standards ouverts CNCF · 0 verrouillage fournisseur · Documentation ADR-01 à ADR-06 dans CAHIER_DES_CHARGES_CLOUD_IA.md",
        accent=SKY,
    )

    # =========================================================================
    # SLIDE 3 — ORCHESTRATION KUBERNETES K3D, HELM 6 CHARTS & CONTENEURS
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s3,
        3,
        "02 · Orchestration CaaS & Conteneurs",
        "Kubernetes k3d (k3s), Helm (6 Charts) & Conteneurs Durcis Alpine",
        "Comment exécuter un cluster multi-nœuds certifié CNCF sous 3,50 Go de limites RAM sur un PC étudiant 16 Go",
        accent=SKY,
        right_pill=("ADR-01 & ADR-03 · ≤ 3,5 GO", SKY),
    )

    add_rect(s3, 0.45, 1.48, 5.55, 4.50, CARD_BG, border_color=BORDER_SUB)
    add_text(s3, 0.63, 1.58, 5.2, 0.28, "Techniques CaaS : Utilité & Justification du Choix", size=11.6, color=SKY, bold=True)
    add_tech_rationale_list(
        s3,
        0.63,
        1.90,
        5.18,
        3.98,
        [
            (
                "k3d / k3s v1.31.4 CNCF (ADR-01)",
                "Déploie un cluster Kubernetes multi-nœuds (1 server + 2 agents) léger (< 100 Mo binaire) dans Docker.",
                "Écarte EKS/GKE (~73 $/mois) et Docker Compose seul (dépourvu de NetworkPolicy, ResourceQuota et Kyverno).",
            ),
            (
                "Helm (6 Charts allégés ≤ 3,5 Go)",
                "Package Keycloak, PostgreSQL, MinIO, RabbitMQ, Prometheus/Grafana et API Gateway via values.yaml.",
                "Garantit un budget maîtrisé (1,81 GiB requests / 3,50 GiB limits) et un déploiement reproductible en 1 script.",
            ),
            (
                "Docker Multi-Stage Alpine & Non-Root",
                "Image builder → runtime minimal UID 10001, readOnlyRootFilesystem, seccomp RuntimeDefault, drop ALL.",
                "Réduit l'API Gateway à ~38 MiB RAM réels (196 Mo runtime complet) et atteint 0 CVE CRITICAL/HIGH Trivy.",
            ),
            (
                "Traefik v3 & FileBrowser 64 Mi (ADR-03)",
                "Ingress L7 TLS multi-hôtes intégré à k3s + interface fichiers Go ultra-légère connectée OIDC/S3.",
                "Traefik coûte 0 RAM additionnelle ; FileBrowser (64 Mi/tenant) remplace Nextcloud (> 3 Go RAM/tenant).",
            ),
        ],
        accent=SKY,
        size=9.3,
        space_after=5.2,
    )

    add_fitted_image_card(
        s3,
        SLIDES_IMG / "s01_studio_3d_cloud_live.png",
        6.18,
        1.48,
        6.70,
        4.50,
        "Capture live (/3d-cloud) : Topologie 3D des 12 blocs Cloud-Native (k3d, Helm, OpenTofu, Kyverno, S3, RLS) — 8/8 PASS",
        border_color=SKY,
    )

    add_direct_link_bar(
        s3,
        0.45,
        6.10,
        12.43,
        0.88,
        "Studio 3D Cloud Computing (Codespaces)",
        f"{URL_CODESPACE}/3d-cloud",
        "Secours PC Local",
        f"{URL_LOCAL}/3d-cloud",
        "Reproductibilité CLI : k3d cluster create --config infra/k3d/cluster-config.yaml && bash infra/helm/install-platform.sh",
        accent=SKY,
    )

    # =========================================================================
    # SLIDE 4 — IAC OPENTOFU & POLICY-AS-CODE KYVERNO ENFORCE
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s4,
        4,
        "03 · IaC & Policy-as-Code",
        "Provisioning Déclaratif OpenTofu (HCL) & Kyverno Enforce",
        "Remplacer le Click-Ops par une infrastructure versionnée et des garde-fous bloquants dès l'admission Kubernetes",
        accent=AMBER,
        right_pill=("IAC + 3 POLICIES ENFORCE", AMBER),
    )

    add_rect(s4, 0.45, 1.48, 5.65, 4.50, CARD_BG, border_color=BORDER_SUB)
    add_text(s4, 0.63, 1.58, 5.3, 0.28, "Techniques IaC / PaC : Utilité & Justification du Choix", size=11.6, color=AMBER, bold=True)
    add_tech_rationale_list(
        s4,
        0.63,
        1.90,
        5.28,
        3.98,
        [
            (
                "OpenTofu (HCL) vs Terraform BSL",
                "Provisionne de façon déclarative Namespace, ResourceQuota, LimitRange, NetworkPolicy, ServiceAccount et ConfigMap.",
                "Fork open-source CNCF/Linux (MPL-2.0) choisi face à la licence BSL restrictive de Terraform ; 100 % compatible.",
            ),
            (
                "ResourceQuota, LimitRange & NetworkPolicy",
                "Plafonne CPU/RAM/Pods par entreprise et bloque par défaut tout flux horizontal inter-namespaces (Default-Deny CNI).",
                "Supprime les mouvements latéraux et contient les pics CPU/RAM sans nécessiter un cluster dédié par PME.",
            ),
            (
                "Kyverno (3 ClusterPolicies Enforce)",
                "Admission Controller natif K8s bloquant tout pod root, sans limits, tag :latest ou sans labels FinOps.",
                "Règles en pur YAML plus maintenables que Rego (OPA) ; mode Enforce bloque avant création (sécurité by design).",
            ),
            (
                "ServiceAccount & Image Tag Pinning",
                "automountServiceAccountToken=false + interdiction !*:latest sur tous les workloads locataires et IA.",
                "Coupe l'accès non sollicité à l'API K8s et garantit que l'image exécutée correspond exactement au scan Trivy.",
            ),
        ],
        accent=AMBER,
        size=9.3,
        space_after=5.2,
    )

    add_fitted_image_card(
        s4,
        SLIDES_IMG / "s04_opentofu_rls.png",
        6.28,
        1.48,
        6.60,
        4.50,
        "Capture live (Onglet 3) : Bloc HCL OpenTofu généré (375m / 398Mi, max_pods=6) + requêtes SQL FORCE RLS",
        border_color=AMBER,
    )

    add_direct_link_bar(
        s4,
        0.45,
        6.10,
        12.43,
        0.88,
        "Consulter le HCL OpenTofu & RLS en live (Codespaces)",
        f"{URL_CODESPACE}/demo",
        "Code source Module OpenTofu & Kyverno",
        f"{URL_GITHUB}/tree/main/infra",
        "Validation continue en CI GitHub : tofu fmt -check + tofu validate + scan Trivy IaC (0 misconfiguration CRITICAL/HIGH)",
        accent=AMBER,
    )

    # =========================================================================
    # SLIDE 5 — MULTI-TENANCY STRICT : KEYCLOAK OIDC, JWT, RBAC & FORCE RLS
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s5,
        5,
        "04 · Multi-Tenancy & IAM Zero-Trust",
        "Identité Zero-Trust : Keycloak OIDC, JWT, RBAC & PostgreSQL FORCE RLS",
        "10 utilisateurs uniques par entreprise (UUIDv5) + 4 comptes étudiants M1–M4 avec imperméabilité API & SQL",
        accent=VIOLET,
        right_pill=("NIST SP 800-207 · 30+5 USERS", VIOLET),
    )

    add_rect(s5, 0.45, 1.48, 5.55, 4.50, CARD_BG, border_color=BORDER_SUB)
    add_text(s5, 0.63, 1.58, 5.2, 0.28, "Techniques IAM & SQL : Utilité & Justification du Choix", size=11.6, color=VIOLET, bold=True)
    add_tech_rationale_list(
        s5,
        0.63,
        1.90,
        5.18,
        3.98,
        [
            (
                "Keycloak 26 (OIDC / SSO) & Claims JWT",
                "Fédère l'authentification et injecte user_id, tenant_id, company_id, cost_center et roles signés dans le JWT.",
                "Standard CNCF open-source à 0 € (calibré -Xmx512m) évitant un auth maison fragile ; stateless et rapide.",
            ),
            (
                "UUIDv5 + PBKDF2-HMAC-SHA256",
                "Assigne un identifiant 128 bits unique par utilisateur/entreprise et hache les mots de passe avec sel aléatoire.",
                "Supprime toute collision inter-entreprises, empêche l'énumération (/users/1) et protège les empreintes.",
            ),
            (
                "RBAC (4 Rôles) & API Gateway Zero-Trust",
                "Sépare tenant_user, compliance_officer, finops_admin et platform_admin ; rejette toute requête anonyme (401).",
                "Le tenant_id est extrait uniquement du JWT vérifié (jamais du corps HTTP), neutralisant l'usurpation.",
            ),
            (
                "PostgreSQL 16 ENABLE + FORCE RLS",
                "Applique automatiquement un filtre par ligne selon app.current_tenant sur users, documents, pdfs et reports.",
                "Même une requête SELECT * sans clause WHERE (ou le propriétaire de table) ne peut lire un autre locataire.",
            ),
        ],
        accent=VIOLET,
        size=9.3,
        space_after=5.2,
    )

    add_fitted_image_card(
        s5,
        SLIDES_IMG / "s05_login_codespaces.png",
        6.18,
        1.48,
        6.70,
        4.50,
        "Capture live Codespaces (/demo) : Écran Login Zero-Trust (0 jeton avant auth) · 3 entreprises (30 users) + Équipe CLIA (5)",
        border_color=VIOLET,
    )

    add_direct_link_bar(
        s5,
        0.45,
        6.10,
        12.43,
        0.88,
        "Portail Login Zero-Trust (Codespaces)",
        f"{URL_CODESPACE}/demo",
        "Secours PC Local",
        f"{URL_LOCAL}/demo",
        "Comptes équipe (mdp 1234) : zaitouniabdel@gmail.com · aissati689@gmail.com · afraklaabdelaziz@gmail.com · nouhaila.salami99@gmail.com",
        accent=VIOLET,
    )

    # =========================================================================
    # SLIDE 6 — HÉBERGEMENT CLOUD HYBRIDE LIVE : CODESPACES + PC LOCAL
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s6,
        6,
        "05 · Déploiement Cloud Live 0 €",
        "Double Hébergement Sans Carte Bancaire : Codespaces + PC Local",
        "Arbitrage pragmatique suite aux blocages réels des PaaS gratuits : continuité garantie pour la soutenance",
        accent=EMERALD,
        right_pill=("0,00 € · TIMEOUT 240 MIN", EMERALD),
    )

    add_rect(s6, 0.45, 1.48, 5.40, 4.50, CARD_BG, border_color=BORDER_SUB)
    add_text(s6, 0.63, 1.58, 5.05, 0.28, "Choix d'Hébergement : Utilité & Retour d'Expérience", size=11.5, color=EMERALD, bold=True)
    add_tech_rationale_list(
        s6,
        0.63,
        1.90,
        5.05,
        3.98,
        [
            (
                "GitHub Codespaces (DevContainer + DinD)",
                "Conteneur Cloud 2 vCPU / 8 Go RAM avec URL HTTPS fixe, port 8000 Public et démarrage auto postStartCommand.",
                "Retenu (60 h/mois, 0 CB, idle timeout porté à 240 min) après échec réel de Hugging Face (quota CPU=0 / 403) et Render Free (CB exigée).",
            ),
            (
                "Reverse Proxy HTTPS & Port Forwarding",
                "Chiffre en TLS les échanges JWT/PDF et ouvre l'accès 4G/5G au jury et aux 4 étudiants sans nom de domaine.",
                "Évite les tunnels anonymes éphémères (*.trycloudflare.com expirés sur coupure Wi-Fi / NXDOMAIN).",
            ),
            (
                "Serveur Local PC (0.0.0.0:8000 · Plan B)",
                "local_server.py autonome (--warmup, 196 Mo RAM) prêt en local et sur Wi-Fi LAN avec support HTTP HEAD.",
                "Élimine tout « effet démo » en salle si le Wi-Fi coupe : bascule instantanée sur 127.0.0.1:8000.",
            ),
            (
                "FastAPI / Uvicorn & Serveur Autonome",
                "API REST + SSE + OpenAPI haute réactivité à faible empreinte mémoire (vs stacks JVM lourdes).",
                "Permet un démarrage à froid < 3 s dans Codespaces tout en restant identique aux contrats K8s.",
            ),
        ],
        accent=EMERALD,
        size=9.2,
        space_after=5.0,
    )

    add_fitted_image_card(
        s6,
        SLIDES_IMG / "s06_dual_hosting.png",
        6.03,
        1.48,
        6.85,
        4.50,
        "Topologie Double Hébergement vérifiée : GitHub Codespaces HTTPS fixe + PC Local :8000 (zéro CB, zéro veille)",
        border_color=EMERALD,
    )

    add_direct_link_bar(
        s6,
        0.45,
        6.10,
        12.43,
        0.88,
        "Serveur #1 Cloud Public HTTPS (Codespaces)",
        f"{URL_CODESPACE}/demo",
        "Serveur #2 Secours PC Local",
        f"{URL_LOCAL}/demo",
        f"IDE Codespace partagé : {URL_CS_IDE}  |  4 étudiants Collaborators sur GitHub main",
        accent=EMERALD,
    )

    # =========================================================================
    # SLIDE 7 — STOCKAGE OBJET S3 (MINIO / R2) & COFFRE PDF SÉCURISÉ HMAC
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s7,
        7,
        "06 · Stockage Objet S3 & Coffre PDF",
        "Stockage Cloisonné MinIO S3, ILM, Cloudflare R2 & Coffre PDF HMAC",
        "Architecture objet découplée du système de fichiers local avec intégrité SHA-256 et téléchargements présignés",
        accent=SKY,
        right_pill=("S3 + ILM + R2 ZERO-EGRESS", SKY),
    )

    add_rect(s7, 0.45, 1.48, 5.55, 4.50, CARD_BG, border_color=BORDER_SUB)
    add_text(s7, 0.63, 1.58, 5.2, 0.28, "Techniques Stockage : Utilité & Justification du Choix", size=11.6, color=SKY, bold=True)
    add_tech_rationale_list(
        s7,
        0.63,
        1.90,
        5.18,
        3.98,
        [
            (
                "MinIO S3 (3 Buckets / Tenant) + SSE-S3",
                "Fournit une API S3 complète en local (-hot, -cold, -quarantine) avec chiffrement serveur au repos et événements.",
                "Évite AWS S3 payant tout en garantissant la portabilité API S3 et la souveraineté RGPD / Loi 09-08.",
            ),
            (
                "ILM (Hot/Warm/Cold) & Cloudflare R2 DR",
                "Déplace les fichiers froids selon tags ML (ilm-policy.json) et réplique en DR vers R2 (10 Go Free, 0 $ egress).",
                "Réduit le coût stockage de 23,9 % à 32,7 % et élimine les frais imprévisibles de bande passante sortante.",
            ),
            (
                "Validation MIME/PDF + SHA-256",
                "Contrôle application/pdf, %PDF-, %%EOF, taille <= 5 Mo, anti-scripts (/JavaScript) et calcule l'empreinte SHA-256.",
                "Bloque les uploads malveillants (415/413) et prouve l'intégrité binaire avant chaque téléchargement.",
            ),
            (
                "Presigned URLs HMAC & Blocage /storage/",
                "Chemin privé /storage/{company}/{user}/{doc}.pdf inaccessible publiquement (403) ; accès via ?sig= temporaire.",
                "Vérifie systématiquement (user_id, company_id, roles) avant tout flux binaire sans exposer les secrets S3.",
            ),
        ],
        accent=SKY,
        size=9.2,
        space_after=5.0,
    )

    add_fitted_image_card(
        s7,
        SLIDES_IMG / "s07_pdf_vault_cloudflare.png",
        6.18,
        1.48,
        6.70,
        4.50,
        "Capture live (/demo → Onglet 5) : Coffre PDF Sécurisé, 4 contrôles PDF ciblés et blocage direct /storage/ (403)",
        border_color=SKY,
    )

    add_direct_link_bar(
        s7,
        0.45,
        6.10,
        12.43,
        0.88,
        "Ouvrir le Coffre PDF Sécurisé (Codespaces)",
        f"{URL_CODESPACE}/demo",
        "Secours PC Local",
        f"{URL_LOCAL}/demo",
        "12 PDFs corporate réalistes prêts dans data/sample_pdfs/ (3 par société : Société E&E, Télécom A, Restaurant B, Cabinet Audit C)",
        accent=SKY,
    )

    # =========================================================================
    # SLIDE 8 — ⚡ TEST LIVE #1 (EN TEMPS RÉEL) : ISOLATION ZERO-TRUST 401/403
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s8,
        8,
        "07 · Démonstration en Temps Réel #1 / 2",
        "⚡ TEST LIVE #1 : Isolation Zero-Trust (401 / 403) & 10 Users / Entreprise",
        "Premier test exécuté EN DIRECT devant le jury (90 s) : preuve immédiate d'imperméabilité inter-locataires",
        accent=EMERALD,
        right_pill=("⚡ EXÉCUTÉ EN DIRECT · 90 s", EMERALD),
    )

    # Top-left: live protocol
    add_rect(s8, 0.45, 1.48, 5.55, 2.95, CARD_BG, border_color=EMERALD, border_pt=1.4)
    add_text(s8, 0.63, 1.56, 5.2, 0.28, "Protocole Live devant le Jury (M1 / M2 — 90 s)", size=11.4, color=EMERALD, bold=True)
    add_bullets(
        s8,
        0.63,
        1.88,
        5.18,
        2.48,
        [
            ("1. Connexion isolée", "Login salma.berrada@restaurant-b.ma (mdp 1234) → JWT signé portant strictement company_id = restaurant-b."),
            ("2. Annuaire cloisonné", "Onglet 4 : seuls les 10 utilisateurs @restaurant-b.ma (UUIDv5 uniques) s'affichent."),
            ("3. Attaque Cross-Tenant", "Cliquer « Tester Blocage Annuaire Cross-Tenant (403) » → appel GET /tenants/societe-ee/users."),
            ("4. Preuve 401 & 403", "Cliquer « Preuve Isolation Zero-Trust (401 & 403) » → 401 sans JWT + 403 Forbidden vers societe-ee."),
        ],
        size=9.7,
        accent=EMERALD,
        space_after=4.8,
    )

    # Bottom-left: utility & rationale
    add_rect(s8, 0.45, 4.54, 5.55, 1.44, CARD_DEEP, border_color=AMBER, border_pt=1.1)
    add_text(s8, 0.63, 4.61, 5.2, 0.24, "Utilité & Justification Technique (Zero-Trust + FORCE RLS)", size=9.8, color=AMBER, bold=True)
    add_tech_rationale_list(
        s8,
        0.63,
        4.87,
        5.18,
        1.05,
        [
            (
                "Vérification JWT serveur + RLS",
                "Garantit 0 fuite de données entre entreprises concurrentes sur une même plateforme SaaS.",
                "Retenu en 1er test live car il prouve en 90 s le cœur sécurité Cloud (NIST 800-207) sur un vrai appel HTTP.",
            ),
        ],
        accent=SKY,
        size=8.9,
        space_after=2.0,
    )

    add_fitted_image_card(
        s8,
        SLIDES_IMG / "s08_zerotrust_403_isolation.png",
        6.18,
        1.48,
        6.70,
        4.50,
        "Résultat attendu en direct : IMPERMÉABILITÉ PROUVÉE (HTTP 403 Forbidden) restaurant-b → societe-ee/users + 10 UUIDs",
        border_color=EMERALD,
    )

    add_direct_link_bar(
        s8,
        0.45,
        6.10,
        12.43,
        0.88,
        "LANCER TEST LIVE #1 (Codespaces HTTPS)",
        f"{URL_CODESPACE}/demo",
        "Secours PC Local",
        f"{URL_LOCAL}/demo",
        "Compte : salma.berrada@restaurant-b.ma / 1234 → Onglet 4 → « Tester Blocage (403) » & « Preuve Zero-Trust (401 & 403) »",
        accent=EMERALD,
    )

    # =========================================================================
    # SLIDE 9 — ⚡ TEST LIVE #2 (EN TEMPS RÉEL) : COFFRE PDF SÉCURISÉ
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s9,
        9,
        "08 · Démonstration en Temps Réel #2 / 2",
        "⚡ TEST LIVE #2 : Coffre PDF — Upload, 4 Tests, URL Signée & /storage/ 403",
        "Second et dernier test exécuté EN DIRECT devant le jury (2 min) : cycle complet de sécurité documentaire Cloud",
        accent=EMERALD,
        right_pill=("⚡ EXÉCUTÉ EN DIRECT · 2 min", EMERALD),
    )

    add_rect(s9, 0.45, 1.48, 5.55, 2.95, CARD_BG, border_color=EMERALD, border_pt=1.4)
    add_text(s9, 0.63, 1.56, 5.2, 0.28, "Protocole Live devant le Jury (M2 / M3 — 2 min)", size=11.4, color=EMERALD, bold=True)
    add_bullets(
        s9,
        0.63,
        1.88,
        5.18,
        2.48,
        [
            ("1. Upload PDF réel", "Compte sanae.benali@societe-ee.ma / 1234 → Onglet 5 → charger FAC-2026-2055_Societe_EE_Maintenance_HT.pdf."),
            ("2. Stockage & SHA-256", "Montrer le chemin /storage/societe-ee/{user_id}/{doc_id}.pdf et l'empreinte SHA-256 enregistrée."),
            ("3. 4 Tests PDF ciblés", "Cliquer « Exécuter les Tests PDF » (Intégrité, Structure/Anti-Scripts, Extraction, Conformité 09-08) → 4/4 PASS."),
            ("4. URL Signée & 403", "Télécharger PDF + Rapport via URL signée HMAC, puis cliquer « Tester Blocage /storage/... (403) »."),
        ],
        size=9.6,
        accent=EMERALD,
        space_after=4.6,
    )

    add_rect(s9, 0.45, 4.54, 5.55, 1.44, CARD_DEEP, border_color=AMBER, border_pt=1.1)
    add_text(s9, 0.63, 4.61, 5.2, 0.24, "Utilité & Justification Technique (Coffre S3 + URL Présignée HMAC)", size=9.8, color=AMBER, bold=True)
    add_tech_rationale_list(
        s9,
        0.63,
        4.87,
        5.18,
        1.05,
        [
            (
                "Upload vérifié + Presigned URL",
                "Sécurise de bout en bout fichiers et rapports liés au triplet (document_id, user_id, company_id).",
                "Retenu en 2e test live car il démontre concrètement stockage isolé, cryptographie SHA-256/HMAC et conformité 09-08.",
            ),
        ],
        accent=SKY,
        size=8.9,
        space_after=2.0,
    )

    add_fitted_image_card(
        s9,
        SLIDES_IMG / "s09_pdf_tests_option1.png",
        6.18,
        1.48,
        6.70,
        4.50,
        "Résultat attendu en direct : Rapport lié au triplet (doc, user, company), SHA-256, URL Signée & Blocage /storage/ (403)",
        border_color=EMERALD,
    )

    add_direct_link_bar(
        s9,
        0.45,
        6.10,
        12.43,
        0.88,
        "LANCER TEST LIVE #2 COFFRE PDF (Codespaces HTTPS)",
        f"{URL_CODESPACE}/demo",
        "Secours PC Local",
        f"{URL_LOCAL}/demo",
        "Compte : sanae.benali@societe-ee.ma / 1234 → Onglet 5 · PDF prêt : data/sample_pdfs/societe-ee/FAC-2026-2055_Societe_EE_Maintenance_HT.pdf",
        accent=EMERALD,
    )

    # =========================================================================
    # SLIDE 10 — 📸 TEST #3 (CAPTURE VÉRIFIÉE) : ONBOARDING DYNAMIQUE
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s10,
        10,
        "09 · Preuve Capturée #3 (Onboarding IaC)",
        "📸 TEST #3 (Capture) : Onboarding Cloud Dynamique d'un 4e Locataire",
        "Test pré-exécuté et vérifié par capture : provisionnement à chaud de Cabinet Audit C + 10 UUIDs isolés",
        accent=SKY,
        right_pill=("📸 CAPTURE VÉRIFIÉE · PRÉ-EXÉCUTÉ", SKY),
    )

    add_rect(s10, 0.45, 1.48, 5.20, 2.28, CARD_BG, border_color=SKY, border_pt=1.2)
    add_text(s10, 0.63, 1.56, 4.85, 0.26, "Preuves Observées sur Capture (Test Automatisé CL-5)", size=10.8, color=SKY, bold=True)
    add_bullets(
        s10,
        0.63,
        1.86,
        4.82,
        1.84,
        [
            ("Provisionnement à chaud", "Création de Cabinet Audit C (cc-audit-01) via POST /api/v1/tenants/onboard sans redémarrage."),
            ("10 nouveaux UUIDs isolés", "Comptes @cabinet-audit-c.ma (Anis Boudali → Kenza El Mansouri) + rôles RBAC générés en 1,2 s."),
            ("Ressources & Isolation", "Namespace tenant-cabinet-audit-c, 3 buckets S3, HCL OpenTofu et blocage 403 immédiat vers societe-ee."),
        ],
        size=9.4,
        accent=SKY,
        space_after=4.0,
    )

    add_rect(s10, 0.45, 3.88, 5.20, 2.10, CARD_DEEP, border_color=AMBER, border_pt=1.1)
    add_text(s10, 0.63, 3.96, 4.85, 0.24, "Utilité & Justification (Provisioning Déclaratif IaC)", size=10.0, color=AMBER, bold=True)
    add_tech_rationale_list(
        s10,
        0.63,
        4.23,
        4.82,
        1.70,
        [
            (
                "Module OpenTofu Paramétré",
                "Industrialise l'ajout de nouveaux clients SaaS en < 120 s (KPI Cahier des Charges) sans erreur humaine.",
                "Remplace le provisionnement manuel (Click-Ops) non reproductible et garantit quotas + pare-feu dès la seconde 0.",
            ),
            (
                "Génération auto des 10 profils",
                "Aligne simultanément Keycloak, PostgreSQL RLS et l'espace applicatif sur un même slug company_id.",
                "Supprime toute désynchronisation identité ↔ base de données lors de l'onboarding.",
            ),
        ],
        accent=SKY,
        size=8.8,
        space_after=3.8,
    )

    add_fitted_image_card(
        s10,
        SLIDES_IMG / "s10_onboarding_audit_c.png",
        5.82,
        1.48,
        7.06,
        4.50,
        "Capture vérifiée : Cabinet Audit C « ONBOARDÉ EN LIVE » (tenant-cabinet-audit-c) + 10 comptes UUID générés",
        border_color=SKY,
    )

    add_direct_link_bar(
        s10,
        0.45,
        6.10,
        12.43,
        0.88,
        "Vérification optionnelle (Test CL-5 sur /3d-cloud)",
        f"{URL_CODESPACE}/3d-cloud",
        "Portail Admin (/demo)",
        f"{URL_CODESPACE}/demo",
        "Pré-exécuté & vérifié en capture (également couvert par test_dynamic_onboarding_creates_ten_unique_isolated_users)",
        accent=SKY,
    )

    # =========================================================================
    # SLIDE 11 — 📸 TEST #4 (CAPTURE VÉRIFIÉE) : COLLABORATION SSE & RBAC
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s11,
        11,
        "10 · Preuve Capturée #4 (Collaboration SSE)",
        "📸 TEST #4 (Capture) : Collaboration Temps Réel SSE & Séparation RBAC",
        "Test pré-exécuté et capturé : diffusion instantanée de commentaires par entreprise et blocage RBAC HTTP 403",
        accent=VIOLET,
        right_pill=("📸 CAPTURE VÉRIFIÉE · PRÉ-EXÉCUTÉ", VIOLET),
    )

    add_rect(s11, 0.45, 1.48, 5.20, 2.28, CARD_BG, border_color=VIOLET, border_pt=1.2)
    add_text(s11, 0.63, 1.56, 4.85, 0.26, "Preuves Observées sur Capture (Société E&E)", size=10.8, color=VIOLET, bold=True)
    add_bullets(
        s11,
        0.63,
        1.86,
        4.82,
        1.84,
        [
            ("Flux SSE cloisonné", "Commentaire « @Karim vérifié en temps réel via SSE » posté par sanae.benali@societe-ee.ma et poussé sans F5."),
            ("Séparation RBAC prouvée", "Clic « ✓ Valider compta » par Sanae (tenant_user) → rejet explicite RBAC HTTP 403."),
            ("Étanchéité inter-entreprises", "Le bus Pub/Sub SSE filtre par tenant_id : 0 événement visible chez Télécom A ou Restaurant B."),
        ],
        size=9.4,
        accent=VIOLET,
        space_after=4.0,
    )

    add_rect(s11, 0.45, 3.88, 5.20, 2.10, CARD_DEEP, border_color=AMBER, border_pt=1.1)
    add_text(s11, 0.63, 3.96, 4.85, 0.24, "Utilité & Justification (SSE vs WebSocket / Polling)", size=10.0, color=AMBER, bold=True)
    add_tech_rationale_list(
        s11,
        0.63,
        4.23,
        4.82,
        1.70,
        [
            (
                "SSE (Server-Sent Events · HTTP)",
                "Pousse les notifications serveur → navigateur en temps réel sur un flux text/event-stream léger.",
                "Choisi face au Polling (surcharge réseau/CPU) et WebSocket (plus complexe derrière proxies HTTPS Codespaces/Traefik).",
            ),
            (
                "Contrôle RBAC côté serveur",
                "Garantit la séparation des tâches comptables (saisie vs validation DAF / conformité).",
                "Empêche tout contournement côté interface : la décision 403 est forcée par l'API Gateway sur le JWT.",
            ),
        ],
        accent=VIOLET,
        size=8.8,
        space_after=3.8,
    )

    add_fitted_image_card(
        s11,
        SLIDES_IMG / "s11_collab_sse_rbac_live.png",
        5.82,
        1.48,
        7.06,
        4.50,
        "Capture vérifiée (/demo Onglet 1) : Commentaire live SSE de Sanae + bannière rouge RBAC HTTP 403 (tenant_user bloqué)",
        border_color=VIOLET,
    )

    add_direct_link_bar(
        s11,
        0.45,
        6.10,
        12.43,
        0.88,
        "Vérification optionnelle (Canal SSE & RBAC sur /3d-cloud)",
        f"{URL_CODESPACE}/3d-cloud",
        "Portail Collaboratif (/demo)",
        f"{URL_CODESPACE}/demo",
        "Endpoint SSE : GET /api/v1/events/stream?token=<jwt> · Couvert par test_realtime_collaboration_sse_rbac_and_finops_autocontrol",
        accent=VIOLET,
    )

    # =========================================================================
    # SLIDE 12 — 📸 TEST #5 (CAPTURE VÉRIFIÉE) : COFFRE PDF OPTION 1 (3 RÔLES)
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s12,
        12,
        "11 · Preuve Capturée #5 (Coffre PDF Option 1)",
        "📸 TEST #5 (Capture) : Matrice d'Accès PDF Option 1 (200 vs 403)",
        "Test pré-exécuté (CL-4 · 5/5 PASS) : Propriétaire & Superviseur (200) vs Collègue & Autre Entreprise (403)",
        accent=VIOLET,
        right_pill=("📸 CAPTURE VÉRIFIÉE · 5/5 PASS", VIOLET),
    )

    add_rect(s12, 0.45, 1.48, 4.95, 2.38, CARD_BG, border_color=VIOLET, border_pt=1.2)
    add_text(s12, 0.63, 1.56, 4.6, 0.26, "Matrice Option 1 Prouvée (Test CL-4)", size=10.8, color=VIOLET, bold=True)
    add_bullets(
        s12,
        0.63,
        1.86,
        4.60,
        1.94,
        [
            ("Propriétaire (Sanae · E&E)", "Uploade, teste et télécharge ses propres PDF (HTTP 200)."),
            ("Superviseur (Karim · E&E)", "compliance_officer / finops_admin même société → audit & URL signée autorisés (HTTP 200)."),
            ("Collègue (Rachid · E&E)", "Autre tenant_user de la même société → PDF masqué & accès direct bloqué (HTTP 403)."),
            ("Autre société (Youssef · Télécom A)", "Imperméabilité cross-tenant totale sur PDF et rapports (HTTP 403)."),
        ],
        size=9.2,
        accent=VIOLET,
        space_after=3.5,
    )

    add_rect(s12, 0.45, 3.98, 4.95, 2.00, CARD_DEEP, border_color=AMBER, border_pt=1.1)
    add_text(s12, 0.63, 4.06, 4.6, 0.24, "Utilité & Justification (Règle Option 1)", size=9.8, color=AMBER, bold=True)
    add_tech_rationale_list(
        s12,
        0.63,
        4.32,
        4.60,
        1.60,
        [
            (
                "Modèle Option 1 (Propriétaire + Superviseurs)",
                "Protège les pièces sensibles (paie, contrats) entre collègues tout en permettant l'audit DAF/DPO.",
                "Supérieur au partage ouvert interne (fuite intra-entreprise) et au silo individuel pur (audit conformité impossible).",
            ),
        ],
        accent=VIOLET,
        size=8.8,
        space_after=2.5,
    )

    add_fitted_image_card(
        s12,
        SLIDES_IMG / "s12_option1_cl4_live.png",
        5.56,
        1.48,
        7.32,
        4.50,
        "Capture vérifiée (/3d-cloud · CL-4 5/5 PASS) : Superviseur Karim (200) vs Collègue Rachid (403) vs Télécom A (403)",
        border_color=VIOLET,
    )

    add_direct_link_bar(
        s12,
        0.45,
        6.10,
        12.43,
        0.88,
        "Vérification optionnelle (Test CL-4 sur /3d-cloud)",
        f"{URL_CODESPACE}/3d-cloud",
        "Coffre PDF (/demo → Onglet 5)",
        f"{URL_CODESPACE}/demo",
        "Couvert par test_option1_strict_isolation_owner_and_company_supervisor_only (assertions 200 / 403 sur PDF et rapports JSON)",
        accent=VIOLET,
    )

    # =========================================================================
    # SLIDE 13 — 📸 TEST #6 (CAPTURE VÉRIFIÉE) : FINOPS FOCUS & NOISY NEIGHBOR
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s13,
        13,
        "12 · Preuve Capturée #6 (FinOps Cloud)",
        "📸 TEST #6 (Capture) : FinOps FOCUS, Right-Sizing, S3 ILM & Noisy Neighbor",
        "Tests pré-exécutés et capturés : quotas OpenTofu abaissés, tiering S3 ILM actif et isolation de pic CPU",
        accent=AMBER,
        right_pill=("📸 CAPTURES VÉRIFIÉES · ADR-06", AMBER),
    )

    add_rect(s13, 0.45, 1.48, 4.65, 4.50, CARD_BG, border_color=AMBER, border_pt=1.2)
    add_text(s13, 0.61, 1.56, 4.35, 0.26, "Résultats Capturés + Choix FinOps", size=11.0, color=AMBER, bold=True)
    add_tech_rationale_list(
        s13,
        0.61,
        1.88,
        4.32,
        4.02,
        [
            (
                "FinOps FOCUS & OpenCost (ADR-06)",
                "Traduit cAdvisor + kube-state-metrics en coûts par cost_center (vCPU-h, GiB-h, Go-mois S3).",
                "Standard CNCF/FinOps ouvert évitant les SaaS FinOps payants ; rend les économies lisibles par un DAF.",
            ),
            (
                "Right-Sizing (P95 × 1.20) OpenTofu",
                "Ajuste E&E : 500m → 375m CPU, 512Mi → 398Mi RAM (-$3.18/mois, $12.25 vs $16 budget).",
                "Marge +20 % sur P95 élimine le gaspillage Idle sans provoquer d'OOMKill ; patch HCL traçable.",
            ),
            (
                "Tiering S3 ILM (-23,91 % à -32,67 %)",
                "Bascule automatiquement les objets froids vers tenant-*-cold via tags ML.",
                "Natif sur MinIO ILM (0 €) et directement transposable aux règles Lifecycle AWS S3 / GCS.",
            ),
            (
                "Anti-Noisy Neighbor (CFS + CloudEvent)",
                "Pic CPU détecté (clia.finops.anomaly.v1) ; voisins Télécom A & Resto B restent ISOLATED_STABLE (0 % latence).",
                "Couple détection PromQL (throttling CFS) et barrière dure ResourceQuota Kubernetes.",
            ),
        ],
        accent=AMBER,
        size=8.85,
        space_after=4.5,
    )

    add_fitted_image_card(
        s13,
        SLIDES_IMG / "s13_finops_live.png",
        5.26,
        1.48,
        3.76,
        4.50,
        "Onglet 2 : Right-Sizing 375m/398Mi + ILM -23,91 %",
        border_color=AMBER,
    )
    add_fitted_image_card(
        s13,
        SLIDES_IMG / "s13_noisy_neighbor_live.png",
        9.16,
        1.48,
        3.72,
        4.50,
        "Onglet 2 : Pic CPU → voisins ISOLATED_STABLE",
        border_color=SKY,
    )

    add_direct_link_bar(
        s13,
        0.45,
        6.10,
        12.43,
        0.88,
        "Vérification optionnelle (Tests CL-6 & CL-7 sur /3d-cloud)",
        f"{URL_CODESPACE}/3d-cloud",
        "Onglet 2 FinOps (/demo)",
        f"{URL_CODESPACE}/demo",
        "Dashboards Prometheus/Grafana CLIA 01–03 provisionnés dans observability/grafana/dashboards/ + règles PromQL finops-rules.yaml",
        accent=AMBER,
    )

    # =========================================================================
    # SLIDE 14 — 📸 TEST #7 (CAPTURE VÉRIFIÉE) : CHAOS 4/4, DLQ & /DRIFT
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s14,
        14,
        "13 · Preuve Capturée #7 (Résilience & SRE)",
        "📸 TEST #7 (Capture) : Chaos Engineering (4/4), RabbitMQ DLQ & /drift",
        "Preuves pré-exécutées : tolérance aux pannes (0,0 % perte de messages) et observabilité télémétrique continue",
        accent=EMERALD,
        right_pill=("📸 CAPTURES VÉRIFIÉES · 4/4 PASS", EMERALD),
    )

    add_rect(s14, 0.45, 1.48, 4.75, 4.50, CARD_BG, border_color=EMERALD, border_pt=1.2)
    add_text(s14, 0.61, 1.56, 4.45, 0.26, "Résultats Capturés + Choix SRE & Résilience", size=10.8, color=EMERALD, bold=True)
    add_tech_rationale_list(
        s14,
        0.61,
        1.88,
        4.42,
        4.02,
        [
            (
                "RabbitMQ AMQP + Quorum DLQ",
                "Découple S3 des workers ; en panne simulée (S3), 5/5 messages persistés en clia.dlq puis rejoués (0,0 % perte).",
                "Choisie face aux appels synchrones HTTP (perte en cas de crash) et Kafka (trop lourd en RAM pour 16 Go).",
            ),
            (
                "CloudEvents v1.0 (JSON Schema)",
                "Standardise l'enveloppe des événements (doc.uploaded, dl.hitl.review, finops.anomaly) validés strictement.",
                "Standard CNCF assurant l'interopérabilité entre services Python, MinIO et RabbitMQ.",
            ),
            (
                "Chaos Engineering (4 Scénarios PASS)",
                "Valide expérimentalement S1 Zero-Trust (24 ms), S2 Quarantaine (23 ms), S3 Panne Worker DLQ et S4 Noisy Neighbor.",
                "Prouve la résilience sous panne réelle au lieu de simples suppositions d'architecture.",
            ),
            (
                "Observabilité /drift (KS/PSI) & /healthz",
                "Surveille 6 métriques Cloud (statut STABLE) + sondes HTTP HEAD/GET pour disponibilité et auto-réparation.",
                "Détecte précocement les dérives de charge (+90 % injectable) sans licence APM payante.",
            ),
        ],
        accent=EMERALD,
        size=8.85,
        space_after=4.5,
    )

    add_fitted_image_card(
        s14,
        SLIDES_IMG / "s14_chaos_4_4.png",
        5.36,
        1.48,
        2.68,
        4.50,
        "Capture : Chaos 4/4 PASS (0 % perte DLQ)",
        border_color=EMERALD,
    )
    add_fitted_image_card(
        s14,
        SLIDES_IMG / "s14_drift_live.png",
        8.18,
        1.48,
        4.70,
        4.50,
        "Capture live (/drift) : 6 métriques Cloud (KS + PSI) — Statut STABLE",
        border_color=SKY,
    )

    add_direct_link_bar(
        s14,
        0.45,
        6.10,
        12.43,
        0.88,
        "Consulter Observabilité /drift (Codespaces)",
        f"{URL_CODESPACE}/drift",
        "Test CL-8 Chaos & Probes (/3d-cloud)",
        f"{URL_CODESPACE}/3d-cloud",
        "CLI : python tests/chaos/run_all_scenarios.py  |  Topologie RabbitMQ : infra/data/rabbitmq/definitions.json",
        accent=EMERALD,
    )

    # =========================================================================
    # SLIDE 15 — DEVSECOPS CI/CD (GITHUB ACTIONS, TRIVY SHA) & JIRA AGILE
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s15,
        15,
        "14 · DevSecOps CI/CD & Gouvernance",
        "Chaîne CI/CD GitHub Actions (Trivy SHA, 0 CVE) & Jira Agile (32/32)",
        "Automatisation qualité, sécurité Shift-Left et traçabilité complète sur les 3 Sprints de l'équipe M1–M4",
        accent=VIOLET,
        right_pill=("📸 5 JOBS VERTS · 32/32 DONE", VIOLET),
    )

    add_rect(s15, 0.45, 1.48, 4.75, 4.50, CARD_BG, border_color=VIOLET, border_pt=1.2)
    add_text(s15, 0.61, 1.56, 4.45, 0.26, "Techniques DevSecOps : Utilité & Choix", size=10.8, color=VIOLET, bold=True)
    add_tech_rationale_list(
        s15,
        0.61,
        1.88,
        4.42,
        4.02,
        [
            (
                "GitHub Actions (5 Jobs CI/CD)",
                "Exécute à chaque push : Ruff + 41 tests, OpenTofu validate, Trivy IaC, build Docker + smoke test + scan, Smart Commit.",
                "Gratuit et illimité sur dépôt public GitHub ; zéro serveur Jenkins à administrer ni RAM consommée en local.",
            ),
            (
                "Trivy + SHA Pinning (Supply Chain)",
                "Scanne IaC et image clia/api-gateway (bloquant sur HIGH/CRITICAL) avec action épinglée par commit SHA 40 car.",
                "Empêche l'exposition de CVE et protège le pipeline contre le détournement d'un tag d'action tiers.",
            ),
            (
                "Ruff & Suite TDD / E2E (41 / 41 PASS)",
                "Lint ultra-rapide + validation automatique des contrats CloudEvents, RLS, Kyverno, PDF Option 1 et Chaos.",
                "Sécurise chaque refonte sans régression avant déploiement sur Codespaces.",
            ),
            (
                "Jira Cloud Free & Audit IGOV",
                "Pilotage Scrum 3 semaines (32/32 Done) couplé à un rapport d'audit IGOV (RGPD / Loi 09-08 / Zero-Trust).",
                "Plan Free Forever (5/10 sièges) synchronisé aux PRs via règle obligatoire CLIA-<id>.",
            ),
        ],
        accent=VIOLET,
        size=8.85,
        space_after=4.5,
    )

    add_fitted_image_card(
        s15,
        ASSETS / "03-github-actions-ci-green.png",
        5.36,
        1.48,
        3.86,
        4.50,
        "Capture GitHub Actions : 5 jobs DevSecOps verts (0 CVE)",
        border_color=EMERALD,
    )
    add_fitted_image_card(
        s15,
        ASSETS / "04-jira-clia-32-done.png",
        9.36,
        1.48,
        3.52,
        4.50,
        "Capture Jira Cloud (CLIA) : 32 / 32 items Done",
        border_color=VIOLET,
    )

    add_direct_link_bar(
        s15,
        0.45,
        6.10,
        12.43,
        0.88,
        "Pipeline GitHub Actions CI/CD",
        URL_GH_ACTIONS,
        "Tableau Scrum Jira Cloud (CLIA)",
        URL_JIRA,
        f"Dépôt GitHub partagé (4 étudiants Collaborators) : {URL_GITHUB}  |  Audit IGOV : docs/RAPPORT_AUDIT_IGOV.md",
        accent=VIOLET,
    )

    # =========================================================================
    # SLIDE 16 — DERNIER SLIDE : LIMITES DU PROJET & AMÉLIORATIONS PROCHAINES (V2)
    # =========================================================================
    s16 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s16,
        16,
        "15 · Analyse Critique & Feuille de Route V2",
        "Limites Actuelles du Projet & Améliorations Prochaines (Trajectoire V2)",
        "Regard d'ingénieur objectif sur les contraintes du périmètre 0 € (3 semaines) et plan concret d'industrialisation",
        accent=ROSE,
        right_pill=("LIMITES V1 → FEUILLE DE ROUTE V2", ROSE),
    )

    # Structured 7-row table (Header + 6 concrete Cloud limitations & V2 improvements)
    tbl_shape = s16.shapes.add_table(7, 4, Inches(0.45), Inches(1.48), Inches(12.43), Inches(4.48))
    tbl = tbl_shape.table
    col_widths = [2.45, 3.60, 4.98, 1.40]
    for idx, cw in enumerate(col_widths):
        tbl.columns[idx].width = Inches(cw)

    headers = [
        "Domaine & Limite Actuelle (V1)",
        "Impact / Contrainte Observée",
        "Amélioration Prochaine Prévue (Feuille de Route V2)",
        "Priorité / Gain",
    ]
    rows = [
        (
            "1. Cluster mono-hôte k3d\n(Local 16 Go RAM)",
            "Pas de haute disponibilité matérielle (SPOF sur la machine hôte) ni de tolérance à la perte d'une zone (AZ).",
            "Migrer les mêmes modules OpenTofu/Helm vers Oracle Cloud OKE Always Free (4 OCPU ARM / 24 Go) ou cluster multi-AZ actif-actif.",
            "P1 · HA\nMulti-AZ",
        ),
        (
            "2. Mode Démo Codespaces\n(État mémoire & veille 240 m)",
            "Redémarrage réinitialise les uploads/clients dynamiques ; mise en veille après 240 min d'inactivité (60 h/mois).",
            "Connecter l'API Gateway à PostgreSQL 16 managé persistant (Neon/Supabase) + MinIO/Cloudflare R2 + déploiement K8s Always-On.",
            "P1 · 100 %\nPersistant",
        ),
        (
            "3. JWT symétrique HS256\n(Serveur léger hors k3d)",
            "En mode démo autonome, la signature JWT utilise un secret HS256 local au lieu de la vérification JWKS asymétrique Keycloak.",
            "Activer la validation asymétrique RS256 temps réel sur l'endpoint JWKS Keycloak + rotation de clés + mTLS inter-pods (Cilium/Istio).",
            "P1 · Zero-\nTrust++",
        ),
        (
            "4. Chiffrement SSE-S3 &\nSecrets par variables env",
            "Absence de HSM matériel dédié ou de gestionnaire centralisé avec rotation automatique des secrets.",
            "Intégrer OpenBao / HashiCorp Vault + External Secrets Operator et chiffrement par clé dédiée par locataire (BYOK / KMS).",
            "P2 · Audit\nRGPD/09-08",
        ),
        (
            "5. Scaling statique\n(replicas=1, déploiement CLI)",
            "Capacité fixe ne s'adaptant pas automatiquement aux pics réels de files RabbitMQ ou de requêtes HTTP.",
            "Ajouter HPA + KEDA (autoscaling piloté par profondeur de files AMQP) et déployer en GitOps continu via ArgoCD.",
            "P2 · Élasticité\nGitOps",
        ),
        (
            "6. Observabilité métriques\nseules & 0 facturation réelle",
            "Pas de corrélation de traces distribuées inter-services ni de facturation commerciale réelle (Stripe/factures PDF).",
            "Ajouter OpenTelemetry (traces Grafana Tempo + logs Loki), réplication DR R2 planifiée (CronJob) et moteur de facturation FOCUS.",
            "P3 · FinOps\n& SRE Pro",
        ),
    ]

    for c, htxt in enumerate(headers):
        cell = tbl.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(28, 22, 46)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.08)
        cell.margin_right = Inches(0.08)
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if c == 3 else PP_ALIGN.LEFT
        r = p.add_run()
        r.text = htxt
        r.font.name = FONT_NAME
        r.font.size = Pt(9.2)
        r.font.bold = True
        r.font.color.rgb = ROSE if c == 0 else (EMERALD if c == 2 else (AMBER if c == 3 else SKY))

    for r_idx, row_vals in enumerate(rows, start=1):
        bg_c = CARD_BG if r_idx % 2 == 1 else CARD_ALT
        for c, val in enumerate(row_vals):
            cell = tbl.cell(r_idx, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_c
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c == 3 else PP_ALIGN.LEFT
            p.line_spacing = 1.08
            run = p.add_run()
            run.text = val
            run.font.name = FONT_NAME
            run.font.size = Pt(8.55)
            run.font.bold = c in (0, 3)
            if c == 0:
                run.font.color.rgb = TEXT_MAIN
            elif c == 1:
                run.font.color.rgb = TEXT_MUTED
            elif c == 2:
                run.font.color.rgb = TEXT_BODY
            else:
                run.font.color.rgb = ROSE if "P1" in val else (AMBER if "P2" in val else SKY)

    add_direct_link_bar(
        s16,
        0.45,
        6.10,
        12.43,
        0.88,
        "Portail Live Cloud (2 Tests Directs)",
        f"{URL_CODESPACE}/demo",
        "Studio 3D Cloud (8/8 PASS)",
        f"{URL_CODESPACE}/3d-cloud",
        f"Bilan V1 : 0,00 € · 41/41 TDD · 4/4 Chaos · 5 Jobs CI Verts · Merci pour votre attention — Place aux questions ! ({URL_GITHUB})",
        accent=EMERALD,
    )

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    assert len(prs.slides) == 16, f"Attendu 16 slides, obtenu {len(prs.slides)}"
    return OUT_PPTX


if __name__ == "__main__":
    out = build_presentation()
    print(f"[OK] Presentation 16 slides generee : {out} ({out.stat().st_size:,} octets)")
