#!/usr/bin/env python3
"""Zero-dependency one-shot Thesis & Manuscript Extractor for Brummie Researcher Lab.

Extracts .docx chapters (headings, prose, tables, Word comments, footnotes/endnotes,
and embedded Mendeley/Zotero CSL_CITATION & customXml metadata), .pdf papers (via
pdftotext, pypdf/fitz, or macOS Swift PDFKit), and .csv/.tsv supplementary tables into
a single cached, read-only folder with a manifest (manifest.json + INDEX.md).

Run once at the start of a thesis chapter sprint or manuscript audit so every specialist
(Spec Miner, Academic Editor, Peer Reviewer #2, Fact Checker) reads the same verified
plain-text cache instead of re-parsing binary documents repeatedly.

Usage:
  python3 thesis_extract.py /path/to/Thesis_material --out-dir ./extracted_cache
  python3 thesis_extract.py ch1.docx ch2.pdf S3_table.csv --out-dir ./extracted_cache
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
SUPPORTED_EXTS = {".docx", ".pdf", ".csv", ".tsv", ".md", ".txt"}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _clean_ws(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "")).strip()


def _safe_slug(path: Path, root: Optional[Path] = None) -> str:
    try:
        rel = path.relative_to(root) if root and path != root else Path(path.name)
    except ValueError:
        rel = Path(path.name)
    raw = "__".join(rel.with_suffix("").parts)
    slug = re.sub(r"[^A-Za-z0-9._-]+", "_", raw).strip("_")
    return slug[:110] or "document"


def _extract_para_text(p_elem: ET.Element) -> str:
    parts: List[str] = []
    for node in p_elem.iter():
        tag = node.tag
        if tag == f"{W_NS}t" and node.text:
            parts.append(node.text)
        elif tag == f"{W_NS}tab":
            parts.append("\t")
        elif tag in (f"{W_NS}br", f"{W_NS}cr"):
            parts.append("\n")
    return "".join(parts).strip()


def _para_heading_level(p_elem: ET.Element) -> int:
    ppr = p_elem.find(f"{W_NS}pPr")
    if ppr is None:
        return 0
    pstyle = ppr.find(f"{W_NS}pStyle")
    if pstyle is not None:
        val = (pstyle.attrib.get(f"{W_NS}val") or "").lower()
        m = re.match(r"heading\s*([1-6])", val)
        if m:
            return int(m.group(1))
        if val in ("title", "chaptertitle"):
            return 1
        if val in ("subtitle",):
            return 2
    outline = ppr.find(f"{W_NS}outlineLvl")
    if outline is not None:
        try:
            lvl = int(outline.attrib.get(f"{W_NS}val", "9"))
            if 0 <= lvl <= 5:
                return lvl + 1
        except ValueError:
            pass
    return 0


def _table_to_markdown(tbl_elem: ET.Element) -> str:
    rows: List[List[str]] = []
    for tr in tbl_elem.findall(f"{W_NS}tr"):
        cells: List[str] = []
        for tc in tr.findall(f"{W_NS}tc"):
            cell_lines = [_extract_para_text(p) for p in tc.findall(f"{W_NS}p")]
            cell_txt = " ".join(c for c in cell_lines if c).replace("|", "\\|")
            cells.append(_clean_ws(cell_txt))
        if any(cells):
            rows.append(cells)
    if not rows:
        return ""
    ncols = max(len(r) for r in rows)
    padded = [r + [""] * (ncols - len(r)) for r in rows]
    lines = [
        "| " + " | ".join(padded[0]) + " |",
        "| " + " | ".join(["---"] * ncols) + " |",
    ]
    for r in padded[1:]:
        lines.append("| " + " | ".join(r) + " |")
    return "\n".join(lines)


def _extract_csl_items_from_json_blob(blob: str) -> List[Dict[str, Any]]:
    """Parse Mendeley/Zotero ADDIN CSL_CITATION JSON objects cleanly."""
    items: List[Dict[str, Any]] = []
    try:
        obj = json.loads(blob)
    except Exception:
        return items

    cand_lists: List[Any] = []
    if isinstance(obj, dict):
        if isinstance(obj.get("citationItems"), list):
            cand_lists.append(obj["citationItems"])
        if isinstance(obj.get("items"), list):
            cand_lists.append(obj["items"])
        if obj.get("itemData") and isinstance(obj["itemData"], dict):
            cand_lists.append([obj])
    elif isinstance(obj, list):
        cand_lists.append(obj)

    for clist in cand_lists:
        for entry in clist:
            if not isinstance(entry, dict):
                continue
            data = entry.get("itemData") if isinstance(entry.get("itemData"), dict) else entry
            if not isinstance(data, dict):
                continue
            title = _clean_ws(str(data.get("title") or ""))
            doi = _clean_ws(str(data.get("DOI") or data.get("doi") or ""))
            if not title and not doi:
                continue
            authors: List[str] = []
            for a in data.get("author") or []:
                if isinstance(a, dict):
                    fam = _clean_ws(str(a.get("family") or a.get("literal") or ""))
                    giv = _clean_ws(str(a.get("given") or ""))
                    if fam:
                        authors.append(f"{fam}, {giv}".strip(", "))
            year = ""
            issued = data.get("issued")
            if isinstance(issued, dict):
                dp = issued.get("date-parts")
                if isinstance(dp, list) and dp and isinstance(dp[0], list) and dp[0]:
                    year = str(dp[0][0])
            elif data.get("year"):
                year = str(data.get("year"))
            items.append(
                {
                    "id": str(data.get("id") or entry.get("id") or ""),
                    "title": title,
                    "authors": authors,
                    "year": year,
                    "journal": _clean_ws(str(data.get("container-title") or data.get("journal") or "")),
                    "volume": _clean_ws(str(data.get("volume") or "")),
                    "issue": _clean_ws(str(data.get("issue") or "")),
                    "pages": _clean_ws(str(data.get("page") or "")),
                    "doi": doi,
                    "pmid": _clean_ws(str(data.get("PMID") or data.get("pmid") or "")),
                }
            )
    return items


def _find_json_objects_after_marker(text: str, marker: str) -> List[str]:
    """Extract balanced JSON object strings following a field marker such as CSL_CITATION."""
    out: List[str] = []
    idx = 0
    low = text.lower()
    ml = marker.lower()
    while True:
        pos = low.find(ml, idx)
        if pos == -1:
            break
        brace = text.find("{", pos + len(ml))
        if brace == -1:
            break
        depth = 0
        in_str = False
        esc = False
        end = -1
        for i in range(brace, len(text)):
            ch = text[i]
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
            else:
                if ch == '"':
                    in_str = True
                elif ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        end = i + 1
                        break
        if end != -1:
            out.append(text[brace:end])
            idx = end
        else:
            break
    return out


def extract_docx(path: Path) -> Dict[str, Any]:
    """Extract structured Markdown, tables, comments, notes, and Mendeley/Zotero citations from a .docx."""
    blocks: List[str] = []
    table_count = 0
    comments: List[Dict[str, str]] = []
    notes: List[Dict[str, str]] = []
    citations: List[Dict[str, Any]] = []
    seen_cites = set()

    def _add_cite(c: Dict[str, Any]) -> None:
        key = (
            (c.get("doi") or "").lower(),
            re.sub(r"[^a-z0-9]+", "", (c.get("title") or "").lower())[:60],
            c.get("year") or "",
        )
        if key in seen_cites:
            return
        seen_cites.add(key)
        citations.append(c)

    with zipfile.ZipFile(path, "r") as zf:
        names = set(zf.namelist())
        if "word/document.xml" not in names:
            raise ValueError(f"Not a valid Word document (missing word/document.xml): {path}")

        doc_xml = zf.read("word/document.xml")
        root = ET.fromstring(doc_xml)
        body = root.find(f"{W_NS}body")
        if body is not None:
            for child in body:
                if child.tag == f"{W_NS}p":
                    txt = _extract_para_text(child)
                    if not txt:
                        continue
                    lvl = _para_heading_level(child)
                    if lvl > 0:
                        blocks.append(f"{'#' * lvl} {txt}")
                    else:
                        blocks.append(txt)
                elif child.tag == f"{W_NS}tbl":
                    md_tbl = _table_to_markdown(child)
                    if md_tbl:
                        table_count += 1
                        blocks.append(md_tbl)
                elif child.tag == f"{W_NS}sdt":
                    sdt_content = child.find(f"{W_NS}sdtContent")
                    if sdt_content is not None:
                        for sub in sdt_content:
                            if sub.tag == f"{W_NS}p":
                                txt = _extract_para_text(sub)
                                if txt:
                                    blocks.append(txt)
                            elif sub.tag == f"{W_NS}tbl":
                                md_tbl = _table_to_markdown(sub)
                                if md_tbl:
                                    table_count += 1
                                    blocks.append(md_tbl)

        # Decode Mendeley / Zotero field codes inside w:instrText
        instr_buf = "".join(n.text or "" for n in root.iter(f"{W_NS}instrText"))
        for marker in ("CSL_CITATION", "ZOTERO_ITEM", "MENDELEY_CITATION"):
            for blob in _find_json_objects_after_marker(instr_buf, marker):
                for item in _extract_csl_items_from_json_blob(blob):
                    _add_cite(item)

        # Inspect word/customXml/*.xml for Mendeley Cite (modern Office Add-in) JSON payloads
        for n in sorted(names):
            if n.startswith("customXml/") and n.endswith(".xml"):
                try:
                    raw_cx = zf.read(n).decode("utf-8", errors="replace")
                    for marker in ("CSL_CITATION", "citationItems", '"itemData"'):
                        if marker.lower() in raw_cx.lower():
                            for blob in _find_json_objects_after_marker(raw_cx, "CSL_CITATION"):
                                for item in _extract_csl_items_from_json_blob(blob):
                                    _add_cite(item)
                    # Also parse direct JSON inside XML text nodes
                    try:
                        cx_root = ET.fromstring(raw_cx.encode("utf-8"))
                        for elem in cx_root.iter():
                            t = (elem.text or "").strip()
                            if t.startswith("{") and ("citationItems" in t or "itemData" in t):
                                for item in _extract_csl_items_from_json_blob(t):
                                    _add_cite(item)
                    except Exception:
                        pass
                except Exception:
                    pass

        # Word comments
        if "word/comments.xml" in names:
            c_root = ET.fromstring(zf.read("word/comments.xml"))
            for c in c_root.findall(f"{W_NS}comment"):
                ctext = " ".join(_extract_para_text(p) for p in c.findall(f"{W_NS}p")).strip()
                if ctext:
                    comments.append(
                        {
                            "id": c.attrib.get(f"{W_NS}id", ""),
                            "author": c.attrib.get(f"{W_NS}author", "Unknown"),
                            "date": c.attrib.get(f"{W_NS}date", ""),
                            "text": ctext,
                        }
                    )

        # Footnotes and endnotes
        for kind, xml_name, elem_name in (
            ("footnote", "word/footnotes.xml", "footnote"),
            ("endnote", "word/endnotes.xml", "endnote"),
        ):
            if xml_name in names:
                n_root = ET.fromstring(zf.read(xml_name))
                for nd in n_root.findall(f"{W_NS}{elem_name}"):
                    ntype = nd.attrib.get(f"{W_NS}type", "")
                    if ntype in ("separator", "continuationSeparator"):
                        continue
                    ntext = " ".join(_extract_para_text(p) for p in nd.findall(f"{W_NS}p")).strip()
                    if ntext:
                        notes.append({"kind": kind, "id": nd.attrib.get(f"{W_NS}id", ""), "text": ntext})

    body_md = "\n\n".join(blocks)
    word_count = len(body_md.split())
    return {
        "markdown": body_md,
        "word_count": word_count,
        "table_count": table_count,
        "comments": comments,
        "notes": notes,
        "citations": citations,
    }


def extract_pdf(path: Path) -> Dict[str, Any]:
    """Extract text from a PDF using pdftotext, pypdf/fitz, or macOS Swift PDFKit."""
    text = ""
    method = "none"

    if shutil.which("pdftotext"):
        res = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, check=False)
        if res.returncode == 0 and res.stdout.strip():
            text = res.stdout.strip()
            method = "pdftotext"

    if not text:
        try:
            import pypdf  # type: ignore[import-not-found]
            reader = pypdf.PdfReader(str(path))
            pages = [f"<!-- Page {i + 1} -->\n{(pg.extract_text() or '').strip()}" for i, pg in enumerate(reader.pages)]
            text = "\n\n".join(pages).strip()
            method = "pypdf"
        except Exception:
            pass

    if not text and platform.system() == "Darwin" and shutil.which("swift"):
        swift_code = (
            "import Foundation\nimport PDFKit\n"
            "let args = CommandLine.arguments\n"
            "if args.count > 1, let doc = PDFDocument(url: URL(fileURLWithPath: args[1])) {\n"
            "  for i in 0..<doc.pageCount {\n"
            "    if let s = doc.page(at: i)?.string {\n"
            "      print(\"<!-- Page \\(i + 1) -->\\n\" + s + \"\\n\")\n"
            "    }\n"
            "  }\n"
            "}\n"
        )
        res = subprocess.run(["swift", "-", str(path)], input=swift_code, capture_output=True, text=True, check=False)
        if res.returncode == 0 and res.stdout.strip():
            text = res.stdout.strip()
            method = "swift-pdfkit"

    return {
        "markdown": text or f"[PDF text extraction unavailable for {path.name}; install pdftotext or pypdf]",
        "word_count": len(text.split()) if text else 0,
        "method": method,
    }


def extract_csv_summary(path: Path) -> Dict[str, Any]:
    """Summarise a supplementary CSV/TSV (row count, columns, numeric sums/min/max, preview)."""
    delim = "\t" if path.suffix.lower() == ".tsv" else ","
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as fh:
        reader = csv.reader(fh, delimiter=delim)
        rows = list(reader)
    if not rows:
        return {"markdown": f"# {path.name}\n\nEmpty table.", "rows": 0, "cols": 0}
    headers = rows[0]
    data_rows = rows[1:]
    numeric_stats: List[str] = []
    for ci, col in enumerate(headers):
        vals: List[float] = []
        for r in data_rows:
            if ci < len(r):
                s = r[ci].strip().replace(",", "").rstrip("%")
                try:
                    vals.append(float(s))
                except ValueError:
                    pass
        if vals and len(vals) >= max(1, int(len(data_rows) * 0.5)):
            numeric_stats.append(
                f"| {col} | {len(vals)} | {sum(vals):,.4g} | {min(vals):,.4g} | {max(vals):,.4g} |"
            )

    lines = [
        f"# Supplementary Table Summary: {path.name}",
        "",
        f"- Rows (excluding header): {len(data_rows)}",
        f"- Columns ({len(headers)}): {', '.join(headers)}",
        "",
    ]
    if numeric_stats:
        lines.extend(
            [
                "## Numeric Column Checks",
                "",
                "| Column | Valid N | Sum | Min | Max |",
                "| :--- | ---: | ---: | ---: | ---: |",
                *numeric_stats,
                "",
            ]
        )
    preview = data_rows[:5]
    if preview:
        lines.append("## First 5 Rows")
        lines.append("")
        lines.append("| " + " | ".join(headers) + " |")
        lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
        for r in preview:
            padded = [c.replace("|", "\\|") for c in (r + [""] * (len(headers) - len(r)))[: len(headers)]]
            lines.append("| " + " | ".join(padded) + " |")
    return {"markdown": "\n".join(lines), "rows": len(data_rows), "cols": len(headers)}


def discover_inputs(inputs: List[Path], recursive: bool = True) -> List[Tuple[Path, Optional[Path]]]:
    found: List[Tuple[Path, Optional[Path]]] = []
    seen = set()
    for inp in inputs:
        p = inp.expanduser().resolve()
        if p.is_file():
            if p.suffix.lower() in SUPPORTED_EXTS and not p.name.startswith("~$"):
                if p not in seen:
                    seen.add(p)
                    found.append((p, p.parent))
        elif p.is_dir():
            it = p.rglob("*") if recursive else p.glob("*")
            for f in sorted(it):
                if f.is_file() and f.suffix.lower() in SUPPORTED_EXTS and not f.name.startswith("~$"):
                    if any(part.startswith(".") or part == "extracted_cache" for part in f.relative_to(p).parts):
                        continue
                    if f not in seen:
                        seen.add(f)
                        found.append((f, p))
    return found


def run_extract(
    inputs: List[Path],
    out_dir: Path,
    recursive: bool = True,
    skip_pdfs: bool = False,
) -> Dict[str, Any]:
    out_dir = out_dir.expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    files = discover_inputs(inputs, recursive=recursive)

    records: List[Dict[str, Any]] = []
    hash_to_first: Dict[str, str] = {}
    used_slugs = set()

    for fpath, root in files:
        ext = fpath.suffix.lower()
        if ext == ".pdf" and skip_pdfs:
            continue
        sha = _sha256(fpath)
        dup_of = hash_to_first.get(sha, "")
        if not dup_of:
            hash_to_first[sha] = str(fpath)

        base_slug = _safe_slug(fpath, root)
        slug = base_slug
        n = 2
        while slug in used_slugs:
            slug = f"{base_slug}_{n}"
            n += 1
        used_slugs.add(slug)

        stat = fpath.stat()
        rec: Dict[str, Any] = {
            "source_path": str(fpath),
            "name": fpath.name,
            "ext": ext,
            "size_bytes": stat.st_size,
            "mtime_iso": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "sha256_short": sha[:12],
            "duplicate_of": dup_of,
            "cached_md": "",
            "citations_json": "",
            "word_count": 0,
            "table_count": 0,
            "comment_count": 0,
            "note_count": 0,
            "citation_count": 0,
        }

        md_out = out_dir / f"{slug}.md"
        if ext == ".docx":
            res = extract_docx(fpath)
            sections = [
                f"<!-- Source: {fpath.name} | SHA256: {sha[:12]} | Words: {res['word_count']} -->",
                "",
                res["markdown"],
            ]
            if res["comments"]:
                sections.append("\n## Extracted Word Comments\n")
                for c in res["comments"]:
                    sections.append(f"- [{c['id']}] {c['author']} ({c['date']}): {c['text']}")
            if res["notes"]:
                sections.append("\n## Extracted Footnotes and Endnotes\n")
                for nd in res["notes"]:
                    sections.append(f"- [{nd['kind']} {nd['id']}] {nd['text']}")
            md_out.write_text("\n".join(sections).strip() + "\n", encoding="utf-8")
            rec["cached_md"] = str(md_out)
            rec["word_count"] = res["word_count"]
            rec["table_count"] = res["table_count"]
            rec["comment_count"] = len(res["comments"])
            rec["note_count"] = len(res["notes"])
            rec["citation_count"] = len(res["citations"])
            if res["citations"]:
                c_out = out_dir / f"{slug}.citations.json"
                c_out.write_text(json.dumps(res["citations"], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                rec["citations_json"] = str(c_out)
        elif ext == ".pdf":
            res = extract_pdf(fpath)
            md_out.write_text(
                f"<!-- Source PDF: {fpath.name} | Method: {res['method']} | SHA256: {sha[:12]} -->\n\n{res['markdown']}\n",
                encoding="utf-8",
            )
            rec["cached_md"] = str(md_out)
            rec["word_count"] = res["word_count"]
            rec["pdf_method"] = res["method"]
        elif ext in (".csv", ".tsv"):
            res = extract_csv_summary(fpath)
            md_out.write_text(res["markdown"] + "\n", encoding="utf-8")
            rec["cached_md"] = str(md_out)
            rec["table_count"] = 1
            rec["csv_rows"] = res["rows"]
            rec["csv_cols"] = res["cols"]
        else:
            txt = fpath.read_text(encoding="utf-8", errors="replace")
            md_out.write_text(txt, encoding="utf-8")
            rec["cached_md"] = str(md_out)
            rec["word_count"] = len(txt.split())

        records.append(rec)

    manifest = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "out_dir": str(out_dir),
        "total_files": len(records),
        "duplicate_count": sum(1 for r in records if r["duplicate_of"]),
        "files": records,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    idx_lines = [
        "# Extracted Thesis & Manuscript Cache Index",
        "",
        f"Generated: {manifest['generated_at']} | Files cached: {manifest['total_files']} | Exact-hash duplicates flagged: {manifest['duplicate_count']}",
        "",
        "| Source File | Type | Words | Tables | Comments | Citations | SHA-256 | Duplicate? | Cached File |",
        "| :--- | :--- | ---: | ---: | ---: | ---: | :--- | :--- | :--- |",
    ]
    for r in records:
        dup_flag = f"Yes (`{Path(r['duplicate_of']).name}`)" if r["duplicate_of"] else "No"
        idx_lines.append(
            f"| {r['name']} | `{r['ext']}` | {r['word_count']:,} | {r['table_count']} | {r['comment_count']} | {r['citation_count']} | `{r['sha256_short']}` | {dup_flag} | `{Path(r['cached_md']).name}` |"
        )
    (out_dir / "INDEX.md").write_text("\n".join(idx_lines) + "\n", encoding="utf-8")
    return manifest


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="One-shot zero-dependency extractor for thesis .docx, .pdf, and .csv materials."
    )
    parser.add_argument("inputs", nargs="+", help="Files or directories to extract")
    parser.add_argument("--out-dir", default="extracted_cache", help="Destination cache folder (default: ./extracted_cache)")
    parser.add_argument("--no-recursive", action="store_true", help="Do not recurse into subdirectories")
    parser.add_argument("--skip-pdfs", action="store_true", help="Skip PDF extraction")
    parser.add_argument("--json", action="store_true", help="Print manifest JSON to stdout")
    args = parser.parse_args(argv)

    in_paths = [Path(x) for x in args.inputs]
    missing = [str(p) for p in in_paths if not p.expanduser().exists()]
    if missing:
        print(f"Input path(s) not found: {', '.join(missing)}", file=sys.stderr)
        return 2

    manifest = run_extract(
        in_paths,
        Path(args.out_dir),
        recursive=not args.no_recursive,
        skip_pdfs=args.skip_pdfs,
    )
    if args.json:
        print(json.dumps(manifest, indent=2, ensure_ascii=False))
    else:
        print(
            f"Extracted {manifest['total_files']} file(s) to {manifest['out_dir']} "
            f"({manifest['duplicate_count']} exact duplicate(s) flagged)."
        )
        print(f"  Index:    {Path(manifest['out_dir']) / 'INDEX.md'}")
        print(f"  Manifest: {Path(manifest['out_dir']) / 'manifest.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
