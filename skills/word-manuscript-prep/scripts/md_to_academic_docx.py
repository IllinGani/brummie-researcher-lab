#!/usr/bin/env python3
"""Zero-dependency Markdown-to-Academic-Word (.docx) converter for Brummie Researcher Lab.

Converts structured Markdown (headings, cohesive paragraphs, inline bold/italic/code,
bullet/numbered lists, callout blockquotes, and pipe tables) into a publication-grade
A4 UK-English Microsoft Word (.docx) document with semantic Word headings, three-line
academic tables, and deterministic ZIP output.

Usage:
  python3 md_to_academic_docx.py input.md output.docx --preset brief
  python3 md_to_academic_docx.py chapter.md chapter.docx --preset manuscript --subtitle "PhD Draft"
"""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from xml.sax.saxutils import escape


NAVY = "12344D"
SUB_NAVY = "1E3A5F"
TEAL = "14B8A6"
SLATE = "475569"
BODY_TEXT = "1E293B"
HDR_BG = "F1F5F9"
ALT_BG = "F8FAFC"
CALLOUT_BG = "F0FDFA"

PRESETS: Dict[str, Dict[str, int | str]] = {
    "brief": {
        "font": "Arial",
        "body_hp": 19,       # 9.5 pt (half-points)
        "table_hp": 17,      # 8.5 pt
        "h1_hp": 27,         # 13.5 pt
        "h2_hp": 21,         # 10.5 pt
        "h3_hp": 19,         # 9.5 pt
        "line_spacing": 276, # 1.15x
        "para_after": 90,
        "margin_tb": 860,    # ~1.52 cm
        "margin_lr": 907,    # ~1.60 cm
    },
    "manuscript": {
        "font": "Calibri",
        "body_hp": 22,       # 11 pt
        "table_hp": 19,      # 9.5 pt
        "h1_hp": 30,         # 15 pt
        "h2_hp": 24,         # 12 pt
        "h3_hp": 22,         # 11 pt
        "line_spacing": 360, # 1.5x
        "para_after": 120,
        "margin_tb": 1440,   # 2.54 cm (1 inch)
        "margin_lr": 1440,   # 2.54 cm (1 inch)
    },
    "thesis": {
        "font": "Calibri",
        "body_hp": 23,       # 11.5 pt
        "table_hp": 19,      # 9.5 pt
        "h1_hp": 32,         # 16 pt (Chapter heading)
        "h2_hp": 26,         # 13 pt (Section heading)
        "h3_hp": 23,         # 11.5 pt (Subsection heading)
        "line_spacing": 360, # 1.5x UK PhD thesis spacing
        "para_after": 120,
        "margin_tb": 1440,   # 2.54 cm top/bottom
        "margin_left": 2268, # 4.00 cm UK PhD binding left margin
        "margin_right": 1440,# 2.54 cm right margin
    },
}

INLINE_TOKEN_RE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\^\[?[0-9,\-–\s]+\]?\^)")


def _xml_text(text: str) -> str:
    return escape(text, {'"': "&quot;", "'": "&apos;"})


def _render_inline_runs(
    text: str,
    font: str,
    size_hp: int,
    color: str = BODY_TEXT,
    base_bold: bool = False,
    base_italic: bool = False,
) -> str:
    parts = INLINE_TOKEN_RE.split(text)
    out: List[str] = []
    for part in parts:
        if not part:
            continue
        bold = base_bold
        italic = base_italic
        superscript = False
        use_font = font
        run_color = color
        val = part
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            bold = True
            val = part[2:-2]
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            italic = True
            val = part[1:-1]
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            use_font = "Courier New"
            run_color = SUB_NAVY
            val = part[1:-1]
        elif part.startswith("^") and part.endswith("^") and len(part) > 2:
            superscript = True
            val = part[1:-1]

        rpr = [
            f'<w:rFonts w:ascii="{use_font}" w:hAnsi="{use_font}" w:cs="{use_font}"/>',
            f'<w:sz w:val="{size_hp}"/><w:szCs w:val="{size_hp}"/>',
            f'<w:color w:val="{run_color}"/>',
            '<w:lang w:val="en-GB"/>',
        ]
        if bold:
            rpr.append("<w:b/>")
        if italic:
            rpr.append("<w:i/>")
        if superscript:
            rpr.append('<w:vertAlign w:val="superscript"/>')
        out.append(
            f'<w:r><w:rPr>{"".join(rpr)}</w:rPr><w:t xml:space="preserve">{_xml_text(val)}</w:t></w:r>'
        )
    return "".join(out)


