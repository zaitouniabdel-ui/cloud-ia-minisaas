"""Genere les exports bureautiques synchronises (.docx et .pdf) du Rapport Final CLIA v3.0.

Lit docs/RAPPORT_FINAL_CLOUD_COMPUTING.md et produit :
1. docs/RAPPORT_FINAL_CLOUD_COMPUTING.docx (OOXML Microsoft Word complet : page de garde,
   en-tetes/pieds de page avec champs PAGE/NUMPAGES, styles H1/H2/H3, tableaux avec
   tblHeader/cantSplit, encadres, code inline et 9 figures haute resolution embarquees).
2. docs/RAPPORT_FINAL_CLOUD_COMPUTING.pdf (HTML imprime A4 Portrait via Chrome headless,
   pagination automatique Page X / Y, zero ligne coupee et memes 9 figures).

Usage :
    python scripts/generate_final_report.py
"""

from __future__ import annotations

import html
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path
from typing import Any

from lxml import etree
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
MD_PATH = DOCS_DIR / "RAPPORT_FINAL_CLOUD_COMPUTING.md"
OUT_DOCX = DOCS_DIR / "RAPPORT_FINAL_CLOUD_COMPUTING.docx"
OUT_PDF = DOCS_DIR / "RAPPORT_FINAL_CLOUD_COMPUTING.pdf"

# OOXML namespaces
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC_NS = "http://schemas.openxmlformats.org/drawingml/2006/picture"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
CP_NS = "http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
DC_NS = "http://purl.org/dc/elements/1.1/"
DCTERMS_NS = "http://purl.org/dc/terms/"
XSI_NS = "http://www.w3.org/2001/XMLSchema-instance"

W = f"{{{W_NS}}}"
R = f"{{{R_NS}}}"
WP = f"{{{WP_NS}}}"
A = f"{{{A_NS}}}"
PIC = f"{{{PIC_NS}}}"

# Palette academique / ingenierie
C_NAVY = "0F172A"
C_OCEAN = "0284C7"
C_INDIGO = "3730A3"
C_SLATE = "334155"
C_TEXT = "1E293B"
C_MUTED = "64748B"
C_BORDER = "CBD5E1"
C_ROW_ALT = "F8FAFC"
C_CODE_BG = "EEF2FF"
C_CODE_FG = "312E81"
C_CALLOUT_BG = "F0F9FF"
C_EMERALD = "059669"


# =============================================================================
# 1. PARSEUR MARKDOWN STRUCTURE
# =============================================================================
def parse_markdown_blocks(md_text: str) -> list[dict[str, Any]]:
    """Parse le Markdown en blocs structures (headings, tables, lists, quotes, images, paragraphs)."""
    lines = md_text.splitlines()
    blocks: list[dict[str, Any]] = []
    i = 0
    n = len(lines)

    while i < n:
        raw = lines[i]
        s = raw.strip()

        if not s or s == "---":
            i += 1
            continue

        # Image: ![alt](path)
        m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", s)
        if m_img:
            caption = ""
            if i + 1 < n and not lines[i + 1].strip():
                j = i + 2
            else:
                j = i + 1
            if j < n:
                m_cap = re.match(r"^\*([^*].*)\*$", lines[j].strip())
                if m_cap and ("Figure" in m_cap.group(1) or "Fig." in m_cap.group(1)):
                    caption = m_cap.group(1).strip()
                    i = j
            blocks.append({"type": "image", "alt": m_img.group(1), "src": m_img.group(2), "caption": caption})
            i += 1
            continue

        # Headings (# .. ####)
        m_h = re.match(r"^(#{1,4})\s+(.+)$", s)
        if m_h:
            blocks.append({"type": "heading", "level": len(m_h.group(1)), "text": m_h.group(2).strip()})
            i += 1
            continue

        # Blockquote (> ...)
        if s.startswith(">"):
            q_lines = []
            while i < n and lines[i].strip().startswith(">"):
                q_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            blocks.append({"type": "quote", "text": " ".join(q_lines)})
            continue

        # Markdown Table
        if s.startswith("|") and s.endswith("|") and i + 1 < n and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip()):
            headers = [c.strip() for c in s.strip("|").split("|")]
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                while len(cells) < len(headers):
                    cells.append("")
                rows.append(cells[: len(headers)])
                i += 1
            blocks.append({"type": "table", "headers": headers, "rows": rows})
            continue

        # Unordered or Ordered List (with clean nested sub-items)
        if re.match(r"^([-*]|\d+\.)\s+", s):
            ordered = bool(re.match(r"^\d+\.\s+", s))
            items: list[dict[str, Any]] = []
            while i < n:
                raw_li = lines[i]
                cur = raw_li.strip()
                if not cur:
                    break
                is_indented = raw_li.startswith("  ") or raw_li.startswith("\t")
                m_sub = re.match(r"^[-*]\s+(.+)$", cur) if is_indented else None
                m_top = re.match(r"^(?:[-*]|\d+\.)\s+(.+)$", cur) if not is_indented else None
                if m_sub and items:
                    items[-1]["subs"].append(m_sub.group(1).strip())
                    i += 1
                elif m_top:
                    items.append({"text": m_top.group(1).strip(), "subs": []})
                    i += 1
                else:
                    break
            blocks.append({"type": "list", "ordered": ordered, "items": items})
            continue

        # Normal paragraph (coalesce consecutive plain lines)
        p_lines = [s]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt == "---"
                or nxt.startswith("#")
                or nxt.startswith(">")
                or nxt.startswith("![")
                or (nxt.startswith("|") and nxt.endswith("|"))
                or re.match(r"^([-*]|\d+\.)\s+", nxt)
            ):
                break
            p_lines.append(nxt)
            i += 1
        blocks.append({"type": "paragraph", "text": " ".join(p_lines)})

    return blocks


def clean_math(text: str) -> str:
    """Convertit les expressions LaTeX simples en Unicode propre pour DOCX & HTML."""
    replacements = {
        r"$p_{\max} < 0,80$": "p_max < 0,80",
        r"$p_{\max}<0,80$": "p_max < 0,80",
        r"$H_{\text{norm}} > 0,45$": "H_norm > 0,45",
        r"$H_{\text{norm}}>0,45$": "H_norm > 0,45",
        r"\$": "$",
    }
    out = text
    for k, v in replacements.items():
        out = out.replace(k, v)
    return out


