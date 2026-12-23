"""Genere la presentation PowerPoint Cloud Computing (16 slides) du projet CLIA Mini-SaaS.

Caracteristiques (V2.1 — Lisibilite Haute Definition & Captures Optimisees) :
- 16 slides widescreen 16:9 focalisees 100 % sur le Cloud Computing
- Contenu 100 % identique mot pour mot (zero modification de texte, chiffres ou URLs)
- Lisibilite fortement renforcee : contraste texte AAA (#FFFFFF / #E8F0FA), sous-cartes
  structurees par technique (barre d'accent + separation claire Utilite / Choix),
  polices agrandies et bandeau legende haute lisibilite
- Captures optimisees optiquement (recadrage sans marges mortes ni scrollbars, rehaussement
  contraste/nettete sur fonds sombres, upscale Lanczos HD et mise en page adaptee au ratio
  de chaque capture, en particulier Slides 4, 8, 9, 10, 11, 13, 14 et 15)

Usage :
    python scripts/generate_cloud_presentation.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "docs" / "assets"
SLIDES_IMG = ASSETS / "slides"
HD_IMG = SLIDES_IMG / "hd"
OUT_PPTX = ROOT / "docs" / "CLIA_Presentation_Cloud_Computing_16_Slides.pptx"

# URLs live verifiees et permanentes (0 EUR, sans carte bancaire)
URL_CODESPACE = "https://literate-barnacle-r7g56j749g492pwg5-8000.app.github.dev"
URL_LOCAL = "http://127.0.0.1:8000"
URL_GITHUB = "https://github.com/zaitouniabdel-ui/cloud-ia-minisaas"
URL_GH_ACTIONS = f"{URL_GITHUB}/actions"
URL_JIRA = "https://abdelilah-zaitouni.atlassian.net/jira/software/projects/CLIA/boards/1"
URL_CS_IDE = "https://literate-barnacle-r7g56j749g492pwg5.github.dev/"

# Palette Executive Cloud-Native Haute Lisibilite (contraste videoprojecteur AAA)
BG_DARK = RGBColor(9, 14, 27)         # #090E1B
CARD_BG = RGBColor(18, 29, 52)        # #121D34
CARD_ITEM = RGBColor(24, 38, 67)      # #182643 (sous-carte individuelle lisible)
CARD_ALT = RGBColor(23, 37, 65)       # #172541
CARD_DEEP = RGBColor(14, 24, 45)      # #0E182D
CAPTION_BG = RGBColor(12, 21, 39)     # #0C1527 (bandeau legende capture contrastee)
BORDER_SUB = RGBColor(58, 82, 122)    # #3A527A
BORDER_ITEM = RGBColor(46, 68, 105)   # #2E4469
BEZEL_LIGHT = RGBColor(82, 110, 152)  # #526E98 (liseret net autour de chaque capture)

TEXT_MAIN = RGBColor(255, 255, 255)   # #FFFFFF
TEXT_BODY = RGBColor(232, 240, 250)   # #E8F0FA
TEXT_MUTED = RGBColor(194, 209, 228)  # #C2D1E4

SKY = RGBColor(56, 189, 248)          # #38BDF8
EMERALD = RGBColor(52, 211, 153)      # #34D399
VIOLET = RGBColor(192, 162, 255)      # #C0A2FF
AMBER = RGBColor(251, 191, 36)        # #FBBF24
ROSE = RGBColor(251, 113, 133)        # #FB7185
LINK_BLUE = RGBColor(147, 221, 255)   # #93DDFF

FONT_NAME = "Segoe UI"


# =============================================================================
# PIPELINE D'AMELIORATION OPTIQUE HD DES CAPTURES (ORIGINAUX PRESERVES)
# =============================================================================
def _enhance_capture(
    src: Path,
    dst: Path,
    crop: tuple[int, int, int, int] | None = None,
    dark_ui: bool = True,
    target_min_w: int = 1650,
    gamma: float = 1.15,
    contrast: float = 1.11,
    sharpness: float = 1.22,
) -> Path:
    im = Image.open(src).convert("RGB")
    if crop is not None:
        w, h = im.size
        x1, y1, x2, y2 = crop
        im = im.crop((max(0, x1), max(0, y1), min(w, x2), min(h, y2)))

    cw, ch = im.size
    if cw < target_min_w:
        scale = min(2.4, target_min_w / cw)
        im = im.resize((int(round(cw * scale)), int(round(ch * scale))), Image.Resampling.LANCZOS)

    if dark_ui:
        arr = np.asarray(im, dtype=np.float32) / 255.0
        arr = np.clip((arr - 0.015) / 0.985, 0.0, 1.0)
        arr = np.power(arr, 1.0 / gamma)
        im = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), mode="RGB")
        im = ImageEnhance.Contrast(im).enhance(contrast)
        im = ImageEnhance.Color(im).enhance(1.06)
        im = im.filter(ImageFilter.UnsharpMask(radius=1.0, percent=85, threshold=3))
    else:
        im = ImageEnhance.Contrast(im).enhance(1.06)
        im = im.filter(ImageFilter.UnsharpMask(radius=0.9, percent=70, threshold=3))

    if sharpness != 1.0:
        im = ImageEnhance.Sharpness(im).enhance(sharpness)

    im.save(dst, format="PNG", optimize=True)
    return dst


def prepare_hd_captures(force: bool = False) -> dict[str, Path]:
    """Prepare des versions recadrees (sans scrollbars ni marges mortes) et rehaussees HD."""
    HD_IMG.mkdir(parents=True, exist_ok=True)
    specs = [
        ("s01", SLIDES_IMG / "s01_studio_3d_cloud_live.png", HD_IMG / "s01_studio_3d_cloud_live.png", (0, 0, 1005, 634), True, 1800, 1.16, 1.12, 1.20),
        ("s02", SLIDES_IMG / "s02_cloud_layers.png", HD_IMG / "s02_cloud_layers.png", (24, 6, 1684, 1018), False, 1660, 1.0, 1.04, 1.08),
        ("s04", SLIDES_IMG / "s04_opentofu_rls.png", HD_IMG / "s04_opentofu_rls.png", (10, 10, 548, 272), True, 1300, 1.18, 1.14, 1.25),
        ("s05", SLIDES_IMG / "s05_login_codespaces.png", HD_IMG / "s05_login_codespaces.png", (108, 42, 916, 578), True, 1600, 1.14, 1.10, 1.20),
        ("s06", SLIDES_IMG / "s06_dual_hosting.png", HD_IMG / "s06_dual_hosting.png", (34, 14, 1806, 1024), False, 1772, 1.0, 1.04, 1.08),
        ("s07", SLIDES_IMG / "s07_pdf_vault_cloudflare.png", HD_IMG / "s07_pdf_vault_cloudflare.png", (10, 194, 1002, 622), True, 1700, 1.15, 1.10, 1.22),
        ("s08", SLIDES_IMG / "s08_zerotrust_403_isolation.png", HD_IMG / "s08_zerotrust_403_isolation.png", (18, 456, 996, 1020), True, 1700, 1.15, 1.10, 1.22),
        ("s09", SLIDES_IMG / "s09_pdf_tests_option1.png", HD_IMG / "s09_pdf_tests_option1.png", (0, 0, 996, 898), True, 1600, 1.14, 1.10, 1.20),
        ("s10", SLIDES_IMG / "s10_onboarding_audit_c.png", HD_IMG / "s10_onboarding_audit_c.png", (12, 98, 1006, 888), True, 1650, 1.15, 1.10, 1.22),
        ("s11", SLIDES_IMG / "s11_collab_sse_rbac_live.png", HD_IMG / "s11_collab_sse_rbac_live.png", (14, 168, 998, 618), True, 1750, 1.15, 1.10, 1.22),
        ("s12", SLIDES_IMG / "s12_option1_cl4_live.png", HD_IMG / "s12_option1_cl4_live.png", (0, 0, 1004, 634), True, 1800, 1.16, 1.12, 1.22),
        ("s13_finops", SLIDES_IMG / "s13_finops_live.png", HD_IMG / "s13_finops_live.png", (12, 4, 998, 488), True, 1750, 1.15, 1.10, 1.22),
        ("s13_noisy", SLIDES_IMG / "s13_noisy_neighbor_live.png", HD_IMG / "s13_noisy_neighbor_live.png", (12, 22, 998, 442), True, 1750, 1.15, 1.10, 1.22),
        ("s14_chaos", SLIDES_IMG / "s14_chaos_4_4.png", HD_IMG / "s14_chaos_4_4.png", (26, 12, 434, 718), True, 980, 1.18, 1.14, 1.25),
        ("s14_drift", SLIDES_IMG / "s14_drift_live.png", HD_IMG / "s14_drift_live.png", (14, 16, 1008, 344), False, 1750, 1.0, 1.06, 1.15),
        ("s15_gh", ASSETS / "03-github-actions-ci-green.png", HD_IMG / "s15_github_actions.png", (0, 74, 956, 924), False, 1400, 1.0, 1.06, 1.12),
        ("s15_jira", ASSETS / "04-jira-clia-32-done.png", HD_IMG / "s15_jira_clia.png", (0, 56, 956, 916), False, 1400, 1.0, 1.06, 1.12),
    ]
    out: dict[str, Path] = {}
    for key, src, dst, crop, dark, mw, gam, con, shp in specs:
        if not force and dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
            out[key] = dst
        else:
            out[key] = _enhance_capture(src, dst, crop, dark, mw, gam, con, shp)
    return out


# =============================================================================
# COMPOSANTS VISUELS HAUTE LISIBILITE
# =============================================================================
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
            shp.adjustments[0] = 0.035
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
    v_anchor=MSO_ANCHOR.TOP,
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = v_anchor
    tf.margin_left = Inches(0.03)
    tf.margin_right = Inches(0.03)
    tf.margin_top = Inches(0.015)
    tf.margin_bottom = Inches(0.015)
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


def add_panel_with_header(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    accent: RGBColor,
    bg_color: RGBColor = CARD_BG,
    border_color: RGBColor | None = None,
    border_pt: float = 1.25,
    title_size: float = 12.0,
    hdr_h: float = 0.36,
) -> tuple[float, float, float, float]:
    """Cree un panneau structure avec bandeau de titre colore et renvoie (ix, iy, iw, ih)."""
    add_rect(slide, x, y, w, h, bg_color, border_color=border_color or BORDER_SUB, border_pt=border_pt)
    # Barre d'accent fine en haut du titre
    add_rect(slide, x + 0.12, y + hdr_h, w - 0.24, 0.014, BORDER_SUB, rounded=False)
    add_rect(slide, x + 0.12, y + 0.09, 0.055, hdr_h - 0.14, accent, rounded=False)
    add_text(
        slide,
        x + 0.22,
        y + 0.04,
        w - 0.32,
        hdr_h - 0.05,
        title,
        size=title_size,
        color=accent,
        bold=True,
        v_anchor=MSO_ANCHOR.MIDDLE,
    )
    return (x + 0.12, y + hdr_h + 0.07, w - 0.24, h - hdr_h - 0.14)


def add_bullets(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    items: list[tuple[str, str]],
    size: float = 10.2,
    accent: RGBColor = SKY,
    space_after: float = 4.0,
    cards: bool = False,
) -> None:
    if cards and len(items) > 0:
        gap = 0.06
        item_h = (h - gap * (len(items) - 1)) / len(items)
        for idx, (lead, body) in enumerate(items):
            cy = y + idx * (item_h + gap)
            add_rect(slide, x, cy, w, item_h, CARD_ITEM, border_color=BORDER_ITEM, border_pt=0.8)
            add_rect(slide, x + 0.01, cy + 0.04, 0.045, item_h - 0.08, accent, rounded=False)
            tb = slide.shapes.add_textbox(Inches(x + 0.10), Inches(cy + 0.02), Inches(w - 0.14), Inches(item_h - 0.04))
            tf = tb.text_frame
            tf.word_wrap = True
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf.margin_left = tf.margin_right = Inches(0.02)
            tf.margin_top = tf.margin_bottom = Inches(0.01)
            p = tf.paragraphs[0]
            p.line_spacing = 1.08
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
        return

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


def _fill_rationale_card(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    tech: str,
    utility: str,
    choice: str,
    accent: RGBColor,
    size: float,
    fill_color: RGBColor = CARD_ITEM,
) -> None:
    """Rend une sous-carte individuelle tres lisible (barre d'accent + 2 paragraphes nets)."""
    add_rect(slide, x, y, w, h, fill_color, border_color=BORDER_ITEM, border_pt=0.85)
    add_rect(slide, x + 0.01, y + 0.05, 0.048, h - 0.10, accent, rounded=False)

    tb = slide.shapes.add_textbox(Inches(x + 0.10), Inches(y + 0.025), Inches(w - 0.14), Inches(h - 0.05))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0.01)

    # Paragraphe 1 : Technique + Utilite (contraste vif)
    p1 = tf.paragraphs[0]
    p1.space_after = Pt(1.8)
    p1.line_spacing = 1.07

    r_tag = p1.add_run()
    r_tag.text = f"◆ {tech} — "
    r_tag.font.name = FONT_NAME
    r_tag.font.size = Pt(size + 0.3)
    r_tag.font.bold = True
    r_tag.font.color.rgb = accent

    r_ulbl = p1.add_run()
    r_ulbl.text = "Utilité : "
    r_ulbl.font.name = FONT_NAME
    r_ulbl.font.size = Pt(size)
    r_ulbl.font.bold = True
    r_ulbl.font.color.rgb = TEXT_MAIN

    r_u = p1.add_run()
    r_u.text = f"{utility}  "
    r_u.font.name = FONT_NAME
    r_u.font.size = Pt(size)
    r_u.font.color.rgb = TEXT_BODY

    # Paragraphe 2 : Choix pertinent (detache visuellement en ambre brillant)
    p2 = tf.add_paragraph()
    p2.line_spacing = 1.07

    r_clbl = p2.add_run()
    r_clbl.text = "Choix : "
    r_clbl.font.name = FONT_NAME
    r_clbl.font.size = Pt(size)
    r_clbl.font.bold = True
    r_clbl.font.color.rgb = AMBER

    r_c = p2.add_run()
    r_c.text = choice
    r_c.font.name = FONT_NAME
    r_c.font.size = Pt(size)
    r_c.font.color.rgb = TEXT_BODY