def _make_paragraph(
    text: str,
    cfg: Dict[str, int | str],
    style_id: Optional[str] = None,
    space_before: int = 0,
    space_after: Optional[int] = None,
    size_hp: Optional[int] = None,
    color: str = BODY_TEXT,
    bold: bool = False,
    italic: bool = False,
    keep_next: bool = False,
    bottom_border_color: Optional[str] = None,
    callout: bool = False,
    indent_left: int = 0,
    hanging: int = 0,
) -> str:
    font = str(cfg["font"])
    sz = size_hp if size_hp is not None else int(cfg["body_hp"])
    after = space_after if space_after is not None else int(cfg["para_after"])
    line = int(cfg["line_spacing"])

    ppr: List[str] = []
    if style_id:
        ppr.append(f'<w:pStyle w:val="{style_id}"/>')
    if keep_next:
        ppr.append("<w:keepNext/>")
    ppr.append(f'<w:spacing w:before="{space_before}" w:after="{after}" w:line="{line}" w:lineRule="auto"/>')
    if indent_left or hanging:
        hang_attr = f' w:hanging="{hanging}"' if hanging else ""
        ppr.append(f'<w:ind w:left="{indent_left}"{hang_attr}/>')
    if bottom_border_color:
        ppr.append(
            f'<w:pBdr><w:bottom w:val="single" w:sz="12" w:space="4" w:color="{bottom_border_color}"/></w:pBdr>'
        )
    if callout:
        ppr.append(
            f'<w:pBdr><w:left w:val="single" w:sz="18" w:space="8" w:color="{TEAL}"/></w:pBdr>'
            f'<w:shd w:val="clear" w:color="auto" w:fill="{CALLOUT_BG}"/>'
        )
        if not indent_left:
            ppr.append('<w:ind w:left="180" w:right="120"/>')

    runs = _render_inline_runs(text, font, sz, color=color, base_bold=bold, base_italic=italic)
    return f'<w:p><w:pPr>{"".join(ppr)}</w:pPr>{runs}</w:p>'