def tokenize_inline(text: str) -> list[tuple[str, str]]:
    """Decoupe un texte Markdown inline en jetons propres (protege d'abord le code `...`)."""
    text = clean_math(text)
    # Strip markdown links [label](url) -> label
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", text)

    # 1. Stash code spans first so '*' inside `values-*.yaml`, `!*:latest`, `test_*.py` never breaks bold/italic
    code_spans: list[str] = []

    def _stash_code(m: re.Match[str]) -> str:
        idx = len(code_spans)
        code_spans.append(m.group(1))
        return f"\x00C{idx}\x00"

    protected = re.sub(r"`([^`]+)`", _stash_code, text)

    def _expand_codes(chunk: str, normal_kind: str, code_kind: str) -> list[tuple[str, str]]:
        out: list[tuple[str, str]] = []
        p = 0
        for cm in re.finditer(r"\x00C(\d+)\x00", chunk):
            if cm.start() > p:
                out.append((normal_kind, chunk[p : cm.start()]))
            out.append((code_kind, code_spans[int(cm.group(1))]))
            p = cm.end()
        if p < len(chunk):
            out.append((normal_kind, chunk[p:]))
        return out

    def _parse_italic_layer(chunk: str, base_kind: str, ital_kind: str, code_kind: str) -> list[tuple[str, str]]:
        out: list[tuple[str, str]] = []
        p = 0
        for im in re.finditer(r"\*([^*]+)\*", chunk):
            if im.start() > p:
                out.extend(_expand_codes(chunk[p : im.start()], base_kind, code_kind))
            out.extend(_expand_codes(im.group(1), ital_kind, code_kind))
            p = im.end()
        if p < len(chunk):
            out.extend(_expand_codes(chunk[p:], base_kind, code_kind))
        return out

    # 2. Parse bold (**...**) cleanly even when ending with *** (italic* + bold**)
    tokens: list[tuple[str, str]] = []
    pos = 0
    for bm in re.finditer(r"\*\*(.+?)\*\*(?!\*)", protected):
        if bm.start() > pos:
            tokens.extend(_parse_italic_layer(protected[pos : bm.start()], "text", "italic", "code"))
        tokens.extend(_parse_italic_layer(bm.group(1), "bold", "bold_italic", "bold_code"))
        pos = bm.end()
    if pos < len(protected):
        tokens.extend(_parse_italic_layer(protected[pos:], "text", "italic", "code"))
    return tokens


# =============================================================================
# 2. GENERATEUR MICROSOFT WORD (.DOCX OOXML NATIF)
# =============================================================================
def _el(tag: str, attrib: dict[str, str] | None = None, text: str | None = None) -> etree._Element:
    e = etree.Element(tag, attrib or {})
    if text is not None:
        e.text = text
    return e


def _sub(parent: etree._Element, tag: str, attrib: dict[str, str] | None = None, text: str | None = None) -> etree._Element:
    e = etree.SubElement(parent, tag, attrib or {})
    if text is not None:
        e.text = text
    return e


def _add_run(
    p: etree._Element,
    text: str,
    *,
    bold: bool = False,
    italic: bool = False,
    size_half_pt: int = 19,
    color: str = C_TEXT,
    font: str = "Segoe UI",
    shading_fill: str | None = None,
) -> etree._Element:
    r = _sub(p, f"{W}r")
    rpr = _sub(r, f"{W}rPr")
    _sub(rpr, f"{W}rFonts", {f"{W}ascii": font, f"{W}hAnsi": font, f"{W}cs": font})
    if bold:
        _sub(rpr, f"{W}b")
    if italic:
        _sub(rpr, f"{W}i")
    _sub(rpr, f"{W}color", {f"{W}val": color})
    _sub(rpr, f"{W}sz", {f"{W}val": str(size_half_pt)})
    _sub(rpr, f"{W}szCs", {f"{W}val": str(size_half_pt)})
    if shading_fill:
        _sub(rpr, f"{W}shd", {f"{W}val": "clear", f"{W}color": "auto", f"{W}fill": shading_fill})
    t = _sub(r, f"{W}t", text=text)
    if text.startswith(" ") or text.endswith(" ") or "  " in text:
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    return r


def _add_inline_runs(
    p: etree._Element,
    text: str,
    *,
    base_size: int = 19,
    base_color: str = C_TEXT,
    force_bold: bool = False,
    force_italic: bool = False,
    code_size: int | None = None,
    code_bg: str | None = C_CODE_BG,
    code_fg: str = C_CODE_FG,
) -> None:
    csz = code_size if code_size is not None else max(15, base_size - 2)
    for kind, val in tokenize_inline(text):
        if kind == "code":
            _add_run(p, f" {val} ", bold=force_bold, italic=force_italic, size_half_pt=csz, color=code_fg, font="Consolas", shading_fill=code_bg)
        elif kind == "bold_code":
            _add_run(p, f" {val} ", bold=True, italic=force_italic, size_half_pt=csz, color=code_fg, font="Consolas", shading_fill=code_bg)
        elif kind == "bold":
            _add_run(p, val, bold=True, italic=force_italic, size_half_pt=base_size, color=C_NAVY if base_color == C_TEXT else base_color)
        elif kind == "bold_italic":
            _add_run(p, val, bold=True, italic=True, size_half_pt=base_size, color=C_NAVY if base_color == C_TEXT else base_color)
        elif kind == "italic":
            _add_run(p, val, bold=force_bold, italic=True, size_half_pt=base_size, color=C_SLATE if base_color == C_TEXT else base_color)
        else:
            _add_run(p, val, bold=force_bold, italic=force_italic, size_half_pt=base_size, color=base_color)


def _add_p(
    body: etree._Element,
    *,
    style: str | None = None,
    space_before: int = 0,
    space_after: int = 100,
    line: int = 264,
    align: str | None = None,
    keep_next: bool = False,
    page_break_before: bool = False,
    left_indent: int = 0,
    shading_fill: str | None = None,
    left_border: tuple[str, int] | None = None,
    bottom_border: tuple[str, int] | None = None,
) -> etree._Element:
    p = _sub(body, f"{W}p")
    ppr = _sub(p, f"{W}pPr")
    if style:
        _sub(ppr, f"{W}pStyle", {f"{W}val": style})
    if keep_next:
        _sub(ppr, f"{W}keepNext")
    if page_break_before:
        _sub(ppr, f"{W}pageBreakBefore")
    if left_border or bottom_border:
        pbdr = _sub(ppr, f"{W}pBdr")
        if left_border:
            _sub(pbdr, f"{W}left", {f"{W}val": "single", f"{W}sz": str(left_border[1]), f"{W}space": "10", f"{W}color": left_border[0]})
        if bottom_border:
            _sub(pbdr, f"{W}bottom", {f"{W}val": "single", f"{W}sz": str(bottom_border[1]), f"{W}space": "4", f"{W}color": bottom_border[0]})
    if shading_fill:
        _sub(ppr, f"{W}shd", {f"{W}val": "clear", f"{W}color": "auto", f"{W}fill": shading_fill})
    _sub(ppr, f"{W}spacing", {f"{W}before": str(space_before), f"{W}after": str(space_after), f"{W}line": str(line), f"{W}lineRule": "auto"})
    if left_indent:
        _sub(ppr, f"{W}ind", {f"{W}left": str(left_indent)})
    if align:
        _sub(ppr, f"{W}jc", {f"{W}val": align})
    return p