def add_tech_rationale_list(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    entries: list[tuple[str, str, str]],
    accent: RGBColor = SKY,
    size: float = 9.7,
    gap: float = 0.075,
) -> None:
    """Affiche chaque technique dans sa propre sous-carte aeree (100 % meme texte)."""
    n = len(entries)
    if n == 0:
        return
    card_h = (h - gap * (n - 1)) / n
    for idx, (tech, utility, choice) in enumerate(entries):
        cy = y + idx * (card_h + gap)
        _fill_rationale_card(slide, x, cy, w, card_h, tech, utility, choice, accent, size)


def add_tech_rationale_grid_2x2(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    entries: list[tuple[str, str, str]],
    accent: RGBColor = SKY,
    size: float = 9.4,
    gap_x: float = 0.10,
    gap_y: float = 0.07,
) -> None:
    """Disposition 2x2 ultra-lisible pour liberer toute la largeur aux captures en dessous."""
    cw = (w - gap_x) / 2.0
    ch = (h - gap_y) / 2.0
    for idx, (tech, utility, choice) in enumerate(entries[:4]):
        col = idx % 2
        row = idx // 2
        cx = x + col * (cw + gap_x)
        cy = y + row * (ch + gap_y)
        _fill_rationale_card(slide, cx, cy, cw, ch, tech, utility, choice, accent, size)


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
    shp = add_rect(slide, x, y, w, h, bg_color, border_color=accent, border_pt=1.35)
    tf = shp.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = tf.margin_bottom = Inches(0.01)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name = FONT_NAME
    r.font.size = Pt(9.2)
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
    add_rect(slide, 0.0, 0.0, 13.333, 0.06, accent, rounded=False)

    pill_w = min(5.1, max(2.2, len(section_tag) * 0.098 + 0.50))
    add_mode_pill(slide, 0.38, 0.13, pill_w, 0.28, section_tag.upper(), accent, CARD_ALT)

    if right_pill is not None:
        r_label, r_col = right_pill
        rw = min(4.5, max(2.4, len(r_label) * 0.094 + 0.52))
        add_mode_pill(slide, 12.95 - rw, 0.13, rw, 0.28, r_label, r_col, CARD_DEEP)

    add_text(slide, 0.38, 0.44, 12.57, 0.42, title, size=20.8, color=TEXT_MAIN, bold=True)
    add_text(slide, 0.38, 0.85, 12.57, 0.28, subtitle, size=11.0, color=TEXT_MUTED)
    add_rect(slide, 0.38, 1.16, 12.57, 0.016, BORDER_SUB, rounded=False)

    # Footer bar compacte et tres lisible
    add_rect(slide, 0.0, 7.17, 13.333, 0.33, RGBColor(7, 11, 22), rounded=False)
    add_rect(slide, 0.0, 7.17, 13.333, 0.014, BORDER_SUB, rounded=False)
    add_text(
        slide,
        0.38,
        7.20,
        6.5,
        0.26,
        "CLIA Mini-SaaS · Module Cloud Computing (S3) · Équipe M1–M4 · Budget 0,00 €",
        size=9.0,
        color=TEXT_MUTED,
        v_anchor=MSO_ANCHOR.MIDDLE,
    )
    add_text(
        slide,
        7.05,
        7.20,
        4.85,
        0.26,
        "Portail Live : Codespaces HTTPS (/demo & /3d-cloud) · Secours Local :8000",
        size=9.0,
        color=LINK_BLUE,
        align=PP_ALIGN.RIGHT,
        hyperlink=f"{URL_CODESPACE}/demo",
        v_anchor=MSO_ANCHOR.MIDDLE,
    )
    add_text(
        slide,
        12.02,
        7.20,
        0.93,
        0.26,
        f"{slide_num:02d} / 16",
        size=9.8,
        color=accent,
        bold=True,
        align=PP_ALIGN.RIGHT,
        v_anchor=MSO_ANCHOR.MIDDLE,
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
    caption_color: RGBColor = TEXT_BODY,
    caption_size: float = 9.4,
    cap_h: float = 0.42,
    light_bezel: bool = False,
) -> None:
    """Carte capture HD : padding minimal, liseret de contraste autour de l'image et bandeau legende clair."""
    add_rect(slide, x, y, w, h, CARD_BG, border_color=border_color, border_pt=1.5)
    eff_cap_h = cap_h if caption else 0.0
    pad = 0.065
    avail_w = w - 2 * pad
    avail_h = h - 2 * pad - eff_cap_h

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

    # Cadre de contraste net autour de l'image (empeche les captures sombres de se fondre dans la carte)
    bezel_col = RGBColor(226, 232, 240) if light_bezel else BEZEL_LIGHT
    bezel_fill = RGBColor(248, 250, 252) if light_bezel else RGBColor(8, 14, 26)
    add_rect(
        slide,
        img_x - 0.02,
        img_y - 0.02,
        disp_w + 0.04,
        disp_h + 0.04,
        bezel_fill,
        border_color=bezel_col,
        border_pt=1.0,
        rounded=False,
    )
    slide.shapes.add_picture(str(img_path), Inches(img_x), Inches(img_y), width=Inches(disp_w), height=Inches(disp_h))

    if caption:
        cap_y = y + h - eff_cap_h - 0.02
        add_rect(slide, x + 0.03, cap_y, w - 0.06, eff_cap_h, CAPTION_BG, rounded=False)
        add_rect(slide, x + 0.03, cap_y, w - 0.06, 0.016, border_color, rounded=False)
        add_text(
            slide,
            x + 0.09,
            cap_y + 0.02,
            w - 0.18,
            eff_cap_h - 0.03,
            caption,
            size=caption_size,
            color=caption_color,
            bold=True,
            align=PP_ALIGN.CENTER,
            v_anchor=MSO_ANCHOR.MIDDLE,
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
    add_rect(slide, x, y, w, h, RGBColor(11, 27, 47), border_color=accent, border_pt=1.35)
    add_rect(slide, x + 0.01, y + 0.04, 0.05, h - 0.08, accent, rounded=False)
    tb = slide.shapes.add_textbox(Inches(x + 0.14), Inches(y + 0.03), Inches(w - 0.22), Inches(h - 0.06))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0.01)

    p1 = tf.paragraphs[0]
    p1.space_after = Pt(1.5)
    r0 = p1.add_run()
    r0.text = f"🔗 {primary_label} : "
    r0.font.name = FONT_NAME
    r0.font.size = Pt(9.3)
    r0.font.bold = True
    r0.font.color.rgb = accent

    r1 = p1.add_run()
    r1.text = primary_url
    r1.font.name = "Consolas"
    r1.font.size = Pt(8.9)
    r1.font.bold = True
    r1.font.color.rgb = LINK_BLUE
    r1.hyperlink.address = primary_url

    if secondary_label and secondary_url:
        p2 = tf.add_paragraph()
        p2.space_after = Pt(1.5)
        r2a = p2.add_run()
        r2a.text = f"⚡ {secondary_label} : "
        r2a.font.name = FONT_NAME
        r2a.font.size = Pt(9.0)
        r2a.font.bold = True
        r2a.font.color.rgb = AMBER

        r2b = p2.add_run()
        r2b.text = secondary_url
        r2b.font.name = "Consolas"
        r2b.font.size = Pt(8.6)
        r2b.font.color.rgb = TEXT_BODY
        r2b.hyperlink.address = secondary_url

    if meta_note:
        p3 = tf.add_paragraph()
        r3 = p3.add_run()
        r3.text = meta_note
        r3.font.name = FONT_NAME
        r3.font.size = Pt(8.7)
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
    add_rect(slide, x, y, w, h, CARD_ITEM, border_color=accent, border_pt=1.3)
    add_text(slide, x + 0.05, y + 0.05, w - 0.10, 0.36, value, size=16.0, color=accent, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, x + 0.05, y + 0.41, w - 0.10, h - 0.44, label, size=9.0, color=TEXT_BODY, align=PP_ALIGN.CENTER)