def _make_three_line_table(
    headers: List[str],
    rows: List[List[str]],
    cfg: Dict[str, int | str],
    content_width_twips: int,
) -> str:
    ncols = max(1, len(headers))
    # Compute smart proportional widths from content lengths (clamped cleanly)
    weights: List[float] = []
    for ci in range(ncols):
        max_len = len(headers[ci]) if ci < len(headers) else 8
        for r in rows:
            if ci < len(r):
                max_len = max(max_len, min(60, len(r[ci])))
        weights.append(max(10.0, float(max_len)))
    total_w = sum(weights)
    col_widths = [max(900, int(content_width_twips * (w / total_w))) for w in weights]
    diff = content_width_twips - sum(col_widths)
    col_widths[-1] += diff

    font = str(cfg["font"])
    t_sz = int(cfg["table_hp"])

    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in col_widths)
    tbl_pr = (
        f'<w:tblPr>'
        f'<w:tblW w:w="{content_width_twips}" w:type="dxa"/>'
        f'<w:tblLayout w:type="fixed"/>'
        f'<w:tblBorders>'
        f'<w:top w:val="single" w:sz="10" w:space="0" w:color="{NAVY}"/>'
        f'<w:bottom w:val="single" w:sz="10" w:space="0" w:color="{NAVY}"/>'
        f'<w:left w:val="none"/><w:right w:val="none"/>'
        f'<w:insideH w:val="none"/><w:insideV w:val="none"/>'
        f'</w:tblBorders>'
        f'<w:tblCellMar>'
        f'<w:top w:w="70" w:type="dxa"/><w:bottom w:w="70" w:type="dxa"/>'
        f'<w:left w:w="95" w:type="dxa"/><w:right w:w="95" w:type="dxa"/>'
        f'</w:tblCellMar>'
        f'</w:tblPr>'
    )

    def make_row(cells: List[str], is_header: bool, shade: Optional[str]) -> str:
        trpr = "<w:trPr><w:cantSplit/>" + ("<w:tblHeader/>" if is_header else "") + "</w:trPr>"
        tcs: List[str] = []
        for ci in range(ncols):
            txt = cells[ci].strip() if ci < len(cells) else ""
            w = col_widths[ci]
            tc_bdr = (
                f'<w:tcBorders><w:bottom w:val="single" w:sz="8" w:space="0" w:color="{NAVY}"/></w:tcBorders>'
                if is_header
                else ""
            )
            shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{shade}"/>' if shade else ""
            runs = _render_inline_runs(
                txt,
                font,
                t_sz,
                color=NAVY if is_header else BODY_TEXT,
                base_bold=is_header,
            )
            p = f'<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="252" w:lineRule="auto"/></w:pPr>{runs}</w:p>'
            tcs.append(f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{tc_bdr}{shd}</w:tcPr>{p}</w:tc>')
        return f"<w:tr>{trpr}{''.join(tcs)}</w:tr>"

    tr_xml = [make_row(headers, is_header=True, shade=HDR_BG)]
    for idx, r in enumerate(rows):
        tr_xml.append(make_row(r, is_header=False, shade=ALT_BG if idx % 2 == 1 else None))

    spacer = '<w:p><w:pPr><w:spacing w:before="0" w:after="80"/></w:pPr></w:p>'
    return f"<w:tbl>{tbl_pr}<w:tblGrid>{grid}</w:tblGrid>{''.join(tr_xml)}</w:tbl>{spacer}"


def _is_table_sep(line: str) -> bool:
    s = line.strip()
    if "|" not in s:
        return False
    cells = [c.strip() for c in s.strip("|").split("|")]
    return bool(cells) and all(re.match(r"^:?-{2,}:?$", c) for c in cells)


def _split_table_row(line: str) -> List[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def parse_markdown_to_blocks(
    md_text: str,
    cfg: Dict[str, int | str],
    content_width_twips: int,
    subtitle: Optional[str] = None,
) -> Tuple[str, int]:
    """Convert Markdown text into OOXML body elements. Returns (xml_body, emdash_count)."""
    lines = md_text.replace("\r\n", "\n").split("\n")
    emdash_count = md_text.count("\u2014")
    blocks: List[str] = []
    i = 0
    saw_h1 = False

    while i < len(lines):
        raw = lines[i]
        s = raw.strip()

        if not s:
            i += 1
            continue

        # Ignore horizontal rule lines cleanly
        if re.match(r"^([-*_])\1{2,}$", s):
            i += 1
            continue

        # Headings
        if s.startswith("# "):
            title_txt = s[2:].strip()
            has_sub = bool(subtitle and not saw_h1)
            blocks.append(
                _make_paragraph(
                    title_txt,
                    cfg,
                    style_id="Heading1",
                    space_before=0 if not saw_h1 else 180,
                    space_after=40 if has_sub else 110,
                    size_hp=int(cfg["h1_hp"]),
                    color=NAVY,
                    bold=True,
                    keep_next=True,
                    bottom_border_color=None if has_sub else TEAL,
                )
            )
            if has_sub and subtitle:
                blocks.append(
                    _make_paragraph(
                        subtitle,
                        cfg,
                        space_before=0,
                        space_after=110,
                        size_hp=int(cfg["table_hp"]),
                        color=SLATE,
                        italic=True,
                        bottom_border_color=TEAL,
                    )
                )
            saw_h1 = True
            i += 1
            continue

        if s.startswith("## "):
            blocks.append(
                _make_paragraph(
                    s[3:].strip(),
                    cfg,
                    style_id="Heading2",
                    space_before=150,
                    space_after=55,
                    size_hp=int(cfg["h2_hp"]),
                    color=NAVY,
                    bold=True,
                    keep_next=True,
                )
            )
            i += 1
            continue

        if s.startswith("### "):
            blocks.append(
                _make_paragraph(
                    s[4:].strip(),
                    cfg,
                    style_id="Heading3",
                    space_before=110,
                    space_after=40,
                    size_hp=int(cfg["h3_hp"]),
                    color=SUB_NAVY,
                    bold=True,
                    keep_next=True,
                )
            )
            i += 1
            continue

        # Markdown Table
        if "|" in s and i + 1 < len(lines) and _is_table_sep(lines[i + 1]):
            headers = _split_table_row(s)
            i += 2
            trows: List[List[str]] = []
            while i < len(lines) and "|" in lines[i].strip() and lines[i].strip():
                trows.append(_split_table_row(lines[i]))
                i += 1
            blocks.append(_make_three_line_table(headers, trows, cfg, content_width_twips))
            continue

        # Blockquote
        if s.startswith("> "):
            q_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            blocks.append(
                _make_paragraph(
                    " ".join(q_lines),
                    cfg,
                    space_before=40,
                    space_after=90,
                    color=SUB_NAVY,
                    callout=True,
                )
            )
            continue

        # Bullet list item
        bm = re.match(r"^[-*]\s+(.+)$", s)
        if bm:
            blocks.append(
                _make_paragraph(
                    f"•  {bm.group(1).strip()}",
                    cfg,
                    space_before=0,
                    space_after=45,
                    indent_left=320,
                    hanging=180,
                )
            )
            i += 1
            continue

        # Numbered list item
        nm = re.match(r"^(\d+\.)\s+(.+)$", s)
        if nm:
            blocks.append(
                _make_paragraph(
                    f"{nm.group(1)}  {nm.group(2).strip()}",
                    cfg,
                    space_before=0,
                    space_after=45,
                    indent_left=360,
                    hanging=220,
                )
            )
            i += 1
            continue

        # Regular paragraph (merge consecutive plain text lines)
        p_lines = [s]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith("#")
                or nxt.startswith(">")
                or re.match(r"^[-*]\s+", nxt)
                or re.match(r"^\d+\.\s+", nxt)
                or re.match(r"^([-*_])\1{2,}$", nxt)
                or ("|" in nxt and i + 1 < len(lines) and _is_table_sep(lines[i + 1]))
            ):
                break
            p_lines.append(nxt)
            i += 1

        para_text = " ".join(p_lines)
        # Detect table/figure/box captions (including chapter-numbered Table 7.1 / Figure 7.2) or footnotes cleanly
        is_caption = bool(re.match(r"^\*{0,2}(Table|Figure|Box)\s+\d+(?:\.\d+)?[\.:]", para_text))
        is_note = bool(re.match(r"^\*{0,2}(Note|Abbreviations|Source)[\.:]", para_text))
        if is_caption:
            blocks.append(
                _make_paragraph(
                    para_text.strip("*"),
                    cfg,
                    space_before=80,
                    space_after=45,
                    size_hp=int(cfg["table_hp"]) + 1,
                    color=NAVY,
                    bold=True,
                    keep_next=True,
                )
            )
        elif is_note:
            blocks.append(
                _make_paragraph(
                    para_text.strip("*"),
                    cfg,
                    space_before=0,
                    space_after=90,
                    size_hp=int(cfg["table_hp"]) - 1,
                    color=SLATE,
                    italic=True,
                )
            )
        else:
            blocks.append(_make_paragraph(para_text, cfg))

    return "".join(blocks), emdash_count


def build_docx(
    md_text: str,
    out_path: Path,
    preset: str = "brief",
    subtitle: Optional[str] = None,
    footer_left: str = "Brummie Researcher Lab",
) -> Tuple[int, int]:
    cfg = PRESETS[preset]
    page_w = 11906  # ISO A4 width (twips)
    page_h = 16838  # ISO A4 height (twips)
    m_tb = int(cfg["margin_tb"])
    m_left = int(cfg.get("margin_left", cfg.get("margin_lr", 1440)))
    m_right = int(cfg.get("margin_right", cfg.get("margin_lr", 1440)))
    content_w = page_w - m_left - m_right
    font = str(cfg["font"])

    body_xml, emdash_count = parse_markdown_to_blocks(md_text, cfg, content_w, subtitle=subtitle)

    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        "<w:body>"
        f"{body_xml}"
        "<w:sectPr>"
        '<w:footerReference w:type="default" r:id="rId2"/>'
        f'<w:pgSz w:w="{page_w}" w:h="{page_h}"/>'
        f'<w:pgMar w:top="{m_tb}" w:right="{m_right}" w:bottom="{m_tb}" w:left="{m_left}" w:header="450" w:footer="450" w:gutter="0"/>'
        "</w:sectPr>"
        "</w:body></w:document>"
    )

    styles_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        "<w:docDefaults><w:rPrDefault><w:rPr>"
        f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>'
        f'<w:sz w:val="{cfg["body_hp"]}"/><w:szCs w:val="{cfg["body_hp"]}"/>'
        f'<w:color w:val="{BODY_TEXT}"/><w:lang w:val="en-GB"/>'
        "</w:rPr></w:rPrDefault></w:docDefaults>"
        '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>'
        '<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:pPr><w:outlineLvl w:val="0"/></w:pPr></w:style>'
        '<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:pPr><w:outlineLvl w:val="1"/></w:pPr></w:style>'
        '<w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:pPr><w:outlineLvl w:val="2"/></w:pPr></w:style>'
        "</w:styles>"
    )

    footer_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:p><w:pPr><w:pBdr><w:top w:val="single" w:sz="4" w:space="4" w:color="CBD5E1"/></w:pBdr>'
        f'<w:tabs><w:tab w:val="right" w:pos="{content_w}"/></w:tabs>'
        '<w:spacing w:before="0" w:after="0"/></w:pPr>'
        f'<w:r><w:rPr><w:rFonts w:ascii="{font}" w:hAnsi="{font}"/><w:sz w:val="15"/><w:color w:val="{SLATE}"/></w:rPr>'
        f'<w:t xml:space="preserve">{_xml_text(footer_left)}</w:t></w:r>'
        f'<w:r><w:rPr><w:rFonts w:ascii="{font}" w:hAnsi="{font}"/><w:sz w:val="15"/><w:color w:val="{SLATE}"/></w:rPr><w:tab/>'
        '<w:t xml:space="preserve">Page </w:t></w:r>'
        '<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
        '<w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
        '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
        f'<w:r><w:rPr><w:rFonts w:ascii="{font}" w:hAnsi="{font}"/><w:sz w:val="15"/><w:color w:val="{SLATE}"/></w:rPr><w:t>1</w:t></w:r>'
        '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
        f'<w:r><w:rPr><w:rFonts w:ascii="{font}" w:hAnsi="{font}"/><w:sz w:val="15"/><w:color w:val="{SLATE}"/></w:rPr><w:t xml:space="preserve"> of </w:t></w:r>'
        '<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
        '<w:r><w:instrText xml:space="preserve"> NUMPAGES </w:instrText></w:r>'
        '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
        f'<w:r><w:rPr><w:rFonts w:ascii="{font}" w:hAnsi="{font}"/><w:sz w:val="15"/><w:color w:val="{SLATE}"/></w:rPr><w:t>1</w:t></w:r>'
        '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
        "</w:p></w:ftr>"
    )

    content_types_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
        '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
        "</Types>"
    )

    rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        "</Relationships>"
    )

    doc_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>'
        "</Relationships>"
    )

    parts = [
        ("[Content_Types].xml", content_types_xml),
        ("_rels/.rels", rels_xml),
        ("word/_rels/document.xml.rels", doc_rels_xml),
        ("word/styles.xml", styles_xml),
        ("word/footer1.xml", footer_xml),
        ("word/document.xml", document_xml),
    ]

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arcname, content in parts:
            zi = zipfile.ZipInfo(arcname, date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(zi, content.encode("utf-8"))

    return out_path.stat().st_size, emdash_count


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert Markdown to academic Word (.docx) using Brummie Researcher Lab house style.")
    parser.add_argument("input_md", help="Path to source Markdown file.")
    parser.add_argument("output_docx", help="Path to destination .docx file.")
    parser.add_argument("--preset", choices=("brief", "manuscript", "thesis"), default="brief", help="Layout preset: brief, manuscript, or thesis (UK PhD 4cm left binding margin, 1.5x spacing).")
    parser.add_argument("--subtitle", default=None, help="Optional italic masthead subtitle line below Heading 1.")
    parser.add_argument("--footer-left", default="Brummie Researcher Lab", help="Left-aligned footer text.")
    parser.add_argument("--check-no-emdash", action="store_true", help="Exit non-zero if em-dashes are found in input.")
    parser.add_argument("--preflight", action="store_true", help="Run full pre-flight quality gate (word count, page budget, UK English, citations, PII) before export.")
    parser.add_argument("--check-vancouver", action="store_true", help="Run sequential Vancouver numbering & References completeness check during --preflight.")
    parser.add_argument("--max-words", type=int, default=None, help="Maximum allowed body word count (used with --preflight).")
    parser.add_argument("--target-pages", type=float, default=None, help="Target printed A4 page count (used with --preflight).")
    parser.add_argument("--us-english", action="store_true", help="Allow US English spelling during --preflight.")
    parser.add_argument("--forbidden", default="", help="Comma-separated confidential terms to block during --preflight.")
    args = parser.parse_args()

    in_path = Path(args.input_md)
    out_path = Path(args.output_docx)
    if args.preflight:
        script_dir = str(Path(__file__).resolve().parent)
        if script_dir not in sys.path:
            sys.path.insert(0, script_dir)
        import preflight_check as pf  # type: ignore[import-not-found]

        forbidden = [x.strip() for x in args.forbidden.split(",") if x.strip()]
        res = pf.run_preflight(
            in_path,
            max_words=args.max_words,
            us_english=args.us_english,
            forbidden=forbidden,
            preset=args.preset,
            target_pages=args.target_pages,
            check_vancouver=args.check_vancouver,
        )
        print(
            f"Pre-flight: body_words={res['body_words']}, est_pages={res['estimated_pages']:.1f}, "
            f"errors={len(res['errors'])}, warnings={len(res['warnings'])}"
        )
        for e in res["errors"]:
            sys.stderr.write(f"[PREFLIGHT ERROR] {e}\n")
        for w in res["warnings"]:
            sys.stderr.write(f"[PREFLIGHT WARN]  {w}\n")
        if res["errors"]:
            sys.exit(2)

    md_text = in_path.read_text(encoding="utf-8")
    size, emdashes = build_docx(md_text, out_path, preset=args.preset, subtitle=args.subtitle, footer_left=args.footer_left)
    print(f"Generated {out_path} ({size} bytes, preset={args.preset}, em_dashes={emdashes})")
    if args.check_no_emdash and emdashes > 0:
        sys.stderr.write(f"Warning: {emdashes} em-dash character(s) found in {in_path}\n")
        sys.exit(2)


if __name__ == "__main__":
    main()
