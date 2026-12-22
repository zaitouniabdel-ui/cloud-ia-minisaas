"""Genere la presentation PowerPoint Cloud Computing (16 slides) du projet CLIA Mini-SaaS.

Caracteristiques :
- 16 slides widescreen 16:9 focalisees 100 % sur le Cloud Computing
- Liens directs cliquables sur chaque slide de test (GitHub Codespaces + secours Cloudflare Tunnel + GitHub/Jira)
- Captures d'ecran authentiques haute resolution integrees sur chaque slide (zero chevauchement)
- Inclut les 7 tests en temps reel dont 2 scenarios complets de travail collaboratif multi-etudiants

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

# URLs live verifiees (0 EUR, sans carte bancaire)
URL_CODESPACE = "https://literate-barnacle-r7g56j749g492pwg5-8000.app.github.dev"
URL_CLOUDFLARE = "https://careers-lists-situation-rights.trycloudflare.com"
URL_GITHUB = "https://github.com/zaitouniabdel-ui/cloud-ia-minisaas"
URL_GH_ACTIONS = f"{URL_GITHUB}/actions"
URL_JIRA = "https://abdelilah-zaitouni.atlassian.net/jira/software/projects/CLIA/boards/1"
URL_CS_IDE = "https://literate-barnacle-r7g56j749g492pwg5.github.dev/"

# Palette Executive Cloud-Native Dark Theme
BG_DARK = RGBColor(11, 17, 32)       # #0B1120
CARD_BG = RGBColor(17, 28, 51)       # #111C33
CARD_ALT = RGBColor(22, 34, 61)      # #16223D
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
    size: float = 11.2,
    accent: RGBColor = SKY,
    space_after: float = 5.0,
) -> None:
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.15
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


def add_header_and_footer(
    slide,
    slide_num: int,
    section_tag: str,
    title: str,
    subtitle: str,
    accent: RGBColor = SKY,
) -> None:
    set_slide_bg(slide)
    # Top slim accent stripe
    add_rect(slide, 0.0, 0.0, 13.333, 0.07, accent, rounded=False)

    # Section pill badge
    pill_w = min(4.3, max(1.8, len(section_tag) * 0.095 + 0.45))
    badge = add_rect(slide, 0.45, 0.22, pill_w, 0.30, CARD_ALT, border_color=accent, border_pt=1.0)
    tf = badge.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = section_tag.upper()
    r.font.name = FONT_NAME
    r.font.size = Pt(8.8)
    r.font.bold = True
    r.font.color.rgb = accent

    # Title + subtitle
    add_text(slide, 0.45, 0.56, 12.4, 0.46, title, size=21.5, color=TEXT_MAIN, bold=True)
    add_text(slide, 0.45, 1.00, 12.4, 0.32, subtitle, size=11.0, color=TEXT_MUTED)

    # Subtle divider
    add_rect(slide, 0.45, 1.35, 12.43, 0.015, BORDER_SUB, rounded=False)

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
        size=8.8,
        color=TEXT_MUTED,
    )
    add_text(
        slide,
        7.2,
        7.17,
        4.6,
        0.26,
        "Portail Live : github.dev/codespaces · trycloudflare.com",
        size=8.8,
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
        size=9.5,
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
    cap_h = 0.28 if caption else 0.0
    pad = 0.10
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
            x + 0.10,
            y + h - cap_h - 0.02,
            w - 0.20,
            cap_h,
            caption,
            size=8.6,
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
    r0.font.size = Pt(9.3)
    r0.font.bold = True
    r0.font.color.rgb = accent

    r1 = p1.add_run()
    r1.text = primary_url
    r1.font.name = "Consolas"
    r1.font.size = Pt(8.8)
    r1.font.bold = True
    r1.font.color.rgb = LINK_BLUE
    r1.hyperlink.address = primary_url

    if secondary_label and secondary_url:
        p2 = tf.add_paragraph()
        p2.space_after = Pt(2)
        r2a = p2.add_run()
        r2a.text = f"⚡ {secondary_label} : "
        r2a.font.name = FONT_NAME
        r2a.font.size = Pt(8.8)
        r2a.font.bold = True
        r2a.font.color.rgb = AMBER

        r2b = p2.add_run()
        r2b.text = secondary_url
        r2b.font.name = "Consolas"
        r2b.font.size = Pt(8.4)
        r2b.font.color.rgb = TEXT_BODY
        r2b.hyperlink.address = secondary_url

    if meta_note:
        p3 = tf.add_paragraph()
        r3 = p3.add_run()
        r3.text = meta_note
        r3.font.name = FONT_NAME
        r3.font.size = Pt(8.6)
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
    add_text(slide, x + 0.08, y + 0.07, w - 0.16, 0.36, value, size=16.0, color=accent, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, x + 0.06, y + 0.43, w - 0.12, h - 0.47, label, size=8.6, color=TEXT_BODY, align=PP_ALIGN.CENTER)


def build_presentation() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1 — PAGE DE TITRE (HERO CLOUD COMPUTING)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1)
    add_rect(s1, 0.0, 0.0, 13.333, 0.10, SKY, rounded=False)

    # Left hero zone
    badge = add_rect(s1, 0.55, 0.45, 4.45, 0.36, CARD_ALT, border_color=SKY, border_pt=1.2)
    badge.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = badge.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "MODULE CLOUD COMPUTING (S3) · SOUTENANCE LIVE"
    r.font.name = FONT_NAME
    r.font.size = Pt(9.2)
    r.font.bold = True
    r.font.color.rgb = SKY

    add_text(s1, 0.55, 0.94, 6.1, 1.48, "CLIA Mini-SaaS\nArchitecture Cloud-Native\nMulti-Locataires", size=27.5, color=TEXT_MAIN, bold=True)
    add_text(
        s1,
        0.55,
        2.50,
        6.1,
        0.92,
        "Isolation Zero-Trust 4 couches · OpenTofu & Kyverno · Stockage S3 & Coffre PDF sécurisé · Collaboration Temps Réel SSE · FinOps Cloud · Chaos Engineering 4/4",
        size=11.6,
        color=TEXT_BODY,
    )

    # KPI pills row
    add_kpi_chip(s1, 0.55, 3.62, 1.42, 0.86, "0,00 €", "Budget Cloud\n(0 CB · OSS)", EMERALD)
    add_kpi_chip(s1, 2.09, 3.62, 1.42, 0.86, "≤ 3,5 Go", "Helm 6 Charts\nsur k3d 3 nœuds", SKY)
    add_kpi_chip(s1, 3.63, 3.62, 1.42, 0.86, "30 + 5", "Utilisateurs\nisolés (UUID)", VIOLET)
    add_kpi_chip(s1, 5.17, 3.62, 1.42, 0.86, "41 / 41", "Tests PASS &\n4/4 Chaos", AMBER)

    # Team card
    add_rect(s1, 0.55, 4.68, 6.04, 1.15, CARD_BG, border_color=BORDER_SUB, border_pt=1.1)
    add_text(s1, 0.72, 4.76, 5.7, 0.28, "ÉQUIPE PROJET (4 ÉTUDIANTS · ACCÈS LIVE PARTAGÉ)", size=9.5, color=SKY, bold=True)
    add_text(
        s1,
        0.72,
        5.04,
        5.7,
        0.72,
        "M1 : Abdelilah Zaitouni (zaitouniabdel@gmail.com) · M2 : aissati689@gmail.com\nM3 : Abdelaziz Afrakla (afraklaabdelaziz@gmail.com) · M4 : Nouhaila Salami (nouhaila.salami99@gmail.com)",
        size=9.4,
        color=TEXT_BODY,
    )

    # Direct live links bar
    add_direct_link_bar(
        s1,
        0.55,
        6.00,
        6.04,
        0.95,
        "Cloud Codespaces",
        f"{URL_CODESPACE}/demo",
        "Secours Cloudflare PC",
        f"{URL_CLOUDFLARE}/demo",
        "Dépôt GitHub Public : zaitouniabdel-ui/cloud-ia-minisaas (mdp démo : 1234)",
        accent=EMERALD,
    )

    # Right hero capture + live tests highlights card
    add_fitted_image_card(
        s1,
        ASSETS / "01-workflow-3d-panorama.png",
        6.82,
        0.48,
        6.06,
        4.05,
        "Capture live (/3d) : Architecture Cloud-Native k3d · Helm · OpenTofu · Kyverno · RLS · S3 · RabbitMQ",
        border_color=SKY,
        caption_color=TEXT_BODY,
    )
    add_rect(s1, 6.82, 4.68, 6.06, 2.27, CARD_BG, border_color=EMERALD, border_pt=1.2)
    add_text(s1, 7.00, 4.78, 5.7, 0.28, "AU PROGRAMME — 7 TESTS CLOUD EN TEMPS RÉEL (DONT 2 COLLABORATIFS)", size=9.4, color=EMERALD, bold=True)
    add_bullets(
        s1,
        7.00,
        5.08,
        5.7,
        1.78,
        [
            ("Tests #1–#3 (Sécurité & IaC)", "Isolation 401/403, Coffre PDF (SHA-256, URL signée, /storage/ 403), Onboarding 4e client."),
            ("Tests #4–#5 (Collaboratif Live)", "SSE 2 postes simultanés + RBAC 403/200 · Coffre PDF Option 1 à 3 rôles en direct."),
            ("Tests #6–#7 (FinOps & Résilience)", "Quotas OpenTofu, S3 ILM, Noisy Neighbor, Chaos 4/4 (0 % perte DLQ) & /drift."),
        ],
        size=9.5,
        accent=EMERALD,
        space_after=4.0,
    )

    add_text(s1, 11.95, 7.17, 0.95, 0.26, "01 / 16", size=9.5, color=SKY, bold=True, align=PP_ALIGN.RIGHT)

    # =========================================================================
    # SLIDE 2 — PROBLÉMATIQUE & STRATÉGIE CLOUD-NATIVE (BRIDGE-SILO)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s2,
        2,
        "01 · Stratégie & Concepts Cloud",
        "Du Lift-and-Shift au Modèle Cloud-Native Bridge-Silo",
        "Pourquoi refactoriser une plateforme collaborative en Mini-SaaS multi-locataires portable à coût financier nul (0,00 €)",
        accent=SKY,
    )

    add_rect(s2, 0.45, 1.52, 5.25, 4.45, CARD_BG, border_color=BORDER_SUB)
    add_text(s2, 0.65, 1.65, 4.9, 0.30, "Limites du Lift-and-Shift vs Réponse CLIA", size=12.5, color=SKY, bold=True)
    add_bullets(
        s2,
        0.65,
        2.02,
        4.85,
        3.85,
        [
            ("Problème Lift-and-Shift", "Monolithe sur VM, disque POSIX local couplé, 0 cloisonnement inter-clients et vulnérabilité Noisy Neighbor."),
            ("Stratégie Replatform + Refactor", "Séparation stricte Control Plane mutualisé / Data Plane isolé par entreprise (modèle Bridge-Silo)."),
            ("Modèles IaaS/CaaS/PaaS/SaaS", "Docker/WSL2 (IaaS) → k3d/k3s CNCF (CaaS) → PostgreSQL, MinIO, RabbitMQ, Keycloak (PaaS) → Portail CLIA (SaaS)."),
            ("Local-First, Cloud-Portable", "100 % APIs ouvertes (Kubernetes, S3, OIDC, AMQP, PromQL) : portable sans réécriture vers Oracle Always Free ou Cloudflare R2."),
            ("Défense en Profondeur", "4 barrières indépendantes : NetworkPolicy L3/L4, Kyverno admission, JWT OIDC Keycloak et PostgreSQL FORCE RLS."),
        ],
        size=10.8,
        accent=SKY,
        space_after=6.5,
    )

    add_fitted_image_card(
        s2,
        SLIDES_IMG / "s02_cloud_layers.png",
        5.90,
        1.52,
        6.98,
        4.45,
        "Architecture Cloud 4 couches (Bridge-Silo) : isolation systématique du réseau jusqu'aux données S3 & SQL",
        border_color=SKY,
    )

    add_direct_link_bar(
        s2,
        0.45,
        6.10,
        12.43,
        0.88,
        "Explorer les 4 couches en 3D (Codespaces)",
        f"{URL_CODESPACE}/3d",
        "Secours Cloudflare PC",
        f"{URL_CLOUDFLARE}/3d",
        "Dépôt IaC complet : github.com/zaitouniabdel-ui/cloud-ia-minisaas (OpenTofu + Helm + Kyverno)",
        accent=SKY,
    )

    # =========================================================================
    # SLIDE 3 — ARCHITECTURE KUBERNETES K3D, HELM 6 CHARTS & BUDGET RAM
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s3,
        3,
        "02 · Orchestration CaaS",
        "Cluster Kubernetes k3d (3 Nœuds), Helm 6 Charts & Budget RAM",
        "Déploiement Kubernetes certifié CNCF maîtrisé sous 3,50 Go de limites Helm (sur une enveloppe globale de 12 Go)",
        accent=SKY,
    )

    add_rect(s3, 0.45, 1.52, 5.20, 4.45, CARD_BG, border_color=BORDER_SUB)
    add_text(s3, 0.65, 1.65, 4.85, 0.30, "Topologie Kubernetes & Maîtrise des Ressources", size=12.5, color=SKY, bold=True)
    add_bullets(
        s3,
        0.65,
        2.00,
        4.80,
        3.90,
        [
            ("Cluster k3d multi-nœuds", "1 nœud server + 2 agents workers (k3s v1.31.4 CNCF), ingress & DNS internes configurés dans infra/k3d/cluster-config.yaml."),
            ("6 Charts Helm durcis", "Keycloak, PostgreSQL 16, MinIO S3, RabbitMQ quorum, Prometheus/Grafana et API Gateway — zéro tag :latest."),
            ("Empreinte RAM mesurée", "1,81 GiB requests / 3,50 GiB limits pour tout le socle Helm (valide les tests automatisés de budget <= 5 GiB)."),
            ("Serveur autonome léger", "En mode démonstration live (Codespaces / PC), le runtime complet consomme seulement 196 Mo de RAM après préchauffage."),
            ("Conteneurs Zero-Trust", "runAsNonRoot: true, readOnlyRootFilesystem: true, pods FileBrowser calibrés à 64 Mi par locataire."),
        ],
        size=10.6,
        accent=SKY,
        space_after=6.0,
    )

    add_fitted_image_card(
        s3,
        ASSETS / "01-workflow-3d-panorama.png",
        5.85,
        1.52,
        7.03,
        4.45,
        "Capture live (/3d) : Topologie 3D des 6 charts Helm (< 3,5 Go) et vérification des flux inter-services",
        border_color=SKY,
    )

    add_direct_link_bar(
        s3,
        0.45,
        6.10,
        12.43,
        0.88,
        "Test Direct Studio 3D Architecture (Codespaces)",
        f"{URL_CODESPACE}/3d",
        "Secours Cloudflare PC",
        f"{URL_CLOUDFLARE}/3d",
        "CLI local : k3d cluster create --config infra/k3d/cluster-config.yaml && bash infra/helm/install-platform.sh",
        accent=SKY,
    )

    # =========================================================================
    # SLIDE 4 — INFRASTRUCTURE AS CODE (OPENTOFU) & POLICY-AS-CODE (KYVERNO)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s4,
        4,
        "03 · IaC & Policy-as-Code",
        "Provisioning Déclaratif OpenTofu & Garde-Fous Kyverno Enforce",
        "Chaque locataire est provisionné par code versionné et protégé dès l'admission Kubernetes",
        accent=AMBER,
    )

    add_rect(s4, 0.45, 1.52, 5.45, 4.45, CARD_BG, border_color=BORDER_SUB)
    add_text(s4, 0.65, 1.65, 5.1, 0.30, "Module OpenTofu Tenant + 3 ClusterPolicies Kyverno", size=12.5, color=AMBER, bold=True)
    add_bullets(
        s4,
        0.65,
        2.02,
        5.05,
        3.85,
        [
            ("Module OpenTofu réutilisable", "Crée atomiquement kubernetes_namespace, ResourceQuota, LimitRange et NetworkPolicy Default-Deny par entreprise."),
            ("Étiquetage FinOps obligatoire", "Labels finops.cloud/tenant et finops.cloud/cost-center imposés sur chaque objet pour l'imputation des coûts."),
            ("Sécurité ServiceAccount", "automount_service_account_token = false systématique pour supprimer l'escalade de privilèges Kubernetes."),
            ("Kyverno (validationFailureAction: Enforce)", "3 ClusterPolicies actives bloquent tout pod :latest, root (USER 0) ou sans labels FinOps avant déploiement."),
            ("Isolation SQL générée", "Couplage direct avec SET LOCAL app.current_tenant sous PostgreSQL 16 FORCE ROW LEVEL SECURITY."),
        ],
        size=10.6,
        accent=AMBER,
        space_after=6.0,
    )

    add_fitted_image_card(
        s4,
        SLIDES_IMG / "s04_opentofu_rls.png",
        6.10,
        1.52,
        6.78,
        4.45,
        "Capture live (Onglet 3) : Bloc HCL OpenTofu généré en direct (cpu_request=375m, ram_request=398Mi) + SQL FORCE RLS",
        border_color=AMBER,
    )

    add_direct_link_bar(
        s4,
        0.45,
        6.10,
        12.43,
        0.88,
        "Inspecter HCL OpenTofu & RLS en live (Codespaces)",
        f"{URL_CODESPACE}/demo",
        "Secours Cloudflare PC",
        f"{URL_CLOUDFLARE}/demo",
        "Navigation : Connexion (1234) → Onglet « 3. Audit Chaos (4/4), Provisioning OpenTofu & Isolation RLS »",
        accent=AMBER,
    )

    # =========================================================================
    # SLIDE 5 — MULTI-TENANCY STRICT : 10 UTILISATEURS / ENTREPRISE & 4 ÉTUDIANTS
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s5,
        5,
        "04 · Multi-Tenancy & IAM Zero-Trust",
        "Cloisonnement Multi-Locataires : 10 Utilisateurs / Entreprise & RBAC",
        "Authentification obligatoire JWT signé, identifiants UUIDv5 uniques et imperméabilité totale entre organisations",
        accent=VIOLET,
    )

    add_rect(s5, 0.45, 1.52, 5.20, 4.45, CARD_BG, border_color=BORDER_SUB)
    add_text(s5, 0.65, 1.65, 4.85, 0.30, "Architecture Identité & Isolation des Données", size=12.5, color=VIOLET, bold=True)
    add_bullets(
        s5,
        0.65,
        2.02,
        4.80,
        3.85,
        [
            ("30 comptes entreprises + 5 Admins", "10 utilisateurs distincts par société (Société E&E, Opérateur Télécom A, Restaurant B) + 4 comptes étudiants M1–M4."),
            ("Unicité garantie (UUIDv5)", "Format prenom.nom@entreprise.ma sans doublon inter-entreprises ; mot de passe démo haché PBKDF2-HMAC-SHA256 (1234)."),
            ("JWT Keycloak & Claims signés", "tenant_id, company_id, user_id et roles extraits exclusivement du jeton signé (jamais du corps HTTP client)."),
            ("PostgreSQL 16 FORCE RLS", "ENABLE + FORCE ROW LEVEL SECURITY sur users, documents, pdf_documents et pdf_test_reports : 0 ligne croisée."),
            ("Portail strictement protégé", "Aucun jeton préchargé avant POST /api/v1/auth/login ; nettoyage complet du DOM à la déconnexion."),
        ],
        size=10.6,
        accent=VIOLET,
        space_after=6.0,
    )

    add_fitted_image_card(
        s5,
        SLIDES_IMG / "s05_login_codespaces.png",
        5.85,
        1.52,
        7.03,
        4.45,
        "Capture live sur GitHub Codespaces (/demo) : Écran Login Zero-Trust, 3 entreprises · 30 utilisateurs & Équipe CLIA (5)",
        border_color=VIOLET,
    )

    add_direct_link_bar(
        s5,
        0.45,
        6.10,
        12.43,
        0.88,
        "Ouvrir l'Annuaire & Login Zero-Trust (Codespaces)",
        f"{URL_CODESPACE}/demo",
        "Secours Cloudflare PC",
        f"{URL_CLOUDFLARE}/demo",
        "Comptes équipe (mdp 1234) : zaitouniabdel@gmail.com · aissati689@gmail.com · afraklaabdelaziz@gmail.com · nouhaila.salami99@gmail.com",
        accent=VIOLET,
    )

    # =========================================================================
    # SLIDE 6 — DOUBLE HÉBERGEMENT CLOUD LIVE (CODESPACES + CLOUDFLARE TUNNEL)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s6,
        6,
        "05 · Déploiement Cloud Hybride Live",
        "Double Serveur Public 0 € Sans Carte Bancaire : Codespaces + Cloudflare",
        "Haute disponibilité réelle pour la soutenance (20 min sans veille) avec redondance Cloud + Machine locale + Wi-Fi LAN",
        accent=EMERALD,
    )

    add_rect(s6, 0.45, 1.52, 4.95, 4.45, CARD_BG, border_color=BORDER_SUB)
    add_text(s6, 0.65, 1.65, 4.6, 0.30, "Pourquoi cette Architecture Double Serveur ?", size=12.5, color=EMERALD, bold=True)
    add_bullets(
        s6,
        0.65,
        2.02,
        4.55,
        3.85,
        [
            ("Retour d'expérience Cloud réel", "Hugging Face Spaces (quota CPU Basic = 0 / HTTP 403) et Render Free (vérification CB) ont motivé une architecture plus fiable."),
            ("Serveur #1 — GitHub Codespaces", "Conteneur Cloud 2 vCPU / 8 Go RAM (Europe West), 60 h/mois gratuites, port 8000 Public HTTPS + démarrage auto postStartCommand."),
            ("Serveur #2 — PC + Cloudflare Tunnel", "Serveur local 0.0.0.0:8000 + cloudflared HTTP/2 (POP mad05) : 0 veille, 0 bridage, accès direct 4G/5G sans écran intermédiaire."),
            ("Secours #3 — Réseau Wi-Fi LAN", "http://192.168.100.40:8000 accessible instantanément même sans Internet (plan B zéro effet démo)."),
            ("Accès collaboratif GitHub", "Les 4 étudiants sont membres/collaborateurs du dépôt public zaitouniabdel-ui/cloud-ia-minisaas."),
        ],
        size=10.4,
        accent=EMERALD,
        space_after=5.5,
    )

    add_fitted_image_card(
        s6,
        SLIDES_IMG / "s06_dual_hosting.png",
        5.60,
        1.52,
        7.28,
        4.45,
        "Topologie de double hébergement live vérifiée : GitHub Codespaces (Cloud) + PC Serveur Cloudflare HTTPS + LAN Wi-Fi",
        border_color=EMERALD,
    )

    add_direct_link_bar(
        s6,
        0.45,
        6.10,
        12.43,
        0.88,
        "Serveur #1 Cloud Codespaces",
        f"{URL_CODESPACE}/demo",
        "Serveur #2 PC Cloudflare HTTPS",
        f"{URL_CLOUDFLARE}/demo",
        f"IDE Codespace : {URL_CS_IDE}  |  Lancement PC local : .\\scripts\\start_local_server.ps1 -CloudflareTunnel",
        accent=EMERALD,
    )

    # =========================================================================
    # SLIDE 7 — STOCKAGE OBJET S3 SÉCURISÉ & COFFRE PDF ISOLÉ
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s7,
        7,
        "06 · Stockage Objet S3 & Coffre PDF",
        "Stockage Cloud Cloisonné (MinIO S3 / R2) & Coffre PDF Sécurisé",
        "Architecture de stockage objet par locataire avec empreinte SHA-256, URLs signées HMAC et contrôle d'accès Option 1",
        accent=SKY,
    )

    add_rect(s7, 0.45, 1.52, 5.15, 4.45, CARD_BG, border_color=BORDER_SUB)
    add_text(s7, 0.65, 1.65, 4.8, 0.30, "Sécurité de Bout en Bout des Fichiers PDF", size=12.5, color=SKY, bold=True)
    add_bullets(
        s7,
        0.65,
        2.02,
        4.75,
        3.85,
        [
            ("Buckets S3 par locataire", "MinIO S3 cloisonné (-hot, -cold, -quarantine) avec politique ILM automatique + script de réplication DR vers Cloudflare R2 (0 $ egress)."),
            ("Validation stricte à l'Upload", "Vérification MIME application/pdf, en-tête %PDF-, marqueur %%EOF, taille max 5 Mo et scan anti-scripts (/JavaScript, /Launch)."),
            ("Chemin privé & Empreinte SHA-256", "Stockage isolé /storage/{company_id}/{user_id}/{document_id}.pdf avec blocage HTTP 403 sur tout accès direct public."),
            ("Téléchargement signé (HMAC)", "Génération d'URLs présignées à durée de vie limitée (5 min) vérifiant le couple (user_id, company_id) avant tout flux."),
            ("Règle Option 1 + Rapports liés", "Accès réservé au propriétaire et aux superviseurs (compliance_officer / finops_admin) de la même entreprise ; rapports liés au triplet (doc, user, company)."),
        ],
        size=10.4,
        accent=SKY,
        space_after=5.5,
    )

    add_fitted_image_card(
        s7,
        SLIDES_IMG / "s07_pdf_vault_cloudflare.png",
        5.80,
        1.52,
        7.08,
        4.45,
        "Capture live sur Cloudflare HTTPS (/demo → Onglet 5) : Coffre PDF Sécurisé connecté en tant que zaitouniabdel@gmail.com",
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
        "Secours Cloudflare PC",
        f"{URL_CLOUDFLARE}/demo",
        "12 PDFs corporate prêts dans data/sample_pdfs/ (3 par entreprise) pour les uploads et tests en direct",
        accent=SKY,
    )

    # =========================================================================
    # SLIDE 8 — TEST LIVE #1 : ISOLATION ZERO-TRUST (401/403) & MULTI-TENANT
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s8,
        8,
        "07 · Test Temps Réel #1 (M1 + M2)",
        "TEST LIVE #1 : Isolation Zero-Trust (401 / 403) & Annuaire 10 Users",
        "Démonstration en direct devant le jury de l'imperméabilité stricte entre entreprises (JWT + RBAC + RLS)",
        accent=EMERALD,
    )

    add_rect(s8, 0.45, 1.52, 5.45, 4.45, CARD_BG, border_color=EMERALD, border_pt=1.2)
    add_text(s8, 0.65, 1.65, 5.1, 0.30, "Protocole d'Exécution Live (90 secondes)", size=12.5, color=EMERALD, bold=True)
    add_bullets(
        s8,
        0.65,
        2.02,
        5.05,
        3.85,
        [
            ("Étape 1 — Connexion isolée", "Se connecter avec salma.berrada@restaurant-b.ma (mdp 1234) : le jeton JWT porte strictement company_id = restaurant-b."),
            ("Étape 2 — Annuaire cloisonné", "Ouvrir l'Onglet 4 : seuls les 10 utilisateurs @restaurant-b.ma (avec UUID uniques) sont visibles."),
            ("Étape 3 — Attaque Cross-Tenant", "Cliquer sur « Tester Blocage Annuaire Cross-Tenant (403) » → appel vers GET /api/v1/tenants/societe-ee/users."),
            ("Étape 4 — Preuve 401 & 403", "Cliquer sur « Preuve Isolation Zero-Trust (401 & 403) » : rejet HTTP 401 sans JWT et HTTP 403 Forbidden sur toute cible tierce."),
            ("Résultat attendu devant le jury", "Bannière verte « IMPERMÉABILITÉ PROUVÉE (HTTP 403 Forbidden) : jeton='restaurant-b', cible='societe-ee' » — 0 fuite."),
        ],
        size=10.5,
        accent=EMERALD,
        space_after=5.8,
    )

    add_fitted_image_card(
        s8,
        SLIDES_IMG / "s08_zerotrust_403_isolation.png",
        6.10,
        1.52,
        6.78,
        4.45,
        "Capture live : IMPERMÉABILITÉ PROUVÉE (HTTP 403 Forbidden) sur restaurant-b → societe-ee/users + 10 UUIDs isolés",
        border_color=EMERALD,
    )

    add_direct_link_bar(
        s8,
        0.45,
        6.10,
        12.43,
        0.88,
        "Lancer Test Live #1 (Codespaces)",
        f"{URL_CODESPACE}/demo",
        "Secours Cloudflare PC",
        f"{URL_CLOUDFLARE}/demo",
        "Login : salma.berrada@restaurant-b.ma / 1234 → Onglet 4 → Boutons « Tester Blocage (403) » & « Preuve Zero-Trust (401 & 403) »",
        accent=EMERALD,
    )

    # =========================================================================
    # SLIDE 9 — TEST LIVE #2 : COFFRE PDF (UPLOAD, 4 TESTS, URL SIGNÉE, 403)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s9,
        9,
        "08 · Test Temps Réel #2 (M2)",
        "TEST LIVE #2 : Coffre PDF — Upload, 4 Tests, Download Signé & 403",
        "Cycle complet de sécurité documentaire Cloud : ingestion vérifiée, analyses ciblées, rapport téléchargeable et blocage /storage/",
        accent=EMERALD,
    )

    add_rect(s9, 0.45, 1.52, 5.45, 4.45, CARD_BG, border_color=EMERALD, border_pt=1.2)
    add_text(s9, 0.65, 1.65, 5.1, 0.30, "Protocole d'Exécution Live (2 minutes)", size=12.5, color=EMERALD, bold=True)
    add_bullets(
        s9,
        0.65,
        2.02,
        5.05,
        3.85,
        [
            ("Étape 1 — Upload PDF réel", "Dans l'Onglet 5 (compte sanae.benali@societe-ee.ma / 1234), charger data/sample_pdfs/societe-ee/FAC-2026-2055_Societe_EE_Maintenance_HT.pdf."),
            ("Étape 2 — Métadonnées & SHA-256", "Montrer le document enregistré dans /storage/societe-ee/{user_id}/{document_id}.pdf avec son empreinte SHA-256."),
            ("Étape 3 — 4 Tests Ciblés PDF", "Cocher les 4 contrôles (Intégrité, Structure/Anti-Scripts, Extraction, Conformité 09-08) → cliquer « Exécuter les Tests PDF »."),
            ("Étape 4 — Download Signé HMAC", "Cliquer « Télécharger » (PDF) et « Télécharger Rapport (URL Signée) » : lien signé temporaire validant (user_id, company_id)."),
            ("Étape 5 — Blocage chemin direct", "Cliquer « Tester Blocage /storage/... (403) » : preuve immédiate qu'aucun fichier n'est accessible par URL publique brute."),
        ],
        size=10.4,
        accent=EMERALD,
        space_after=5.5,
    )

    add_fitted_image_card(
        s9,
        SLIDES_IMG / "s09_pdf_tests_option1.png",
        6.10,
        1.52,
        6.78,
        4.45,
        "Capture live : Rapport JSON lié au triplet (document_id, user_id, company_id), SHA-256, URL Signée & bouton Blocage /storage/ (403)",
        border_color=EMERALD,
    )

    add_direct_link_bar(
        s9,
        0.45,
        6.10,
        12.43,
        0.88,
        "Lancer Test Live #2 Coffre PDF (Codespaces)",
        f"{URL_CODESPACE}/demo",
        "Secours Cloudflare PC",
        f"{URL_CLOUDFLARE}/demo",
        "Endpoints : POST /api/v1/pdfs/upload · POST /api/v1/pdfs/{id}/tests · GET /api/v1/pdfs/download?sig=... · GET /storage/... → 403",
        accent=EMERALD,
    )

    # =========================================================================
    # SLIDE 10 — TEST LIVE #3 : ONBOARDING DYNAMIQUE À CHAUD (4E ENTREPRISE)
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s10,
        10,
        "09 · Test Temps Réel #3 (M1)",
        "TEST LIVE #3 : Onboarding Cloud Dynamique d'un 4e Locataire",
        "Provisionnement à chaud sans interruption de service : nouveau Namespace, buckets S3 et 10 nouveaux comptes UUID isolés",
        accent=EMERALD,
    )

    add_rect(s10, 0.45, 1.52, 5.15, 4.45, CARD_BG, border_color=EMERALD, border_pt=1.2)
    add_text(s10, 0.65, 1.65, 4.8, 0.30, "Protocole d'Exécution Live (60 secondes)", size=12.5, color=EMERALD, bold=True)
    add_bullets(
        s10,
        0.65,
        2.02,
        4.75,
        3.85,
        [
            ("Étape 1 — Profil Platform Admin", "Se connecter en zaitouniabdel@gmail.com (mdp 1234) et cliquer sur le bouton vert « + Onboarder un nouveau client »."),
            ("Étape 2 — Provisionnement 1 clic", "Créer Cabinet Audit C (slug : cabinet-audit-c, centre de coût : cc-audit-01) via POST /api/v1/tenants/onboard."),
            ("Étape 3 — Ressources générées", "Création instantanée du namespace tenant-cabinet-audit-c, 3 buckets S3 (-hot, -cold, -quarantine) et bloc HCL OpenTofu."),
            ("Étape 4 — 10 Nouveaux UUIDs", "Ouvrir l'Onglet 4 : 10 collaborateurs @cabinet-audit-c.ma (Anis Boudali → Kenza El Mansouri) opérationnels immédiatement."),
            ("Étape 5 — Isolation immédiate", "Se reconnecter avec anis.boudali@cabinet-audit-c.ma / 1234 → espace vierge, 0 document de Société E&E visible (403)."),
        ],
        size=10.4,
        accent=EMERALD,
        space_after=5.5,
    )

    add_fitted_image_card(
        s10,
        SLIDES_IMG / "s10_onboarding_audit_c.png",
        5.80,
        1.52,
        7.08,
        4.45,
        "Capture live : Cabinet Audit C « ONBOARDÉ EN LIVE » (Namespace tenant-cabinet-audit-c) + 10 utilisateurs @cabinet-audit-c.ma générés",
        border_color=EMERALD,
    )

    add_direct_link_bar(
        s10,
        0.45,
        6.10,
        12.43,
        0.88,
        "Lancer Test Live #3 Onboarding Cloud (Codespaces)",
        f"{URL_CODESPACE}/demo",
        "Secours Cloudflare PC",
        f"{URL_CLOUDFLARE}/demo",
        "Login : zaitouniabdel@gmail.com / 1234 → Bouton « + Onboarder un nouveau client » → Onglet 4 (10 nouveaux UUIDs)",
        accent=EMERALD,
    )

    # =========================================================================
    # SLIDE 11 — TEST LIVE #4 : TRAVAIL COLLABORATIF #1 (SSE + RBAC EN DIRECT)
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s11,
        11,
        "10 · Travail Collaboratif Live #1 (M1 + M2)",
        "TEST LIVE #4 : Collaboration Temps Réel SSE & RBAC (2 Étudiants)",
        "Démonstration simultanée sur 2 appareils/onglets : diffusion événementielle instantanée SSE cloisonnée par entreprise",
        accent=VIOLET,
    )

    add_rect(s11, 0.45, 1.52, 5.55, 4.45, CARD_BG, border_color=VIOLET, border_pt=1.3)
    add_text(s11, 0.65, 1.65, 5.2, 0.30, "Scénario Collaboratif Multi-Postes (2 min)", size=12.5, color=VIOLET, bold=True)
    add_bullets(
        s11,
        0.65,
        2.02,
        5.15,
        3.85,
        [
            ("Poste 1 (Étudiant M1 — Comptable)", "Connecté sur sanae.benali@societe-ee.ma (tenant_user) sur le serveur Cloud Codespaces ou Cloudflare."),
            ("Poste 2 (Étudiant M2 — DAF)", "Connecté en parallèle sur karim.tazi@societe-ee.ma (finops_admin, compliance_officer) sur un 2e PC / smartphone."),
            ("Action Temps Réel (SSE)", "M1 poste un commentaire sur une facture → le flux GET /api/v1/events/stream pousse la notification INSTANTANÉMENT chez M2 sans F5."),
            ("Séparation RBAC live", "M1 clique « ✓ Valider compta » → bloqué HTTP 403 (tenant_user). M2 clique le même bouton → VALIDEE_COMPTA (HTTP 200) diffusé en SSE."),
            ("Témoin d'étanchéité (Poste 3 — M3)", "M3 connecté sur omar.chraibi@restaurant-b.ma observe 0 notification et 0 fuite d'événement SSE."),
        ],
        size=10.4,
        accent=VIOLET,
        space_after=5.5,
    )

    add_fitted_image_card(
        s11,
        ASSETS / "05-demo-collab-sse-live.png",
        6.20,
        1.52,
        6.68,
        4.45,
        "Capture live : Commentaires temps réel SSE, rejet RBAC HTTP 403 (comptable) et validation VALIDEE_COMPTA (DAF)",
        border_color=VIOLET,
    )

    add_direct_link_bar(
        s11,
        0.45,
        6.10,
        12.43,
        0.88,
        "Ouvrir les 2 Sessions Collaboratives (Codespaces)",
        f"{URL_CODESPACE}/demo",
        "Secours Cloudflare PC",
        f"{URL_CLOUDFLARE}/demo",
        "Poste 1 : sanae.benali@societe-ee.ma | Poste 2 : karim.tazi@societe-ee.ma | Témoin isolé : omar.chraibi@restaurant-b.ma (mdp 1234)",
        accent=VIOLET,
    )

    # =========================================================================
    # SLIDE 12 — TEST LIVE #5 : TRAVAIL COLLABORATIF #2 (COFFRE PDF OPTION 1)
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s12,
        12,
        "11 · Travail Collaboratif Live #2 (M2 + M3 + M4)",
        "TEST LIVE #5 : Collaboration Multi-Rôles sur le Coffre PDF (Option 1)",
        "Validation en direct des 3 niveaux d'accès : Propriétaire (200) + Superviseur même entreprise (200) vs Collègue / Autre société (403)",
        accent=VIOLET,
    )

    add_rect(s12, 0.45, 1.52, 5.25, 4.45, CARD_BG, border_color=VIOLET, border_pt=1.3)
    add_text(s12, 0.65, 1.65, 4.9, 0.30, "Scénario Collaboratif 3 Étudiants en Direct", size=12.5, color=VIOLET, bold=True)
    add_bullets(
        s12,
        0.65,
        2.02,
        4.85,
        3.85,
        [
            ("1. Propriétaire (M3 — Sanae)", "Connectée en sanae.benali@societe-ee.ma (tenant_user) : uploade un PDF dans l'Onglet 5 et voit uniquement ses propres documents."),
            ("2. Superviseur Interne (M4 — Karim)", "Connecté en karim.tazi@societe-ee.ma (compliance_officer, societe-ee) : reçoit l'alerte SSE, audite, teste et télécharge le PDF de Sanae (HTTP 200)."),
            ("3. Autre Collègue (M1 — Rachid)", "Connecté en rachid.bennani@societe-ee.ma (tenant_user, même société) : le PDF de Sanae est masqué et tout accès direct renvoie HTTP 403."),
            ("4. Autre Entreprise (M2 — Youssef)", "Connecté en youssef.amrani@telecom-a.ma : imperméabilité totale cross-tenant (HTTP 403) sur le document et ses rapports."),
            ("Valeur Cloud-Native", "Concilie confidentialité individuelle, gouvernance interne de conformité et étanchéité SaaS multi-entreprises."),
        ],
        size=10.3,
        accent=VIOLET,
        space_after=5.2,
    )

    # Two stacked/side-by-side live captures on the right
    add_fitted_image_card(
        s12,
        SLIDES_IMG / "s09_pdf_tests_option1.png",
        5.90,
        1.52,
        3.40,
        4.45,
        "Superviseur societe-ee : Portée 2 PDF + Rapport signé (200)",
        border_color=EMERALD,
    )
    add_fitted_image_card(
        s12,
        SLIDES_IMG / "s12_cross_tenant_telecom.png",
        9.45,
        1.52,
        3.43,
        4.45,
        "Autre locataire telecom-a : Accès croisé bloqué HTTP 403",
        border_color=ROSE,
    )

    add_direct_link_bar(
        s12,
        0.45,
        6.10,
        12.43,
        0.88,
        "Lancer Test Collaboratif Option 1 (Codespaces)",
        f"{URL_CODESPACE}/demo",
        "Secours Cloudflare PC",
        f"{URL_CLOUDFLARE}/demo",
        "3 postes simultanés (mdp 1234) : sanae.benali@societe-ee.ma (200) · karim.tazi@societe-ee.ma (200) · rachid.bennani@societe-ee.ma / telecom-a (403)",
        accent=VIOLET,
    )

    # =========================================================================
    # SLIDE 13 — TEST LIVE #6 : GOUVERNANCE FINOPS CLOUD, RIGHT-SIZING & GRAFANA
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s13,
        13,
        "12 · Test Temps Réel #6 (M4 — FinOps Cloud)",
        "TEST LIVE #6 : FinOps FOCUS, Right-Sizing OpenTofu & Noisy Neighbor",
        "Contrôle budgétaire Cloud en direct : ajustement des quotas Kubernetes, tiering S3 ILM et isolation de pic CPU",
        accent=AMBER,
    )

    add_rect(s13, 0.45, 1.52, 4.55, 4.45, CARD_BG, border_color=AMBER, border_pt=1.2)
    add_text(s13, 0.63, 1.65, 4.2, 0.30, "Actions FinOps Cloud Live (Onglet 2)", size=12.0, color=AMBER, bold=True)
    add_bullets(
        s13,
        0.63,
        2.02,
        4.20,
        3.85,
        [
            ("Standard FinOps FOCUS", "Valorisation vCPU-h, GiB-h et Go-mois S3 par étiquette finops.cloud/cost-center."),
            ("Right-Sizing OpenTofu live", "Clic « Appliquer Right-Sizing » : CPU 500m → 375m, RAM 512Mi → 398Mi, patch HCL instantané et budget maîtrisé ($12.25 vs $16)."),
            ("Tiering S3 ILM live", "Clic « Appliquer Tiering S3 ILM » : bascule vers -cold (-23,91 % sur E&E, -32,67 % sur Restaurant B)."),
            ("Anti-Noisy Neighbor live", "Clic « Simuler Pic CPU » : détection temps réel + maintien ISOLATED_STABLE des autres entreprises grâce aux ResourceQuota."),
            ("Observabilité Grafana", "3 dashboards Prometheus/Grafana (CLIA 01–03) exposant coût horaire, gaspillage Idle et classes S3."),
        ],
        size=10.0,
        accent=AMBER,
        space_after=5.2,
    )

    add_fitted_image_card(
        s13,
        SLIDES_IMG / "s13_finops_live.png",
        5.18,
        1.52,
        4.45,
        4.45,
        "Capture live (Onglet 2) : Quotas OpenTofu Appliqués + Tiering S3 ILM Actif (-23,91 %)",
        border_color=AMBER,
    )
    add_fitted_image_card(
        s13,
        ASSETS / "02-grafana-clia01-live.png",
        9.78,
        1.52,
        3.10,
        4.45,
        "Capture live Grafana (CLIA 01) : Coût Compute & Projection J+30",
        border_color=SKY,
    )

    add_direct_link_bar(
        s13,
        0.45,
        6.10,
        12.43,
        0.88,
        "Lancer Test Live #6 FinOps Cloud (Codespaces)",
        f"{URL_CODESPACE}/demo",
        "Secours Cloudflare PC",
        f"{URL_CLOUDFLARE}/demo",
        "Login : karim.tazi@societe-ee.ma ou zaitouniabdel@gmail.com (1234) → Onglet 2 → Appliquer Right-Sizing + Tiering S3 + Simuler Pic CPU",
        accent=AMBER,
    )

    # =========================================================================
    # SLIDE 14 — TEST LIVE #7 : RÉSILIENCE CHAOS 4/4 & OBSERVABILITÉ /DRIFT
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s14,
        14,
        "13 · Test Temps Réel #7 (M3 + M4 — Résilience)",
        "TEST LIVE #7 : Chaos Engineering (4/4 PASS) & Observabilité (/drift)",
        "Preuve en direct de la tolérance aux pannes Cloud (RabbitMQ DLQ 0 % perte) et de la télémétrie continue",
        accent=EMERALD,
    )

    add_rect(s14, 0.45, 1.52, 4.45, 4.45, CARD_BG, border_color=EMERALD, border_pt=1.2)
    add_text(s14, 0.63, 1.65, 4.15, 0.30, "4 Scénarios Chaos + Surveillance Drift", size=12.0, color=EMERALD, bold=True)
    add_bullets(
        s14,
        0.63,
        2.02,
        4.10,
        3.85,
        [
            ("S1 — Onboarding Zero-Trust", "Vérifie NetworkPolicy Default-Deny, ResourceQuota et 3 politiques Kyverno Enforce (PASS · 24 ms)."),
            ("S2 — Confinement & Quarantaine", "Routage isolé vers tenant-telecom-a-quarantine + CloudEvent valide (PASS · 23 ms)."),
            ("S3 — Panne Worker & RabbitMQ DLQ", "5 messages persistants préservés en quorum clia.dlq puis rejoués au redémarrage : 0,0 % perte."),
            ("S4 — Pic Noisy Neighbor & Pipeline", "Validation de bout en bout des quotas et du contrôle d'anomalies (4/4 PASS)."),
            ("Rapport HTML /drift & /healthz", "Vérification en direct des 6 métriques Cloud (CPU, RAM, throttling, S3 PUT, coût) + support HEAD anti-veille."),
        ],
        size=10.0,
        accent=EMERALD,
        space_after=5.2,
    )

    add_fitted_image_card(
        s14,
        SLIDES_IMG / "s14_chaos_4_4.png",
        5.05,
        1.52,
        2.75,
        4.45,
        "Audit Chaos 4 / 4 PASS (0 % perte DLQ)",
        border_color=EMERALD,
    )
    add_fitted_image_card(
        s14,
        SLIDES_IMG / "s14_drift_live.png",
        7.95,
        1.52,
        4.93,
        4.45,
        "Capture live (/drift) : Télémétrie Cloud 6 métriques — Statut global STABLE",
        border_color=SKY,
    )

    add_direct_link_bar(
        s14,
        0.45,
        6.10,
        12.43,
        0.88,
        "Ouvrir Observabilité /drift (Codespaces)",
        f"{URL_CODESPACE}/drift",
        "Exécuter Chaos 4/4 (Onglet 3 /demo)",
        f"{URL_CODESPACE}/demo",
        f"Secours Cloudflare : {URL_CLOUDFLARE}/drift  |  CLI : python tests/chaos/run_all_scenarios.py",
        accent=EMERALD,
    )

    # =========================================================================
    # SLIDE 15 — DEVSECOPS CI/CD (GITHUB ACTIONS, TRIVY SHA) & JIRA AGILE
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s15,
        15,
        "14 · DevSecOps CI/CD & Gouvernance Agile",
        "Chaîne CI/CD GitHub Actions (Trivy SHA, 0 CVE) & Pilotage Jira CLIA",
        "Qualité logicielle et sécurité Cloud automatisées à chaque push sur main avec traçabilité Scrum complète",
        accent=VIOLET,
    )

    add_rect(s15, 0.45, 1.52, 4.45, 4.45, CARD_BG, border_color=VIOLET, border_pt=1.2)
    add_text(s15, 0.63, 1.65, 4.15, 0.30, "Gouvernance DevSecOps & Travail d'Équipe", size=12.0, color=VIOLET, bold=True)
    add_bullets(
        s15,
        0.63,
        2.02,
        4.10,
        3.85,
        [
            ("5 Jobs CI/CD automatisés", "Lint Ruff + 41 tests unitaires/E2E, OpenTofu fmt/validate, scan IaC Trivy, build Docker non-root + scan CVE et contrôle Smart Commit Jira."),
            ("Sécurité Supply Chain", "Action Trivy épinglée par commit SHA immuable (protection contre les tags mutables) : 0 CVE CRITICAL/HIGH."),
            ("Suite de 41 tests automatisés", "Couvre contrats CloudEvents, RLS SQL, Kyverno, 10 users/entreprise, Coffre PDF Option 1, Chaos 4/4 et Codespaces."),
            ("Pilotage Agile Jira Cloud", "Projet CLIA : 32/32 items Done (100 % terminés), suivi par sprints et commits liés CLIA-xx."),
            ("Collaboration GitHub Active", "Dépôt public partagé avec les 4 étudiants (Owner + 3 Collaborators invités)."),
        ],
        size=10.0,
        accent=VIOLET,
        space_after=5.2,
    )

    add_fitted_image_card(
        s15,
        ASSETS / "03-github-actions-ci-green.png",
        5.08,
        1.52,
        4.02,
        4.45,
        "Capture live GitHub Actions : 5 jobs DevSecOps verts (OpenTofu + Trivy + Docker Non-Root)",
        border_color=EMERALD,
    )
    add_fitted_image_card(
        s15,
        ASSETS / "04-jira-clia-32-done.png",
        9.26,
        1.52,
        3.62,
        4.45,
        "Capture live Jira Cloud (CLIA) : 32 / 32 work items Done",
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
        f"Dépôt GitHub partagé (4 étudiants) : {URL_GITHUB}",
        accent=VIOLET,
    )

    # =========================================================================
    # SLIDE 16 — CONDUCTEUR LIVE 20 MIN (4 ÉTUDIANTS), KPI CLOUD & CONCLUSION
    # =========================================================================
    s16 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s16,
        16,
        "15 · Plan de Soutenance Live (20 min) & Bilan",
        "Conducteur Live des 4 Étudiants, Liens Directs & Bilan Cloud (0,00 €)",
        "Feuille de route chronométrée prête pour la démonstration en salle devant le jury — 100 % reproductible",
        accent=SKY,
    )

    # Top KPI banner (5 crisp cards)
    kpis = [
        ("0,00 €", "Coût Cloud Réel\n(0 CB · 100 % OSS)", EMERALD),
        ("4 Couches", "Isolation Zero-Trust\n(401 / 403 / RLS)", SKY),
        ("41 / 41", "Tests Unit & E2E\n+ 4/4 Chaos PASS", VIOLET),
        ("2 Serveurs", "Codespaces Cloud +\nCloudflare PC Live", AMBER),
        ("100 %", "Portable Oracle OKE\n& Cloudflare R2", EMERALD),
    ]
    for i, (val, lbl, col) in enumerate(kpis):
        add_kpi_chip(s16, 0.45 + i * 2.51, 1.50, 2.38, 0.88, val, lbl, col)

    # Compact 20-minute live table
    tbl_shape = s16.shapes.add_table(8, 5, Inches(0.45), Inches(2.52), Inches(12.43), Inches(3.45))
    tbl = tbl_shape.table
    col_widths = [1.20, 1.65, 2.85, 3.85, 2.88]
    for idx, cw in enumerate(col_widths):
        tbl.columns[idx].width = Inches(cw)

    headers = ["Créneau", "Intervenant(s)", "Test Temps Réel Cloud", "Action & Preuve Attendue en Direct", "Route / Accès Direct"]
    rows = [
        ("00–05 min", "M1 (Cloud/SM)", "Architecture + Test #3 Onboarding", "Slides 1–6 + Provisionnement live Cabinet Audit C (10 UUIDs)", "/3d  &  /demo (+ Client)"),
        ("05–08 min", "M2 (SecOps)", "Test #1 Isolation Zero-Trust", "Rejet 401 sans JWT + blocage 403 restaurant-b → societe-ee", "/demo → Onglet 4 (403)"),
        ("08–11 min", "M2 + M3", "Test #2 Coffre PDF Sécurisé", "Upload PDF, SHA-256, 4 tests, URL signée HMAC, blocage /storage/ 403", "/demo → Onglet 5 (PDF)"),
        ("11–14 min", "M1 + M2 + M3", "Test #4 Collab Temps Réel SSE", "2 postes simultanés (Sanae + Karim) : SSE instantané, RBAC 403/200", "/demo (SSE + RBAC)"),
        ("14–16 min", "M3 + M4 + M1", "Test #5 Collab PDF Option 1", "Upload M3 → Audit superviseur M4 (200) → Autre collègue M1 (403)", "/demo → Onglet 5 (3 postes)"),
        ("16–18 min", "M4 (FinOps)", "Test #6 FinOps & Noisy Neighbor", "Quotas OpenTofu live + Tiering S3 ILM + pic CPU voisins isolés", "/demo → Onglet 2 (FinOps)"),
        ("18–20 min", "M3 + M4 + M1", "Test #7 Chaos 4/4, /drift & CI", "Audit Chaos 4/4 (0 % perte DLQ) + /drift STABLE + CI verte + Q&R", "/demo (Ong. 3) & /drift"),
    ]

    for c, htxt in enumerate(headers):
        cell = tbl.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(14, 42, 71)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = htxt
        r.font.name = FONT_NAME
        r.font.size = Pt(9.2)
        r.font.bold = True
        r.font.color.rgb = SKY

    for r_idx, row_vals in enumerate(rows, start=1):
        bg_c = CARD_BG if r_idx % 2 == 1 else CARD_ALT
        for c, val in enumerate(row_vals):
            cell = tbl.cell(r_idx, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_c
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            run = p.add_run()
            run.text = val
            run.font.name = "Consolas" if c == 4 else FONT_NAME
            run.font.size = Pt(8.6)
            run.font.bold = c in (0, 2)
            run.font.color.rgb = EMERALD if c == 4 else (TEXT_MAIN if c in (0, 2) else TEXT_BODY)
            if c == 4:
                target_path = "/3d" if "/3d" in val else ("/drift" if "/drift" in val else "/demo")
                run.hyperlink.address = f"{URL_CODESPACE}{target_path}"

    add_direct_link_bar(
        s16,
        0.45,
        6.10,
        12.43,
        0.88,
        "Portail Principal Cloud (Codespaces)",
        f"{URL_CODESPACE}/demo",
        "Portail Secours PC (Cloudflare HTTPS)",
        f"{URL_CLOUDFLARE}/demo",
        f"Studio 3D : {URL_CODESPACE}/3d  |  Drift : {URL_CODESPACE}/drift  |  GitHub : {URL_GITHUB}",
        accent=EMERALD,
    )

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    assert len(prs.slides) == 16, f"Attendu 16 slides, obtenu {len(prs.slides)}"
    return OUT_PPTX


if __name__ == "__main__":
    out = build_presentation()
    print(f"[OK] Presentation 16 slides generee : {out} ({out.stat().st_size:,} octets)")