def build_presentation() -> Path:
    hd = prepare_hd_captures()

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1 — PAGE DE TITRE (HERO CLOUD COMPUTING + PLAN DE DÉMO)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1)
    add_rect(s1, 0.0, 0.0, 13.333, 0.08, SKY, rounded=False)

    add_mode_pill(s1, 0.45, 0.30, 4.75, 0.32, "MODULE CLOUD COMPUTING (S3) · SOUTENANCE", SKY, CARD_ALT)

    add_text(s1, 0.45, 0.70, 5.90, 1.56, "CLIA Mini-SaaS\nArchitecture Cloud-Native\nMulti-Locataires", size=26.5, color=TEXT_MAIN, bold=True)
    add_text(
        s1,
        0.45,
        2.30,
        5.90,
        0.96,
        "Isolation Zero-Trust 4 couches · OpenTofu & Kyverno · Stockage S3 & Coffre PDF HMAC · Collaboration SSE · FinOps FOCUS · Chaos 4/4 · Limites & Feuille de Route V2",
        size=11.4,
        color=TEXT_BODY,
    )

    add_kpi_chip(s1, 0.45, 3.36, 1.40, 0.86, "0,00 €", "Budget Cloud\n(0 CB · OSS)", EMERALD)
    add_kpi_chip(s1, 1.95, 3.36, 1.40, 0.86, "≤ 3,5 Go", "Helm 6 Charts\nsur k3d 3 nœuds", SKY)
    add_kpi_chip(s1, 3.45, 3.36, 1.40, 0.86, "2 LIVE + 5", "Tests direct +\n5 captures", VIOLET)
    add_kpi_chip(s1, 4.95, 3.36, 1.40, 0.86, "41 / 41", "Tests TDD &\n8/8 3D Cloud", AMBER)

    ix, iy, iw, ih = add_panel_with_header(
        s1, 0.45, 4.36, 5.90, 1.38, "ÉQUIPE PROJET (4 ÉTUDIANTS · ACCÈS LIVE PARTAGÉ)", SKY, title_size=10.2, hdr_h=0.34
    )
    add_text(
        s1,
        ix,
        iy + 0.04,
        iw,
        ih - 0.06,
        "M1 : Abdelilah Zaitouni (zaitouniabdel@gmail.com) · M2 : aissati689@gmail.com\nM3 : Abdelaziz Afrakla (afraklaabdelaziz@gmail.com) · M4 : Nouhaila Salami (nouhaila.salami99@gmail.com)",
        size=9.7,
        color=TEXT_BODY,
        v_anchor=MSO_ANCHOR.MIDDLE,
    )

    add_direct_link_bar(
        s1,
        0.45,
        5.88,
        5.90,
        1.14,
        "Portail Cloud Codespaces",
        f"{URL_CODESPACE}/demo",
        "Studio 3D Cloud (8/8 PASS)",
        f"{URL_CODESPACE}/3d-cloud",
        f"Secours PC Local : {URL_LOCAL}/demo  |  GitHub : zaitouniabdel-ui/cloud-ia-minisaas (mdp : 1234)",
        accent=EMERALD,
    )

    add_fitted_image_card(
        s1,
        hd["s01"],
        6.50,
        0.30,
        6.45,
        4.22,
        "Capture live Codespaces (/3d-cloud) : Studio 3D Cloud Computing 4 couches — 8 / 8 PASS",
        border_color=SKY,
        caption_color=TEXT_MAIN,
        caption_size=9.4,
        cap_h=0.40,
    )

    ix, iy, iw, ih = add_panel_with_header(
        s1,
        6.50,
        4.64,
        6.45,
        2.38,
        "FORMAT DE SOUTENANCE — 2 TESTS EN DIRECT + 5 PREUVES CAPTURÉES",
        EMERALD,
        border_color=EMERALD,
        title_size=10.0,
        hdr_h=0.34,
    )
    add_bullets(
        s1,
        ix,
        iy,
        iw,
        ih,
        [
            ("Slides 2–7 (Architecture & Choix)", "Utilité technique et justification (ADR) de chaque brique Cloud retenue."),
            ("Slides 8–9 (⚡ 2 TESTS LIVE)", "Exécutés en temps réel devant le jury : #1 Isolation 401/403 (90 s) & #2 Coffre PDF HMAC (2 min)."),
            ("Slides 10–15 (📸 5 Tests & CI/CD)", "Onboarding, SSE/RBAC, PDF Option 1, FinOps/Noisy Neighbor, Chaos 4/4 & DevSecOps en captures vérifiées."),
            ("Slide 16 (Limites & V2)", "Analyse critique honnête des limites actuelles et feuille de route d'améliorations prioritaires."),
        ],
        size=9.6,
        accent=EMERALD,
        cards=True,
    )
    add_text(s1, 12.02, 7.18, 0.93, 0.26, "01 / 16", size=9.8, color=SKY, bold=True, align=PP_ALIGN.RIGHT)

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

    ix, iy, iw, ih = add_panel_with_header(
        s2, 0.38, 1.24, 5.42, 5.02, "Techniques Cloud : Utilité & Justification du Choix", SKY, title_size=12.0
    )
    add_tech_rationale_list(
        s2,
        ix,
        iy,
        iw,
        ih,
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
        size=9.5,
    )

    add_fitted_image_card(
        s2,
        hd["s02"],
        5.94,
        1.24,
        7.01,
        5.02,
        "Architecture Cloud 4 couches (Bridge-Silo) : 4 barrières indépendantes de Defense-in-Depth",
        border_color=SKY,
    )

    add_direct_link_bar(
        s2,
        0.38,
        6.34,
        12.57,
        0.78,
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

    ix, iy, iw, ih = add_panel_with_header(
        s3, 0.38, 1.24, 5.42, 5.02, "Techniques CaaS : Utilité & Justification du Choix", SKY, title_size=12.0
    )
    add_tech_rationale_list(
        s3,
        ix,
        iy,
        iw,
        ih,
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
        size=9.5,
    )

    add_fitted_image_card(
        s3,
        hd["s01"],
        5.94,
        1.24,
        7.01,
        5.02,
        "Capture live (/3d-cloud) : Topologie 3D des 12 blocs Cloud-Native (k3d, Helm, OpenTofu, Kyverno, S3, RLS) — 8/8 PASS",
        border_color=SKY,
    )

    add_direct_link_bar(
        s3,
        0.38,
        6.34,
        12.57,
        0.78,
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

    ix, iy, iw, ih = add_panel_with_header(
        s4, 0.38, 1.24, 5.48, 5.02, "Techniques IaC / PaC : Utilité & Justification du Choix", AMBER, title_size=12.0
    )
    add_tech_rationale_list(
        s4,
        ix,
        iy,
        iw,
        ih,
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
        size=9.5,
    )

    add_fitted_image_card(
        s4,
        hd["s04"],
        6.00,
        1.24,
        6.95,
        5.02,
        "Capture live (Onglet 3) : Bloc HCL OpenTofu généré (375m / 398Mi, max_pods=6) + requêtes SQL FORCE RLS",
        border_color=AMBER,
    )

    add_direct_link_bar(
        s4,
        0.38,
        6.34,
        12.57,
        0.78,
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

    ix, iy, iw, ih = add_panel_with_header(
        s5, 0.38, 1.24, 5.42, 5.02, "Techniques IAM & SQL : Utilité & Justification du Choix", VIOLET, title_size=12.0
    )
    add_tech_rationale_list(
        s5,
        ix,
        iy,
        iw,
        ih,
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
        size=9.5,
    )

    add_fitted_image_card(
        s5,
        hd["s05"],
        5.94,
        1.24,
        7.01,
        5.02,
        "Capture live Codespaces (/demo) : Écran Login Zero-Trust (0 jeton avant auth) · 3 entreprises (30 users) + Équipe CLIA (5)",
        border_color=VIOLET,
    )

    add_direct_link_bar(
        s5,
        0.38,
        6.34,
        12.57,
        0.78,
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

    ix, iy, iw, ih = add_panel_with_header(
        s6, 0.38, 1.24, 5.42, 5.02, "Choix d'Hébergement : Utilité & Retour d'Expérience", EMERALD, title_size=11.8
    )
    add_tech_rationale_list(
        s6,
        ix,
        iy,
        iw,
        ih,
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
        size=9.4,
    )

    add_fitted_image_card(
        s6,
        hd["s06"],
        5.94,
        1.24,
        7.01,
        5.02,
        "Topologie Double Hébergement vérifiée : GitHub Codespaces HTTPS fixe + PC Local :8000 (zéro CB, zéro veille)",
        border_color=EMERALD,
    )

    add_direct_link_bar(
        s6,
        0.38,
        6.34,
        12.57,
        0.78,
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

    ix, iy, iw, ih = add_panel_with_header(
        s7, 0.38, 1.24, 5.42, 5.02, "Techniques Stockage : Utilité & Justification du Choix", SKY, title_size=12.0
    )
    add_tech_rationale_list(
        s7,
        ix,
        iy,
        iw,
        ih,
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
        size=9.4,
    )

    add_fitted_image_card(
        s7,
        hd["s07"],
        5.94,
        1.24,
        7.01,
        5.02,
        "Capture live (/demo → Onglet 5) : Coffre PDF Sécurisé, 4 contrôles PDF ciblés et blocage direct /storage/ (403)",
        border_color=SKY,
    )

    add_direct_link_bar(
        s7,
        0.38,
        6.34,
        12.57,
        0.78,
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

    ix, iy, iw, ih = add_panel_with_header(
        s8, 0.38, 1.24, 5.42, 3.24, "Protocole Live devant le Jury (M1 / M2 — 90 s)", EMERALD, border_color=EMERALD, border_pt=1.5, title_size=11.8
    )
    add_bullets(
        s8,
        ix,
        iy,
        iw,
        ih,
        [
            ("1. Connexion isolée", "Login salma.berrada@restaurant-b.ma (mdp 1234) → JWT signé portant strictement company_id = restaurant-b."),
            ("2. Annuaire cloisonné", "Onglet 4 : seuls les 10 utilisateurs @restaurant-b.ma (UUIDv5 uniques) s'affichent."),
            ("3. Attaque Cross-Tenant", "Cliquer « Tester Blocage Annuaire Cross-Tenant (403) » → appel GET /tenants/societe-ee/users."),
            ("4. Preuve 401 & 403", "Cliquer « Preuve Isolation Zero-Trust (401 & 403) » → 401 sans JWT + 403 Forbidden vers societe-ee."),
        ],
        size=9.9,
        accent=EMERALD,
        cards=True,
    )

    ix, iy, iw, ih = add_panel_with_header(
        s8, 0.38, 4.58, 5.42, 1.68, "Utilité & Justification Technique (Zero-Trust + FORCE RLS)", AMBER, bg_color=CARD_DEEP, border_color=AMBER, title_size=10.4, hdr_h=0.33
    )
    add_tech_rationale_list(
        s8,
        ix,
        iy,
        iw,
        ih,
        [
            (
                "Vérification JWT serveur + RLS",
                "Garantit 0 fuite de données entre entreprises concurrentes sur une même plateforme SaaS.",
                "Retenu en 1er test live car il prouve en 90 s le cœur sécurité Cloud (NIST 800-207) sur un vrai appel HTTP.",
            ),
        ],
        accent=SKY,
        size=9.6,
    )

    add_fitted_image_card(
        s8,
        hd["s08"],
        5.94,
        1.24,
        7.01,
        5.02,
        "Résultat attendu en direct : IMPERMÉABILITÉ PROUVÉE (HTTP 403 Forbidden) restaurant-b → societe-ee/users + 10 UUIDs",
        border_color=EMERALD,
    )

    add_direct_link_bar(
        s8,
        0.38,
        6.34,
        12.57,
        0.78,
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

    ix, iy, iw, ih = add_panel_with_header(
        s9, 0.38, 1.24, 5.75, 3.24, "Protocole Live devant le Jury (M2 / M3 — 2 min)", EMERALD, border_color=EMERALD, border_pt=1.5, title_size=11.8
    )
    add_bullets(
        s9,
        ix,
        iy,
        iw,
        ih,
        [
            ("1. Upload PDF réel", "Compte sanae.benali@societe-ee.ma / 1234 → Onglet 5 → charger FAC-2026-2055_Societe_EE_Maintenance_HT.pdf."),
            ("2. Stockage & SHA-256", "Montrer le chemin /storage/societe-ee/{user_id}/{doc_id}.pdf et l'empreinte SHA-256 enregistrée."),
            ("3. 4 Tests PDF ciblés", "Cliquer « Exécuter les Tests PDF » (Intégrité, Structure/Anti-Scripts, Extraction, Conformité 09-08) → 4/4 PASS."),
            ("4. URL Signée & 403", "Télécharger PDF + Rapport via URL signée HMAC, puis cliquer « Tester Blocage /storage/... (403) »."),
        ],
        size=9.8,
        accent=EMERALD,
        cards=True,
    )

    ix, iy, iw, ih = add_panel_with_header(
        s9, 0.38, 4.58, 5.75, 1.68, "Utilité & Justification Technique (Coffre S3 + URL Présignée HMAC)", AMBER, bg_color=CARD_DEEP, border_color=AMBER, title_size=10.3, hdr_h=0.33
    )
    add_tech_rationale_list(
        s9,
        ix,
        iy,
        iw,
        ih,
        [
            (
                "Upload vérifié + Presigned URL",
                "Sécurise de bout en bout fichiers et rapports liés au triplet (document_id, user_id, company_id).",
                "Retenu en 2e test live car il démontre concrètement stockage isolé, cryptographie SHA-256/HMAC et conformité 09-08.",
            ),
        ],
        accent=SKY,
        size=9.6,
    )

    add_fitted_image_card(
        s9,
        hd["s09"],
        6.27,
        1.24,
        6.68,
        5.02,
        "Résultat attendu en direct : Rapport lié au triplet (doc, user, company), SHA-256, URL Signée & Blocage /storage/ (403)",
        border_color=EMERALD,
    )

    add_direct_link_bar(
        s9,
        0.38,
        6.34,
        12.57,
        0.78,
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

    ix, iy, iw, ih = add_panel_with_header(
        s10, 0.38, 1.24, 5.42, 2.48, "Preuves Observées sur Capture (Test Automatisé CL-5)", SKY, border_color=SKY, title_size=11.2, hdr_h=0.34
    )
    add_bullets(
        s10,
        ix,
        iy,
        iw,
        ih,
        [
            ("Provisionnement à chaud", "Création de Cabinet Audit C (cc-audit-01) via POST /api/v1/tenants/onboard sans redémarrage."),
            ("10 nouveaux UUIDs isolés", "Comptes @cabinet-audit-c.ma (Anis Boudali → Kenza El Mansouri) + rôles RBAC générés en 1,2 s."),
            ("Ressources & Isolation", "Namespace tenant-cabinet-audit-c, 3 buckets S3, HCL OpenTofu et blocage 403 immédiat vers societe-ee."),
        ],
        size=9.8,
        accent=SKY,
        cards=True,
    )

    ix, iy, iw, ih = add_panel_with_header(
        s10, 0.38, 3.82, 5.42, 2.44, "Utilité & Justification (Provisioning Déclaratif IaC)", AMBER, bg_color=CARD_DEEP, border_color=AMBER, title_size=10.8, hdr_h=0.33
    )
    add_tech_rationale_list(
        s10,
        ix,
        iy,
        iw,
        ih,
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
        size=9.5,
    )

    add_fitted_image_card(
        s10,
        hd["s10"],
        5.94,
        1.24,
        7.01,
        5.02,
        "Capture vérifiée : Cabinet Audit C « ONBOARDÉ EN LIVE » (tenant-cabinet-audit-c) + 10 comptes UUID générés",
        border_color=SKY,
    )

    add_direct_link_bar(
        s10,
        0.38,
        6.34,
        12.57,
        0.78,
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

    ix, iy, iw, ih = add_panel_with_header(
        s11, 0.38, 1.24, 5.25, 2.48, "Preuves Observées sur Capture (Société E&E)", VIOLET, border_color=VIOLET, title_size=11.2, hdr_h=0.34
    )
    add_bullets(
        s11,
        ix,
        iy,
        iw,
        ih,
        [
            ("Flux SSE cloisonné", "Commentaire « @Karim vérifié en temps réel via SSE » posté par sanae.benali@societe-ee.ma et poussé sans F5."),
            ("Séparation RBAC prouvée", "Clic « ✓ Valider compta » par Sanae (tenant_user) → rejet explicite RBAC HTTP 403."),
            ("Étanchéité inter-entreprises", "Le bus Pub/Sub SSE filtre par tenant_id : 0 événement visible chez Télécom A ou Restaurant B."),
        ],
        size=9.7,
        accent=VIOLET,
        cards=True,
    )

    ix, iy, iw, ih = add_panel_with_header(
        s11, 0.38, 3.82, 5.25, 2.44, "Utilité & Justification (SSE vs WebSocket / Polling)", AMBER, bg_color=CARD_DEEP, border_color=AMBER, title_size=10.8, hdr_h=0.33
    )
    add_tech_rationale_list(
        s11,
        ix,
        iy,
        iw,
        ih,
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
        size=9.4,
    )

    add_fitted_image_card(
        s11,
        hd["s11"],
        5.77,
        1.24,
        7.18,
        5.02,
        "Capture vérifiée (/demo Onglet 1) : Commentaire live SSE de Sanae + bannière rouge RBAC HTTP 403 (tenant_user bloqué)",
        border_color=VIOLET,
    )

    add_direct_link_bar(
        s11,
        0.38,
        6.34,
        12.57,
        0.78,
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

    ix, iy, iw, ih = add_panel_with_header(
        s12, 0.38, 1.24, 5.05, 3.04, "Matrice Option 1 Prouvée (Test CL-4)", VIOLET, border_color=VIOLET, title_size=11.4, hdr_h=0.34
    )
    add_bullets(
        s12,
        ix,
        iy,
        iw,
        ih,
        [
            ("Propriétaire (Sanae · E&E)", "Uploade, teste et télécharge ses propres PDF (HTTP 200)."),
            ("Superviseur (Karim · E&E)", "compliance_officer / finops_admin même société → audit & URL signée autorisés (HTTP 200)."),
            ("Collègue (Rachid · E&E)", "Autre tenant_user de la même société → PDF masqué & accès direct bloqué (HTTP 403)."),
            ("Autre société (Youssef · Télécom A)", "Imperméabilité cross-tenant totale sur PDF et rapports (HTTP 403)."),
        ],
        size=9.7,
        accent=VIOLET,
        cards=True,
    )

    ix, iy, iw, ih = add_panel_with_header(
        s12, 0.38, 4.38, 5.05, 1.88, "Utilité & Justification (Règle Option 1)", AMBER, bg_color=CARD_DEEP, border_color=AMBER, title_size=10.6, hdr_h=0.33
    )
    add_tech_rationale_list(
        s12,
        ix,
        iy,
        iw,
        ih,
        [
            (
                "Modèle Option 1 (Propriétaire + Superviseurs)",
                "Protège les pièces sensibles (paie, contrats) entre collègues tout en permettant l'audit DAF/DPO.",
                "Supérieur au partage ouvert interne (fuite intra-entreprise) et au silo individuel pur (audit conformité impossible).",
            ),
        ],
        accent=VIOLET,
        size=9.5,
    )

    add_fitted_image_card(
        s12,
        hd["s12"],
        5.57,
        1.24,
        7.38,
        5.02,
        "Capture vérifiée (/3d-cloud · CL-4 5/5 PASS) : Superviseur Karim (200) vs Collègue Rachid (403) vs Télécom A (403)",
        border_color=VIOLET,
    )

    add_direct_link_bar(
        s12,
        0.38,
        6.34,
        12.57,
        0.78,
        "Vérification optionnelle (Test CL-4 sur /3d-cloud)",
        f"{URL_CODESPACE}/3d-cloud",
        "Coffre PDF (/demo → Onglet 5)",
        f"{URL_CODESPACE}/demo",
        "Couvert par test_option1_strict_isolation_owner_and_company_supervisor_only (assertions 200 / 403 sur PDF et rapports JSON)",
        accent=VIOLET,
    )

    # =========================================================================
    # SLIDE 13 — 📸 TEST #6 (CAPTURE VÉRIFIÉE) : FINOPS FOCUS & NOISY NEIGHBOR
    # Disposition 2x2 en haut + 2 GRANDES CAPTURES PANORAMIQUES COTE A COTE EN BAS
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

    ix, iy, iw, ih = add_panel_with_header(
        s13, 0.38, 1.24, 12.57, 1.94, "Résultats Capturés + Choix FinOps", AMBER, border_color=AMBER, title_size=11.4, hdr_h=0.30
    )
    add_tech_rationale_grid_2x2(
        s13,
        ix,
        iy,
        iw,
        ih,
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
        size=9.0,
    )

    add_fitted_image_card(
        s13,
        hd["s13_finops"],
        0.38,
        3.25,
        5.84,
        3.01,
        "Onglet 2 : Right-Sizing 375m/398Mi + ILM -23,91 %",
        border_color=AMBER,
        caption_size=9.6,
        cap_h=0.36,
    )
    add_fitted_image_card(
        s13,
        hd["s13_noisy"],
        6.35,
        3.25,
        6.60,
        3.01,
        "Onglet 2 : Pic CPU → voisins ISOLATED_STABLE",
        border_color=SKY,
        caption_size=9.6,
        cap_h=0.36,
    )

    add_direct_link_bar(
        s13,
        0.38,
        6.34,
        12.57,
        0.78,
        "Vérification optionnelle (Tests CL-6 & CL-7 sur /3d-cloud)",
        f"{URL_CODESPACE}/3d-cloud",
        "Onglet 2 FinOps (/demo)",
        f"{URL_CODESPACE}/demo",
        "Dashboards Prometheus/Grafana CLIA 01–03 provisionnés dans observability/grafana/dashboards/ + règles PromQL finops-rules.yaml",
        accent=AMBER,
    )

    # =========================================================================
    # SLIDE 14 — 📸 TEST #7 (CAPTURE VÉRIFIÉE) : CHAOS 4/4, DLQ & /DRIFT
    # Disposition adaptee aux ratios : 2x2 SRE en haut-gauche, /drift panoramique
    # en bas-gauche (9.22 in), Chaos 4/4 portrait pleine hauteur a droite (5.02 in)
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

    ix, iy, iw, ih = add_panel_with_header(
        s14, 0.38, 1.24, 9.22, 2.22, "Résultats Capturés + Choix SRE & Résilience", EMERALD, border_color=EMERALD, title_size=11.4, hdr_h=0.30
    )
    add_tech_rationale_grid_2x2(
        s14,
        ix,
        iy,
        iw,
        ih,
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
    )

    add_fitted_image_card(
        s14,
        hd["s14_drift"],
        0.38,
        3.54,
        9.22,
        2.72,
        "Capture live (/drift) : 6 métriques Cloud (KS + PSI) — Statut STABLE",
        border_color=SKY,
        caption_size=9.5,
        cap_h=0.36,
        light_bezel=True,
    )
    add_fitted_image_card(
        s14,
        hd["s14_chaos"],
        9.74,
        1.24,
        3.21,
        5.02,
        "Capture : Chaos 4/4 PASS (0 % perte DLQ)",
        border_color=EMERALD,
        caption_size=9.1,
        cap_h=0.38,
    )

    add_direct_link_bar(
        s14,
        0.38,
        6.34,
        12.57,
        0.78,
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

    ix, iy, iw, ih = add_panel_with_header(
        s15, 0.38, 1.24, 4.65, 5.02, "Techniques DevSecOps : Utilité & Choix", VIOLET, border_color=VIOLET, title_size=11.4
    )
    add_tech_rationale_list(
        s15,
        ix,
        iy,
        iw,
        ih,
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
        size=9.1,
    )

    add_fitted_image_card(
        s15,
        hd["s15_gh"],
        5.17,
        1.24,
        3.92,
        5.02,
        "Capture GitHub Actions : 5 jobs DevSecOps verts (0 CVE)",
        border_color=EMERALD,
        caption_size=9.2,
        cap_h=0.42,
        light_bezel=True,
    )
    add_fitted_image_card(
        s15,
        hd["s15_jira"],
        9.23,
        1.24,
        3.72,
        5.02,
        "Capture Jira Cloud (CLIA) : 32 / 32 items Done",
        border_color=VIOLET,
        caption_size=9.2,
        cap_h=0.42,
        light_bezel=True,
    )

    add_direct_link_bar(
        s15,
        0.38,
        6.34,
        12.57,
        0.78,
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

    tbl_shape = s16.shapes.add_table(7, 4, Inches(0.38), Inches(1.24), Inches(12.57), Inches(5.00))
    tbl = tbl_shape.table
    col_widths = [2.52, 3.63, 5.02, 1.40]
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
        cell.fill.fore_color.rgb = RGBColor(30, 24, 52)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.09)
        cell.margin_right = Inches(0.09)
        cell.margin_top = Inches(0.04)
        cell.margin_bottom = Inches(0.04)
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if c == 3 else PP_ALIGN.LEFT
        r = p.add_run()
        r.text = htxt
        r.font.name = FONT_NAME
        r.font.size = Pt(10.3)
        r.font.bold = True
        r.font.color.rgb = ROSE if c == 0 else (EMERALD if c == 2 else (AMBER if c == 3 else SKY))

    for r_idx, row_vals in enumerate(rows, start=1):
        bg_c = CARD_BG if r_idx % 2 == 1 else CARD_ITEM
        for c, val in enumerate(row_vals):
            cell = tbl.cell(r_idx, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_c
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.09)
            cell.margin_right = Inches(0.09)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c == 3 else PP_ALIGN.LEFT
            p.line_spacing = 1.09
            run = p.add_run()
            run.text = val
            run.font.name = FONT_NAME
            run.font.size = Pt(9.45)
            run.font.bold = c in (0, 3)
            if c == 0:
                run.font.color.rgb = TEXT_MAIN
            elif c == 1:
                run.font.color.rgb = RGBColor(216, 226, 240)
            elif c == 2:
                run.font.color.rgb = TEXT_BODY
            else:
                run.font.color.rgb = ROSE if "P1" in val else (AMBER if "P2" in val else SKY)

    add_direct_link_bar(
        s16,
        0.38,
        6.34,
        12.57,
        0.78,
        "Portail Live Cloud (2 Tests Directs)",
        f"{URL_CODESPACE}/demo",
        "Studio 3D Cloud (8/8 PASS)",
        f"{URL_CODESPACE}/3d-cloud",
        f"Bilan V1 : 0,00 € · 41/41 TDD · 4/4 Chaos · 5 Jobs CI Verts · Merci pour votre attention — Place aux questions ! ({URL_GITHUB})",
        accent=EMERALD,
    )

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    return OUT_PPTX


if __name__ == "__main__":
    out = build_presentation()
    print(f"[OK] Presentation Cloud Computing (16 slides HD) generee : {out} ({out.stat().st_size:,} octets)")