def _add_table_docx(
    body: etree._Element,
    headers: list[str],
    rows: list[list[str]],
    col_weights: list[float] | None = None,
) -> None:
    total_twips = 9750  # ~17.2 cm usable width on A4 with 1.9 cm margins
    n_cols = len(headers)
    if col_weights is None:
        if n_cols == 2:
            col_weights = [0.27, 0.73]
        elif n_cols == 3:
            col_weights = [0.26, 0.30, 0.44]
        elif n_cols == 4:
            # Check if technology justification table or limits table
            h0 = headers[0].lower()
            if "technologie" in h0 or "domaine" in h0:
                col_weights = [0.20, 0.28, 0.20, 0.32]
            elif "difficulté" in headers[1].lower():
                col_weights = [0.06, 0.24, 0.32, 0.38]
            else:
                col_weights = [0.22, 0.28, 0.28, 0.22]
        elif n_cols == 5:
            col_weights = [0.18, 0.24, 0.17, 0.27, 0.14]
        elif n_cols == 8:
            col_weights = [0.16, 0.11, 0.10, 0.12, 0.12, 0.11, 0.13, 0.15]
        else:
            col_weights = [1.0 / n_cols] * n_cols

    widths = [int(round(total_twips * w)) for w in col_weights]
    widths[-1] += total_twips - sum(widths)

    tbl = _sub(body, f"{W}tbl")
    tblpr = _sub(tbl, f"{W}tblPr")
    _sub(tblpr, f"{W}tblW", {f"{W}w": str(total_twips), f"{W}type": "dxa"})
    _sub(tblpr, f"{W}tblLayout", {f"{W}type": "fixed"})
    borders = _sub(tblpr, f"{W}tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        _sub(borders, f"{W}{side}", {f"{W}val": "single", f"{W}sz": "4", f"{W}space": "0", f"{W}color": C_BORDER})
    cell_mar = _sub(tblpr, f"{W}tblCellMar")
    for side, val in (("top", 70), ("bottom", 70), ("left", 100), ("right", 100)):
        _sub(cell_mar, f"{W}{side}", {f"{W}w": str(val), f"{W}type": "dxa"})

    grid = _sub(tbl, f"{W}tblGrid")
    for cw in widths:
        _sub(grid, f"{W}gridCol", {f"{W}w": str(cw)})

    # Header row
    tr_h = _sub(tbl, f"{W}tr")
    trpr_h = _sub(tr_h, f"{W}trPr")
    _sub(trpr_h, f"{W}tblHeader")
    _sub(trpr_h, f"{W}cantSplit")
    hdr_sz = 16 if n_cols >= 6 else 17
    for c_idx, htxt in enumerate(headers):
        tc = _sub(tr_h, f"{W}tc")
        tcpr = _sub(tc, f"{W}tcPr")
        _sub(tcpr, f"{W}tcW", {f"{W}w": str(widths[c_idx]), f"{W}type": "dxa"})
        _sub(tcpr, f"{W}shd", {f"{W}val": "clear", f"{W}color": "auto", f"{W}fill": C_NAVY})
        _sub(tcpr, f"{W}vAlign", {f"{W}val": "center"})
        p = _add_p(tc, space_before=0, space_after=0, line=230)
        _add_inline_runs(p, htxt, base_size=hdr_sz, base_color="FFFFFF", force_bold=True, code_size=max(14, hdr_sz - 1), code_bg="1E293B", code_fg="BAE6FD")

    # Body rows
    body_sz = 15 if n_cols >= 6 else 17
    for r_idx, rvals in enumerate(rows):
        tr = _sub(tbl, f"{W}tr")
        trpr = _sub(tr, f"{W}trPr")
        _sub(trpr, f"{W}cantSplit")
        bg = C_ROW_ALT if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(rvals):
            tc = _sub(tr, f"{W}tc")
            tcpr = _sub(tc, f"{W}tcPr")
            _sub(tcpr, f"{W}tcW", {f"{W}w": str(widths[c_idx]), f"{W}type": "dxa"})
            _sub(tcpr, f"{W}shd", {f"{W}val": "clear", f"{W}color": "auto", f"{W}fill": bg})
            _sub(tcpr, f"{W}vAlign", {f"{W}val": "top"})
            p = _add_p(tc, space_before=0, space_after=0, line=235)
            _add_inline_runs(p, val, base_size=body_sz, base_color=C_TEXT, code_size=max(14, body_sz - 2))

    # Spacer paragraph after table
    _add_p(body, space_before=0, space_after=80, line=200)


def _add_picture_docx(
    body: etree._Element,
    img_path: Path,
    rid: str,
    docpr_id: int,
    caption: str,
    max_width_in: float = 6.35,
    max_height_in: float = 3.85,
) -> None:
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    w_in = max_width_in
    h_in = w_in / ratio
    if h_in > max_height_in:
        h_in = max_height_in
        w_in = h_in * ratio

    cx = int(round(w_in * 914400))
    cy = int(round(h_in * 914400))

    p = _add_p(body, space_before=100, space_after=40, align="center", keep_next=bool(caption))
    r = _sub(p, f"{W}r")
    drawing = _sub(r, f"{W}drawing")
    inline = _sub(drawing, f"{WP}inline", {"distT": "0", "distB": "0", "distL": "0", "distR": "0"})
    _sub(inline, f"{WP}extent", {"cx": str(cx), "cy": str(cy)})
    _sub(inline, f"{WP}effectExtent", {"l": "0", "t": "0", "r": "0", "b": "0"})
    _sub(inline, f"{WP}docPr", {"id": str(docpr_id), "name": img_path.name})
    cnv = _sub(inline, f"{WP}cNvGraphicFramePr")
    _sub(cnv, f"{A}graphicFrameLocks", {"noChangeAspect": "1"})

    graphic = _sub(inline, f"{A}graphic")
    gdata = _sub(graphic, f"{A}graphicData", {"uri": PIC_NS})
    pic = _sub(gdata, f"{PIC}pic")
    nvpic = _sub(pic, f"{PIC}nvPicPr")
    _sub(nvpic, f"{PIC}cNvPr", {"id": str(docpr_id), "name": img_path.name})
    _sub(nvpic, f"{PIC}cNvPicPr")

    blipfill = _sub(pic, f"{PIC}blipFill")
    _sub(blipfill, f"{A}blip", {f"{R}embed": rid})
    stretch = _sub(blipfill, f"{A}stretch")
    _sub(stretch, f"{A}fillRect")

    sppr = _sub(pic, f"{PIC}spPr")
    xfrm = _sub(sppr, f"{A}xfrm")
    _sub(xfrm, f"{A}off", {"x": "0", "y": "0"})
    _sub(xfrm, f"{A}ext", {"cx": str(cx), "cy": str(cy)})
    prst = _sub(sppr, f"{A}prstGeom", {"prst": "rect"})
    _sub(prst, f"{A}avLst")
    ln = _sub(sppr, f"{A}ln", {"w": "9525"})
    sfill = _sub(ln, f"{A}solidFill")
    _sub(sfill, f"{A}srgbClr", {"val": C_BORDER})

    if caption:
        pc = _add_p(body, space_before=0, space_after=140, align="center", line=230)
        _add_inline_runs(pc, caption, base_size=16, base_color=C_MUTED, force_italic=True)


def _build_styles_xml() -> bytes:
    styles = _el(f"{W}styles", nsmap={"w": W_NS}) if False else etree.Element(f"{W}styles", nsmap={"w": W_NS})
    # Default font Segoe UI 9.5pt
    doc_def = _sub(styles, f"{W}docDefaults")
    rpr_def = _sub(_sub(doc_def, f"{W}rPrDefault"), f"{W}rPr")
    _sub(rpr_def, f"{W}rFonts", {f"{W}ascii": "Segoe UI", f"{W}hAnsi": "Segoe UI", f"{W}cs": "Segoe UI"})
    _sub(rpr_def, f"{W}sz", {f"{W}val": "19"})
    _sub(rpr_def, f"{W}szCs", {f"{W}val": "19"})
    _sub(rpr_def, f"{W}color", {f"{W}val": C_TEXT})

    # Normal style
    st_n = _sub(styles, f"{W}style", {f"{W}type": "paragraph", f"{W}default": "1", f"{W}styleId": "Normal"})
    _sub(st_n, f"{W}name", {f"{W}val": "Normal"})

    heading_specs = [
        ("Heading1", "heading 1", 0, 28, C_NAVY, 240, 100),
        ("Heading2", "heading 2", 1, 23, C_OCEAN, 200, 80),
        ("Heading3", "heading 3", 2, 20, C_INDIGO, 150, 60),
    ]
    for sid, sname, lvl, sz, col, sb, sa in heading_specs:
        st = _sub(styles, f"{W}style", {f"{W}type": "paragraph", f"{W}styleId": sid})
        _sub(st, f"{W}name", {f"{W}val": sname})
        _sub(st, f"{W}basedOn", {f"{W}val": "Normal"})
        _sub(st, f"{W}next", {f"{W}val": "Normal"})
        ppr = _sub(st, f"{W}pPr")
        _sub(ppr, f"{W}keepNext")
        _sub(ppr, f"{W}outlineLvl", {f"{W}val": str(lvl)})
        _sub(ppr, f"{W}spacing", {f"{W}before": str(sb), f"{W}after": str(sa)})
        rpr = _sub(st, f"{W}rPr")
        _sub(rpr, f"{W}b")
        _sub(rpr, f"{W}color", {f"{W}val": col})
        _sub(rpr, f"{W}sz", {f"{W}val": str(sz)})
        _sub(rpr, f"{W}szCs", {f"{W}val": str(sz)})

    return etree.tostring(styles, xml_declaration=True, encoding="UTF-8", standalone=True)


def _build_header_xml() -> bytes:
    hdr = etree.Element(f"{W}hdr", nsmap={"w": W_NS})
    p = _add_p(hdr, space_before=0, space_after=40, align="right", bottom_border=(C_BORDER, 4))
    _add_run(p, "CLIA Mini-SaaS · Rapport Final Cloud Computing (S3) — Version 3.0", italic=True, size_half_pt=15, color=C_MUTED)
    return etree.tostring(hdr, xml_declaration=True, encoding="UTF-8", standalone=True)


def _build_footer_xml() -> bytes:
    ftr = etree.Element(f"{W}ftr", nsmap={"w": W_NS})
    p = _add_p(ftr, space_before=40, space_after=0, align="center")
    pbdr = _sub(p.find(f"{W}pPr"), f"{W}pBdr")
    _sub(pbdr, f"{W}top", {f"{W}val": "single", f"{W}sz": "4", f"{W}space": "4", f"{W}color": C_BORDER})
    _add_run(p, "Équipe M1–M4 · Architecture Cloud-Native, Zero-Trust, FinOps & IA Bi-Modale  |  Page ", size_half_pt=15, color=C_MUTED)
    for fld in ("PAGE", " / ", "NUMPAGES"):
        if fld == " / ":
            _add_run(p, " / ", size_half_pt=15, color=C_MUTED)
        else:
            r1 = _sub(p, f"{W}r")
            _sub(r1, f"{W}fldChar", {f"{W}fldCharType": "begin"})
            r2 = _sub(p, f"{W}r")
            _sub(r2, f"{W}instrText", {"{http://www.w3.org/XML/1998/namespace}space": "preserve"}, text=f" {fld} ")
            r3 = _sub(p, f"{W}r")
            _sub(r3, f"{W}fldChar", {f"{W}fldCharType": "separate"})
            _add_run(p, "1", bold=True, size_half_pt=15, color=C_NAVY)
            r4 = _sub(p, f"{W}r")
            _sub(r4, f"{W}fldChar", {f"{W}fldCharType": "end"})
    return etree.tostring(ftr, xml_declaration=True, encoding="UTF-8", standalone=True)


def _build_core_xml() -> bytes:
    core = etree.Element(f"{{{CP_NS}}}coreProperties", nsmap={"cp": CP_NS, "dc": DC_NS, "dcterms": DCTERMS_NS, "xsi": XSI_NS})
    _sub(core, f"{{{DC_NS}}}title", text="Rapport Final Cloud Computing — CLIA Mini-SaaS (v3.0)")
    _sub(core, f"{{{DC_NS}}}creator", text="Équipe CLIA (M1–M4)")
    _sub(core, f"{{{DC_NS}}}subject", text="Cloud Computing Multi-Tenant, Zero-Trust, IaC OpenTofu, Kyverno, S3, FinOps & IA Bi-Modale")
    _sub(core, f"{{{DCTERMS_NS}}}created", {f"{{{XSI_NS}}}type": "dcterms:W3CDTF"}, text="2026-12-22T22:00:00Z")
    _sub(core, f"{{{DCTERMS_NS}}}modified", {f"{{{XSI_NS}}}type": "dcterms:W3CDTF"}, text="2026-12-22T22:00:00Z")
    return etree.tostring(core, xml_declaration=True, encoding="UTF-8", standalone=True)


def _add_cover_page_docx(body: etree._Element, meta_table: dict[str, Any] | None) -> None:
    # Dark Navy Banner Table (full width)
    tbl = _sub(body, f"{W}tbl")
    tblpr = _sub(tbl, f"{W}tblPr")
    _sub(tblpr, f"{W}tblW", {f"{W}w": "9750", f"{W}type": "dxa"})
    _sub(tblpr, f"{W}tblLayout", {f"{W}type": "fixed"})
    cm = _sub(tblpr, f"{W}tblCellMar")
    for side, val in (("top", 240), ("bottom", 240), ("left", 260), ("right", 260)):
        _sub(cm, f"{W}{side}", {f"{W}w": str(val), f"{W}type": "dxa"})
    grid = _sub(tbl, f"{W}tblGrid")
    _sub(grid, f"{W}gridCol", {f"{W}w": "9750"})
    tr = _sub(tbl, f"{W}tr")
    _sub(_sub(tr, f"{W}trPr"), f"{W}cantSplit")
    tc = _sub(tr, f"{W}tc")
    tcpr = _sub(tc, f"{W}tcPr")
    _sub(tcpr, f"{W}tcW", {f"{W}w": "9750", f"{W}type": "dxa"})
    _sub(tcpr, f"{W}shd", {f"{W}val": "clear", f"{W}color": "auto", f"{W}fill": C_NAVY})
    bdr = _sub(tcpr, f"{W}tcBorders")
    _sub(bdr, f"{W}bottom", {f"{W}val": "single", f"{W}sz": "24", f"{W}space": "0", f"{W}color": C_OCEAN})

    p_tag = _add_p(tc, space_before=0, space_after=80)
    _add_run(p_tag, "MODULE CLOUD COMPUTING (SEMESTRE 3)  ·  RAPPORT FINAL D'INGÉNIERIE", bold=True, size_half_pt=17, color="7DD3FC")

    p_t = _add_p(tc, space_before=40, space_after=100, line=280)
    _add_run(p_t, "CLIA Mini-SaaS : Plateforme Collaborative Multi-Locataires Cloud-Native", bold=True, size_half_pt=40, color="FFFFFF")

    p_sub = _add_p(tc, space_before=0, space_after=40, line=260)
    _add_run(
        p_sub,
        "Architecture Bridge-Silo (k3d · OpenTofu · Kyverno), Sécurité Zero-Trust (Keycloak · FORCE RLS · Coffre PDF HMAC), "
        "Collaboration SSE, IA Bi-Modale (Deep Learning ONNX INT8 & Machine Learning FinOps FOCUS) et Résilience Chaos 4/4",
        size_half_pt=20,
        color="CBD5E1",
    )

    _add_p(body, space_before=120, space_after=60)

    # 4 KPI Cards Row
    ktbl = _sub(body, f"{W}tbl")
    ktpr = _sub(ktbl, f"{W}tblPr")
    _sub(ktpr, f"{W}tblW", {f"{W}w": "9750", f"{W}type": "dxa"})
    _sub(ktpr, f"{W}tblLayout", {f"{W}type": "fixed"})
    kb = _sub(ktpr, f"{W}tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        _sub(kb, f"{W}{side}", {f"{W}val": "single", f"{W}sz": "6", f"{W}space": "0", f"{W}color": C_BORDER})
    kcm = _sub(ktpr, f"{W}tblCellMar")
    for side, val in (("top", 100), ("bottom", 100), ("left", 100), ("right", 100)):
        _sub(kcm, f"{W}{side}", {f"{W}w": str(val), f"{W}type": "dxa"})
    kpi_widths = (2438, 2437, 2438, 2437)
    kgrid = _sub(ktbl, f"{W}tblGrid")
    for kw in kpi_widths:
        _sub(kgrid, f"{W}gridCol", {f"{W}w": str(kw)})
    ktr = _sub(ktbl, f"{W}tr")
    _sub(_sub(ktr, f"{W}trPr"), f"{W}cantSplit")
    kpis = [
        ("0,00 €", "Budget Cloud réel\n100 % OSS & Free Tiers", C_EMERALD),
        ("≤ 3,50 Go", "Limites Helm (6 charts)\nsur k3d 3 nœuds", C_OCEAN),
        ("41 / 41", "Tests TDD & E2E PASS\n+ 4/4 Chaos · 0 CVE", C_INDIGO),
        ("8 / 8 PASS", "Studios 3D Live\n/3d-cloud & /3d", "D97706"),
    ]
    for (val, lbl, col), kw in zip(kpis, kpi_widths):
        ktc = _sub(ktr, f"{W}tc")
        ktcpr = _sub(ktc, f"{W}tcPr")
        _sub(ktcpr, f"{W}tcW", {f"{W}w": str(kw), f"{W}type": "dxa"})
        _sub(ktcpr, f"{W}shd", {f"{W}val": "clear", f"{W}color": "auto", f"{W}fill": C_ROW_ALT})
        pv = _add_p(ktc, space_before=0, space_after=20, align="center")
        _add_run(pv, val, bold=True, size_half_pt=28, color=col)
        pl = _add_p(ktc, space_before=0, space_after=0, align="center", line=220)
        _add_run(pl, lbl, size_half_pt=15, color=C_SLATE)

    _add_p(body, space_before=160, space_after=80)

    # Fiche signaletique table on Cover Page
    if meta_table is not None:
        p_meta = _add_p(body, space_before=40, space_after=80, keep_next=True)
        _add_run(p_meta, "FICHE SIGNALÉTIQUE DU PROJET", bold=True, size_half_pt=19, color=C_OCEAN)
        _add_table_docx(body, meta_table["headers"], meta_table["rows"], col_weights=[0.28, 0.72])

    # Footer note on cover page
    p_cov = _add_p(body, space_before=240, space_after=0, align="center")
    _add_run(
        p_cov,
        "Décembre 2026 — Version 3.0-FINAL · Utilité et justification technique à tous les niveaux de la pile Cloud Computing",
        italic=True,
        size_half_pt=17,
        color=C_MUTED,
    )


def build_docx(blocks: list[dict[str, Any]]) -> Path:
    doc = etree.Element(f"{W}document", nsmap={"w": W_NS, "r": R_NS, "wp": WP_NS, "a": A_NS, "pic": PIC_NS})
    body = _sub(doc, f"{W}body")

    # Extract cover metadata table (first table before Résumé Exécutif)
    meta_table = None
    content_blocks: list[dict[str, Any]] = []
    skipped_top_h = 0
    for b in blocks:
        if meta_table is None and b["type"] == "heading" and skipped_top_h < 2:
            skipped_top_h += 1
            continue
        if meta_table is None and b["type"] == "table":
            meta_table = b
            continue
        content_blocks.append(b)

    _add_cover_page_docx(body, meta_table)

    rels: list[tuple[str, str, str]] = [
        ("rId1", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles", "styles.xml"),
        ("rId2", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/header", "header1.xml"),
        ("rId3", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer", "footer1.xml"),
    ]
    media_files: list[tuple[str, Path]] = []
    next_rid = 4
    docpr_id = 10
    first_content_block = True

    for b in content_blocks:
        btype = b["type"]

        if btype == "heading":
            lvl = b["level"]
            txt = clean_math(b["text"])
            # Major sections (## 1..8) start nicely with bottom accent bar; force page break after cover
            pb = first_content_block or (lvl == 2 and bool(re.match(r"^[1345678]\.\s", txt)))
            first_content_block = False
            if lvl == 2:
                p = _add_p(
                    body,
                    style="Heading1",
                    space_before=180,
                    space_after=100,
                    keep_next=True,
                    page_break_before=pb,
                    bottom_border=(C_OCEAN, 10),
                )
                _add_inline_runs(p, txt, base_size=26, base_color=C_NAVY, force_bold=True, code_size=22)
            elif lvl == 3:
                p = _add_p(body, style="Heading2", space_before=180, space_after=70, keep_next=True)
                _add_inline_runs(p, txt, base_size=22, base_color=C_OCEAN, force_bold=True, code_size=19)
            else:
                p = _add_p(body, style="Heading3", space_before=140, space_after=50, keep_next=True)
                _add_inline_runs(p, txt, base_size=20, base_color=C_INDIGO, force_bold=True, code_size=18)

        elif btype == "paragraph":
            p = _add_p(body, space_before=0, space_after=90, line=260, align="both", page_break_before=first_content_block)
            first_content_block = False
            _add_inline_runs(p, b["text"], base_size=19, base_color=C_TEXT)

        elif btype == "quote":
            p = _add_p(
                body,
                space_before=70,
                space_after=110,
                line=260,
                left_indent=220,
                shading_fill=C_CALLOUT_BG,
                left_border=(C_OCEAN, 18),
                page_break_before=first_content_block,
            )
            first_content_block = False
            _add_inline_runs(p, b["text"], base_size=19, base_color=C_NAVY)

        elif btype == "list":
            ordered = b["ordered"]
            for idx_item, item in enumerate(b["items"], start=1):
                p = _add_p(
                    body,
                    space_before=0,
                    space_after=48,
                    line=250,
                    left_indent=320,
                    page_break_before=first_content_block,
                )
                first_content_block = False
                prefix = f"{idx_item}. " if ordered else "▸ "
                _add_run(p, prefix, bold=True, size_half_pt=19, color=C_OCEAN)
                _add_inline_runs(p, item["text"], base_size=19, base_color=C_TEXT)
                for sub_txt in item["subs"]:
                    ps = _add_p(body, space_before=0, space_after=36, line=240, left_indent=620)
                    _add_run(ps, "• ", bold=True, size_half_pt=18, color=C_MUTED)
                    _add_inline_runs(ps, sub_txt, base_size=18, base_color=C_SLATE)

        elif btype == "table":
            first_content_block = False
            _add_table_docx(body, b["headers"], b["rows"])

        elif btype == "image":
            img_path = (DOCS_DIR / b["src"]).resolve()
            if not img_path.exists():
                raise FileNotFoundError(f"Figure introuvable : {img_path}")
            rid = f"rId{next_rid}"
            next_rid += 1
            media_name = f"media/image_{next_rid}{img_path.suffix.lower()}"
            rels.append((rid, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image", media_name))
            media_files.append((f"word/{media_name}", img_path))
            _add_picture_docx(body, img_path, rid, docpr_id, b["caption"])
            docpr_id += 1

    # Section Properties (A4 Portrait, margins 1.9cm, different first page header/footer)
    sect = _sub(body, f"{W}sectPr")
    _sub(sect, f"{W}headerReference", {f"{W}type": "default", f"{R}id": "rId2"})
    _sub(sect, f"{W}footerReference", {f"{W}type": "default", f"{R}id": "rId3"})
    _sub(sect, f"{W}pgSz", {f"{W}w": "11906", f"{W}h": "16838"})
    _sub(sect, f"{W}pgMar", {f"{W}top": "1080", f"{W}right": "1078", f"{W}bottom": "1080", f"{W}left": "1078", f"{W}header": "540", f"{W}footer": "540", f"{W}gutter": "0"})
    _sub(sect, f"{W}titlePg")

    # Package Relationships & Content Types
    pkg_rels = etree.Element("Relationships", nsmap={None: REL_NS})
    _sub(pkg_rels, "Relationship", {"Id": "rId1", "Type": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument", "Target": "word/document.xml"})
    _sub(pkg_rels, "Relationship", {"Id": "rId2", "Type": "http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties", "Target": "docProps/core.xml"})

    doc_rels = etree.Element("Relationships", nsmap={None: REL_NS})
    for rid, rtype, target in rels:
        _sub(doc_rels, "Relationship", {"Id": rid, "Type": rtype, "Target": target})

    ct = etree.Element("Types", nsmap={None: CT_NS})
    _sub(ct, "Default", {"Extension": "rels", "ContentType": "application/vnd.openxmlformats-package.relationships+xml"})
    _sub(ct, "Default", {"Extension": "xml", "ContentType": "application/xml"})
    _sub(ct, "Default", {"Extension": "png", "ContentType": "image/png"})
    _sub(ct, "Default", {"Extension": "jpg", "ContentType": "image/jpeg"})
    _sub(ct, "Override", {"PartName": "/word/document.xml", "ContentType": "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"})
    _sub(ct, "Override", {"PartName": "/word/styles.xml", "ContentType": "application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"})
    _sub(ct, "Override", {"PartName": "/word/header1.xml", "ContentType": "application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"})
    _sub(ct, "Override", {"PartName": "/word/footer1.xml", "ContentType": "application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"})
    _sub(ct, "Override", {"PartName": "/docProps/core.xml", "ContentType": "application/vnd.openxmlformats-package.core-properties+xml"})

    with zipfile.ZipFile(OUT_DOCX, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", etree.tostring(ct, xml_declaration=True, encoding="UTF-8", standalone=True))
        zf.writestr("_rels/.rels", etree.tostring(pkg_rels, xml_declaration=True, encoding="UTF-8", standalone=True))
        zf.writestr("docProps/core.xml", _build_core_xml())
        zf.writestr("word/document.xml", etree.tostring(doc, xml_declaration=True, encoding="UTF-8", standalone=True))
        zf.writestr("word/styles.xml", _build_styles_xml())
        zf.writestr("word/header1.xml", _build_header_xml())
        zf.writestr("word/footer1.xml", _build_footer_xml())
        zf.writestr("word/_rels/document.xml.rels", etree.tostring(doc_rels, xml_declaration=True, encoding="UTF-8", standalone=True))
        for arc_name, src_path in media_files:
            zf.write(src_path, arc_name)

    return OUT_DOCX


# =============================================================================
# 3. GENERATEUR HTML -> PDF (A4 PORTRAIT CHROME HEADLESS)
# =============================================================================
def fmt_html_inline(text: str) -> str:
    parts = []
    for kind, val in tokenize_inline(text):
        esc = html.escape(val)
        if kind == "code":
            parts.append(f"<code>{esc}</code>")
        elif kind == "bold_code":
            parts.append(f"<strong><code>{esc}</code></strong>")
        elif kind == "bold":
            parts.append(f"<strong>{esc}</strong>")
        elif kind == "bold_italic":
            parts.append(f"<strong><em>{esc}</em></strong>")
        elif kind == "italic":
            parts.append(f"<em>{esc}</em>")
        else:
            parts.append(esc)
    return "".join(parts)


def build_pdf_html(blocks: list[dict[str, Any]]) -> str:
    meta_table = None
    content_blocks: list[dict[str, Any]] = []
    skipped_top_h = 0
    for b in blocks:
        if meta_table is None and b["type"] == "heading" and skipped_top_h < 2:
            skipped_top_h += 1
            continue
        if meta_table is None and b["type"] == "table":
            meta_table = b
            continue
        content_blocks.append(b)

    meta_rows_html = ""
    if meta_table:
        meta_rows_html = "".join(
            f"<tr><td class='meta-k'>{fmt_html_inline(r[0])}</td><td class='meta-v'>{fmt_html_inline(r[1])}</td></tr>"
            for r in meta_table["rows"]
        )

    body_parts: list[str] = []
    for b in content_blocks:
        t = b["type"]
        if t == "heading":
            lvl = b["level"]
            txt = fmt_html_inline(b["text"])
            raw_t = b["text"]
            cls = "sec-break" if (lvl == 2 and bool(re.match(r"^[1345678]\.\s", raw_t))) else ""
            tag = f"h{min(4, lvl)}"
            body_parts.append(f"<{tag} class='{cls}'>{txt}</{tag}>")
        elif t == "paragraph":
            body_parts.append(f"<p>{fmt_html_inline(b['text'])}</p>")
        elif t == "quote":
            body_parts.append(f"<blockquote>{fmt_html_inline(b['text'])}</blockquote>")
        elif t == "list":
            tag = "ol" if b["ordered"] else "ul"
            li_parts = []
            for it in b["items"]:
                sub_html = ""
                if it["subs"]:
                    sub_lis = "".join(f"<li>{fmt_html_inline(st)}</li>" for st in it["subs"])
                    sub_html = f"<ul class='sub-list'>{sub_lis}</ul>"
                li_parts.append(f"<li>{fmt_html_inline(it['text'])}{sub_html}</li>")
            body_parts.append(f"<{tag}>{''.join(li_parts)}</{tag}>")
        elif t == "table":
            n_cols = len(b["headers"])
            tcls = "dense-tbl" if n_cols >= 6 else "std-tbl"
            ths = "".join(f"<th>{fmt_html_inline(h)}</th>" for h in b["headers"])
            trs = []
            for r_idx, row in enumerate(b["rows"]):
                tds = "".join(f"<td>{fmt_html_inline(c)}</td>" for c in row)
                trs.append(f"<tr class='{'alt' if r_idx % 2 == 1 else ''}'>{tds}</tr>")
            body_parts.append(f"<table class='{tcls}'><thead><tr>{ths}</tr></thead><tbody>{''.join(trs)}</tbody></table>")
        elif t == "image":
            img_path = (DOCS_DIR / b["src"]).resolve()
            uri = img_path.as_uri()
            cap = f"<figcaption>{fmt_html_inline(b['caption'])}</figcaption>" if b["caption"] else ""
            body_parts.append(f"<figure><img src='{uri}' alt='{html.escape(b['alt'])}' />{cap}</figure>")

    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8" />
  <title>CLIA Mini-SaaS — Rapport Final Cloud Computing (v3.0)</title>
  <style>
    @page {{
      size: A4 portrait;
      margin: 16mm 14mm 16mm 14mm;
      @top-right {{
        content: "CLIA Mini-SaaS · Rapport Final Cloud Computing (S3) — v3.0";
        font-family: "Segoe UI", system-ui, sans-serif;
        font-size: 7.5pt;
        color: #64748b;
      }}
      @bottom-left {{
        content: "Équipe M1–M4 · Architecture Cloud-Native, Zero-Trust, FinOps & IA Bi-Modale";
        font-family: "Segoe UI", system-ui, sans-serif;
        font-size: 7.5pt;
        color: #64748b;
      }}
      @bottom-right {{
        content: "Page " counter(page) " / " counter(pages);
        font-family: "Segoe UI", system-ui, sans-serif;
        font-size: 8pt;
        font-weight: 700;
        color: #0f172a;
      }}
    }}
    @page :first {{
      margin: 14mm 14mm 14mm 14mm;
      @top-right {{ content: none; }}
      @bottom-left {{ content: none; }}
      @bottom-right {{ content: none; }}
    }}

    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
      color: #1e293b;
      font-size: 9.2pt;
      line-height: 1.45;
      -webkit-print-color-adjust: exact;
      print-color-adjust: exact;
    }}

    /* Cover Page */
    .cover {{
      page-break-after: always;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      min-height: 266mm;
    }}
    .cover-hero {{
      background: linear-gradient(135deg, #0b1120 0%, #0f172a 55%, #0c4a6e 100%);
      color: #f8fafc;
      border-radius: 10px;
      padding: 26px 26px 24px 26px;
      border-bottom: 5px solid #0284c7;
    }}
    .cover-tag {{
      display: inline-block;
      background: rgba(56, 189, 248, 0.22);
      border: 1px solid rgba(56, 189, 248, 0.55);
      color: #7dd3fc;
      font-size: 8pt;
      font-weight: 800;
      letter-spacing: 0.08em;
      padding: 4px 10px;
      border-radius: 999px;
      text-transform: uppercase;
      margin-bottom: 12px;
    }}
    .cover-hero h1 {{
      margin: 0 0 10px 0;
      font-size: 21pt;
      line-height: 1.18;
      font-weight: 800;
      color: #ffffff;
    }}
    .cover-hero p {{
      margin: 0;
      font-size: 9.8pt;
      line-height: 1.48;
      color: #cbd5e1;
    }}
    .cover-hero strong {{ color: #ffffff; font-weight: 700; }}
    .cover-hero em {{ color: #e2e8f0; }}
    .cover-hero code {{
      background: rgba(56, 189, 248, 0.20);
      color: #e0f2fe;
      border: 1px solid rgba(56, 189, 248, 0.45);
    }}
    ul.sub-list {{
      margin: 3px 0 4px 0;
      padding-left: 18px;
      list-style-type: disc;
      color: #334155;
      font-size: 8.8pt;
    }}
    .cover-kpis {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 9px;
      margin: 16px 0;
    }}
    .ckpi {{
      background: #f8fafc;
      border: 1px solid #cbd5e1;
      border-top: 3px solid #0284c7;
      border-radius: 7px;
      padding: 10px 8px;
      text-align: center;
    }}
    .ckpi .v {{ font-size: 13.5pt; font-weight: 800; color: #0f172a; }}
    .ckpi .l {{ font-size: 7.4pt; color: #475569; margin-top: 3px; line-height: 1.25; }}
    .meta-title {{
      font-size: 9.5pt;
      font-weight: 800;
      color: #0284c7;
      letter-spacing: 0.05em;
      text-transform: uppercase;
      margin: 6px 0 6px 0;
    }}
    table.meta-tbl {{
      width: 100%;
      border-collapse: collapse;
      border: 1px solid #cbd5e1;
      font-size: 8.6pt;
    }}
    table.meta-tbl td {{
      padding: 7px 10px;
      border-bottom: 1px solid #e2e8f0;
      vertical-align: top;
    }}
    table.meta-tbl td.meta-k {{
      width: 28%;
      background: #f1f5f9;
      font-weight: 700;
      color: #0f172a;
      border-right: 1px solid #cbd5e1;
    }}
    .cover-foot {{
      margin-top: 18px;
      padding-top: 10px;
      border-top: 1px solid #cbd5e1;
      text-align: center;
      font-size: 8.4pt;
      color: #64748b;
      font-style: italic;
    }}

    /* Headings */
    h2 {{
      font-size: 13.2pt;
      font-weight: 800;
      color: #0f172a;
      border-bottom: 2px solid #0284c7;
      padding-bottom: 4px;
      margin: 18px 0 9px 0;
      break-after: avoid;
      page-break-after: avoid;
    }}
    h2.sec-break {{
      page-break-before: always;
      margin-top: 0;
    }}
    h3 {{
      font-size: 10.8pt;
      font-weight: 800;
      color: #0284c7;
      margin: 14px 0 6px 0;
      break-after: avoid;
      page-break-after: avoid;
    }}
    h4 {{
      font-size: 9.8pt;
      font-weight: 700;
      color: #3730a3;
      margin: 10px 0 5px 0;
      break-after: avoid;
      page-break-after: avoid;
    }}

    p {{
      margin: 0 0 8px 0;
      text-align: justify;
    }}
    blockquote {{
      margin: 8px 0 11px 0;
      padding: 9px 12px;
      background: #f0f9ff;
      border-left: 4px solid #0284c7;
      border-radius: 0 6px 6px 0;
      color: #0f172a;
      font-size: 9pt;
      break-inside: avoid;
    }}
    ul, ol {{
      margin: 4px 0 10px 0;
      padding-left: 18px;
    }}
    li {{
      margin-bottom: 4px;
      text-align: justify;
    }}
    code {{
      font-family: "Consolas", "Cascadia Mono", ui-monospace, monospace;
      font-size: 8pt;
      background: #eef2ff;
      color: #312e81;
      padding: 0.5px 3.5px;
      border-radius: 3px;
      border: 1px solid #e0e7ff;
    }}
    strong {{ color: #0f172a; }}

    /* Tables */
    table.std-tbl, table.dense-tbl {{
      width: 100%;
      border-collapse: collapse;
      margin: 7px 0 12px 0;
      border: 1px solid #cbd5e1;
      font-size: 8.1pt;
      line-height: 1.35;
      table-layout: fixed;
    }}
    table.dense-tbl {{ font-size: 7.2pt; }}
    thead {{ display: table-header-group; }}
    thead th {{
      background: #0f172a;
      color: #ffffff;
      font-weight: 700;
      text-align: left;
      padding: 6px 7px;
      border-right: 1px solid #334155;
      word-wrap: break-word;
    }}
    thead th:last-child {{ border-right: none; }}
    thead th code {{
      background: rgba(56, 189, 248, 0.20);
      color: #e0f2fe;
      border-color: rgba(56, 189, 248, 0.40);
    }}
    tbody tr {{ break-inside: avoid; page-break-inside: avoid; }}
    tbody tr.alt {{ background: #f8fafc; }}
    tbody td {{
      padding: 5.5px 7px;
      vertical-align: top;
      border-bottom: 1px solid #e2e8f0;
      border-right: 1px solid #e2e8f0;
      word-wrap: break-word;
      overflow-wrap: break-word;
    }}
    tbody td:last-child {{ border-right: none; }}

    /* Figures */
    figure {{
      margin: 10px 0 12px 0;
      padding: 7px;
      background: #f8fafc;
      border: 1px solid #cbd5e1;
      border-radius: 6px;
      text-align: center;
      break-inside: avoid;
      page-break-inside: avoid;
    }}
    figure img {{
      max-width: 100%;
      max-height: 98mm;
      height: auto;
      width: auto;
      border-radius: 4px;
      border: 1px solid #e2e8f0;
    }}
    figcaption {{
      margin-top: 5px;
      font-size: 7.9pt;
      color: #475569;
      font-style: italic;
      line-height: 1.3;
    }}
  </style>
</head>
<body>
  <div class="cover">
    <div>
      <div class="cover-hero">
        <div class="cover-tag">Module Cloud Computing (Semestre 3) · Rapport Final d'Ingénierie</div>
        <h1>CLIA Mini-SaaS : Plateforme Collaborative Multi-Locataires Cloud-Native</h1>
        <p>
          Conception, déploiement et gouvernance d'une architecture <strong>Bridge-Silo</strong> (<code>k3d</code> · <code>OpenTofu</code> · <code>Kyverno</code>),
          sécurité <strong>Zero-Trust</strong> (<code>Keycloak</code> · <code>PostgreSQL 16 FORCE RLS</code> · <strong>Coffre PDF HMAC Option 1</strong>),
          collaboration temps réel <code>SSE</code>, <strong>IA Bi-Modale</strong> (<em>Deep Learning</em> <code>ONNX INT8</code> &amp; <em>Machine Learning FinOps FOCUS</em>) et résilience <strong>Chaos 4/4</strong>.
        </p>
      </div>

      <div class="cover-kpis">
        <div class="ckpi" style="border-top-color:#059669;"><div class="v" style="color:#059669;">0,00 €</div><div class="l">Budget Cloud réel<br/>100 % OSS &amp; Free Tiers</div></div>
        <div class="ckpi" style="border-top-color:#0284c7;"><div class="v" style="color:#0284c7;">&le; 3,50 Go</div><div class="l">Limites Helm (6 charts)<br/>sur k3d 3 nœuds</div></div>
        <div class="ckpi" style="border-top-color:#4f46e5;"><div class="v" style="color:#4f46e5;">41 / 41</div><div class="l">Tests TDD &amp; E2E PASS<br/>+ 4/4 Chaos · 0 CVE</div></div>
        <div class="ckpi" style="border-top-color:#d97706;"><div class="v" style="color:#d97706;">8 / 8 PASS</div><div class="l">Studios 3D Live<br/>/3d-cloud &amp; /3d</div></div>
      </div>

      <div class="meta-title">Fiche Signalétique du Projet</div>
      <table class="meta-tbl">
        <tbody>{meta_rows_html}</tbody>
      </table>
    </div>

    <div class="cover-foot">
      Décembre 2026 — Version 3.0-FINAL · Utilité et justification pertinente de chaque technologie à tous les niveaux de la pile Cloud Computing
    </div>
  </div>

  <main>
    {''.join(body_parts)}
  </main>
</body>
</html>
"""


def render_pdf(html_content: str) -> Path:
    chrome_candidates = [
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    ]
    browser = next((p for p in chrome_candidates if p.exists()), None)
    if browser is None:
        raise FileNotFoundError("Chrome/Edge introuvable pour l'export PDF.")

    with tempfile.TemporaryDirectory(prefix="clia_report_") as tmp:
        tmp_dir = Path(tmp)
        html_file = tmp_dir / "report.html"
        pdf_file = tmp_dir / "report.pdf"
        prof_dir = tmp_dir / "profile"
        html_file.write_text(html_content, encoding="utf-8")

        cmd = [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            f"--user-data-dir={prof_dir}",
            f"--print-to-pdf={pdf_file}",
            "--no-pdf-header-footer",
            html_file.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=False)
        if res.returncode != 0 or not pdf_file.exists():
            raise RuntimeError(f"Echec Chrome PDF (rc={res.returncode}): {res.stderr[:400]}")
        OUT_PDF.write_bytes(pdf_file.read_bytes())

    return OUT_PDF


def main() -> None:
    md_text = MD_PATH.read_text(encoding="utf-8")
    blocks = parse_markdown_blocks(md_text)
    n_imgs = sum(1 for b in blocks if b["type"] == "image")
    n_tbls = sum(1 for b in blocks if b["type"] == "table")
    print(f"[Report] Parsed {len(blocks)} blocks ({n_tbls} tables, {n_imgs} figures)")

    docx_path = build_docx(blocks)
    print(f"[OK] DOCX genere : {docx_path} ({docx_path.stat().st_size:,} octets)")

    html_content = build_pdf_html(blocks)
    pdf_path = render_pdf(html_content)
    print(f"[OK] PDF genere  : {pdf_path} ({pdf_path.stat().st_size:,} octets)")


if __name__ == "__main__":
    main()
