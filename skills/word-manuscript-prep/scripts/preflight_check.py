#!/usr/bin/env python3
"""Zero-dependency Pre-Flight Quality Gate for Brummie Researcher Lab manuscripts & bids.

Checks a Markdown (.md) or Word (.docx) draft before submission or .docx export for:
  1. Body word count (excluding title, headings, tables, and References) against --max-words
  2. Formatting hygiene: zero em-dashes, zero horizontal dividers, zero unflagged placeholders
  3. British English consistency (flags common US spellings unless --us-english is set)
  4. Shared Lab Reference Library citation verification (0 unverified / missing citations)
  5. Basic confidentiality / PII hygiene (raw emails, UK mobile numbers, optional --forbidden terms)
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
PLUGIN_ROOT = SCRIPT_DIR.parent.parent.parent
LIB_SCRIPTS = PLUGIN_ROOT / "skills" / "lab-reference-library" / "scripts"
if str(LIB_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(LIB_SCRIPTS))

try:
    import lab_library as _lab_lib  # type: ignore[import-not-found]
except Exception:
    _lab_lib = None

US_TO_UK = {
    "analyze": "analyse",
    "analyzed": "analysed",
    "analyzing": "analysing",
    "organization": "organisation",
    "organizations": "organisations",
    "organizational": "organisational",
    "behavior": "behaviour",
    "behaviors": "behaviours",
    "behavioral": "behavioural",
    "summarize": "summarise",
    "summarized": "summarised",
    "summarizing": "summarising",
    "optimize": "optimise",
    "optimized": "optimised",
    "optimizing": "optimising",
    "utilize": "utilise",
    "utilized": "utilised",
    "randomized": "randomised",
    "standardized": "standardised",
    "prioritize": "prioritise",
    "prioritized": "prioritised",
    "color": "colour",
    "colors": "colours",
    "center": "centre",
    "centers": "centres",
    "pediatric": "paediatric",
    "anemia": "anaemia",
    "anonymized": "anonymised",
    "marginalized": "marginalised",
}

PLACEHOLDER_RE = re.compile(r"\[(TBD|TODO|INSERT[^\]]*|CONFIRM[^\]]*|PLACEHOLDER[^\]]*|UNVERIFIED)\]", re.IGNORECASE)
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")
UK_MOBILE_RE = re.compile(r"(?:\+44\s?7\d{3}|\b07\d{3})[\s\-]?\d{3}[\s\-]?\d{3}\b")
HR_RE = re.compile(r"^\s*([-*_])\1{2,}\s*$", re.MULTILINE)
VANCOUVER_TOKEN_RE = re.compile(
    r"(?:\[(\d{1,3}(?:\s*[-–]\s*\d{1,3})?(?:\s*,\s*\d{1,3}(?:\s*[-–]\s*\d{1,3})?)*)\](?!\s*\())"
    r"|(?:\^\[?(\d{1,3}(?:\s*[-–]\s*\d{1,3})?(?:\s*,\s*\d{1,3}(?:\s*[-–]\s*\d{1,3})?)*)\]?\^)"
)


def _expand_num_list(spec: str) -> List[int]:
    nums: List[int] = []
    for part in spec.split(","):
        p = part.strip()
        m = re.match(r"^(\d{1,3})\s*[-–]\s*(\d{1,3})$", p)
        if m:
            lo, hi = int(m.group(1)), int(m.group(2))
            if 1 <= lo <= hi <= 500 and (hi - lo) <= 40:
                nums.extend(range(lo, hi + 1))
        elif re.fullmatch(r"\d{1,3}", p):
            val = int(p)
            if 1 <= val <= 500:
                nums.append(val)
    return nums


def check_vancouver_citations(text: str) -> Dict[str, Any]:
    """Audit sequential first-appearance Vancouver numbering, orphan refs, and uncited entries."""
    parts = re.split(r"(?im)^#{1,3}\s+(?:references|bibliography)\b", text, maxsplit=1)
    body_part = parts[0]
    ref_part = parts[1] if len(parts) > 1 else ""

    # Strip fenced code blocks before scanning body citations
    body_clean = re.sub(r"```.*?```", "", body_part, flags=re.DOTALL)
    in_text_seq: List[int] = []
    for m in VANCOUVER_TOKEN_RE.finditer(body_clean):
        spec = m.group(1) or m.group(2) or ""
        in_text_seq.extend(_expand_num_list(spec))

    seen: set = set()
    first_order: List[int] = []
    out_of_order: List[str] = []
    max_seen = 0
    for n in in_text_seq:
        if n not in seen:
            seen.add(n)
            first_order.append(n)
            if n != max_seen + 1:
                out_of_order.append(f"[{n}] appeared before [{max_seen + 1}]")
            if n > max_seen:
                max_seen = n

    ref_nums: List[int] = []
    dup_refs: List[int] = []
    ref_seen: set = set()
    for line in ref_part.splitlines():
        rm = re.match(r"^\s*(\d{1,3})\.\s+\S", line)
        if rm:
            num = int(rm.group(1))
            if num in ref_seen:
                dup_refs.append(num)
            ref_seen.add(num)
            ref_nums.append(num)

    ref_set = set(ref_nums)
    missing_in_refs = sorted(seen - ref_set)
    uncited_refs = sorted(ref_set - seen)
    ref_seq_gaps: List[int] = []
    if ref_nums:
        expected_refs = set(range(1, max(ref_nums) + 1))
        ref_seq_gaps = sorted(expected_refs - ref_set)

    return {
        "in_text_unique": len(seen),
        "ref_count": len(ref_nums),
        "first_order": first_order,
        "out_of_order": out_of_order,
        "missing_in_refs": missing_in_refs,
        "uncited_refs": uncited_refs,
        "dup_refs": sorted(set(dup_refs)),
        "ref_seq_gaps": ref_seq_gaps,
    }


def _read_text(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        with zipfile.ZipFile(path, "r") as zf:
            root = ET.fromstring(zf.read("word/document.xml"))
        paras = []
        for p in root.iter():
            if p.tag.endswith("}p"):
                txt = "".join(t.text or "" for t in p.iter() if t.tag.endswith("}t"))
                if txt.strip():
                    paras.append(txt)
        return "\n\n".join(paras)
    return path.read_text(encoding="utf-8", errors="replace")


def extract_body_prose(text: str) -> str:
    """Extract body paragraphs excluding title, headings, tables, boxes, and References."""
    cut = re.split(r"(?im)^#{1,3}\s+(?:references|bibliography)\b", text, maxsplit=1)[0]
    lines: List[str] = []
    in_code = False
    for raw in cut.splitlines():
        s = raw.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not s:
            continue
        if s.startswith("#") or s.startswith("|") or HR_RE.match(s):
            continue
        if re.match(r"^\*?(?:note|source|table|box|figure)\s*[\d.:]", s, re.IGNORECASE):
            continue
        lines.append(s)
    return " ".join(lines)


def estimate_word_pages(text: str, preset: str = "brief") -> Dict[str, Any]:
    """Estimate printed A4 pages for md_to_academic_docx presets across prose, headings, tables, and references."""
    parts = re.split(r"(?im)^#{1,3}\s+(?:references|bibliography)\b", text, maxsplit=1)
    main_part = parts[0]
    ref_part = parts[1] if len(parts) > 1 else ""

    body_words = len(extract_body_prose(text).split())
    headings = 0
    table_count = 0
    table_rows = 0
    in_table = False
    in_code = False

    for raw in main_part.splitlines():
        s = raw.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if s.startswith("#"):
            headings += 1
            in_table = False
        elif s.startswith("|") and s.count("|") >= 2:
            # Skip markdown separator row (|---|---|)
            cells = [c.strip() for c in s.strip("|").split("|")]
            is_sep = bool(cells) and all(re.match(r"^:?-{2,}:?$", c) for c in cells)
            if not in_table:
                table_count += 1
                in_table = True
            if not is_sep:
                table_rows += 1
        elif not s:
            in_table = False

    ref_lines = [ln.strip() for ln in ref_part.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    ref_count = len(ref_lines)

    if preset == "thesis":
        words_per_page = 290.0
        heading_w = 0.075
        table_header_w = 0.09
        table_row_w = 0.07
        ref_w = 0.055
        masthead_w = 0.10
    elif preset == "manuscript":
        words_per_page = 320.0
        heading_w = 0.065
        table_header_w = 0.08
        table_row_w = 0.065
        ref_w = 0.05
        masthead_w = 0.08
    else:
        words_per_page = 500.0
        heading_w = 0.045
        table_header_w = 0.06
        table_row_w = 0.048
        ref_w = 0.036
        masthead_w = 0.06

    est = (
        masthead_w
        + (body_words / words_per_page)
        + (headings * heading_w)
        + (table_count * table_header_w)
        + (table_rows * table_row_w)
        + (ref_count * ref_w)
    )
    return {
        "preset": preset,
        "estimated_pages": round(max(0.1, est), 1),
        "body_words": body_words,
        "headings": headings,
        "table_count": table_count,
        "table_rows": table_rows,
        "ref_count": ref_count,
    }


def run_preflight(
    path: Path,
    max_words: Optional[int] = None,
    us_english: bool = False,
    check_library: bool = True,
    library_dir: Optional[str] = None,
    forbidden: Optional[List[str]] = None,
    preset: str = "brief",
    target_pages: Optional[float] = None,
    check_vancouver: bool = False,
) -> Dict[str, Any]:
    raw = _read_text(path)
    body = extract_body_prose(raw)
    body_words = len(body.split())
    page_est = estimate_word_pages(raw, preset=preset)

    errors: List[str] = []
    warnings: List[str] = []

    vanc_report: Optional[Dict[str, Any]] = None
    if check_vancouver:
        vanc_report = check_vancouver_citations(raw)
        if vanc_report["out_of_order"]:
            errors.append(
                f"Vancouver numbering out of first-appearance order: {', '.join(vanc_report['out_of_order'][:6])}"
            )
        if vanc_report["missing_in_refs"]:
            errors.append(
                f"In-text Vancouver citation(s) missing from References list: {vanc_report['missing_in_refs'][:10]}"
            )
        if vanc_report["dup_refs"]:
            errors.append(f"Duplicate reference number(s) in References list: {vanc_report['dup_refs'][:10]}")
        if vanc_report["ref_seq_gaps"]:
            errors.append(f"Skipped reference number(s) in References list: {vanc_report['ref_seq_gaps'][:10]}")
        if vanc_report["uncited_refs"]:
            warnings.append(f"Uncited reference(s) in References list: {vanc_report['uncited_refs'][:10]}")

    if max_words is not None and body_words > max_words:
        errors.append(f"Body word count ({body_words}) exceeds --max-words limit ({max_words}).")

    if target_pages is not None and page_est["estimated_pages"] > round(target_pages * 1.15, 2):
        warnings.append(
            f"Estimated printed length ({page_est['estimated_pages']:.1f} A4 pages under '{preset}' preset) "
            f"exceeds --target-pages {target_pages:g} "
            f"({body_words} body words, {page_est['table_rows']} table rows, {page_est['ref_count']} refs)."
        )

    em_count = raw.count("\u2014")
    if em_count:
        errors.append(f"Found {em_count} em-dash character(s) (—); replace with commas, colons, or parentheses.")

    if path.suffix.lower() != ".docx":
        hrs = HR_RE.findall(raw)
        if hrs:
            warnings.append(f"Found {len(hrs)} horizontal divider(s) (---); remove for clean Word/Notion paste.")

    placeholders = sorted(set(m.group(0) for m in PLACEHOLDER_RE.finditer(raw)))
    if placeholders:
        errors.append(f"Unresolved placeholder(s): {', '.join(placeholders[:8])}")

    if not us_english:
        # Check body prose (excluding Reference titles/DOIs which may quote US journals verbatim)
        us_hits: List[str] = []
        for us, uk in US_TO_UK.items():
            if re.search(rf"\b{us}\b", body, re.IGNORECASE):
                us_hits.append(f"{us} -> {uk}")
        if us_hits:
            warnings.append(f"Potential US English spelling(s) in body prose: {', '.join(us_hits[:10])}")

    emails = EMAIL_RE.findall(body)
    mobiles = UK_MOBILE_RE.findall(body)
    if emails:
        warnings.append(f"Raw email address(es) found in body prose: {', '.join(sorted(set(emails))[:5])}")
    if mobiles:
        errors.append("Potential UK mobile phone number detected in body prose.")

    for term in forbidden or []:
        t = term.strip()
        if t and re.search(rf"\b{re.escape(t)}\b", raw, re.IGNORECASE):
            errors.append(f"Confidential/forbidden term detected: '{t}'")

    citation_summary: Dict[str, int] = {"matched": 0, "unverified": 0, "missing": 0}
    if check_library and _lab_lib is not None:
        lib_path = _lab_lib.resolve_library_dir(library_dir)
        if (lib_path / "library.json").is_file():
            lib = _lab_lib.LabLibrary(lib_path)
            data = lib.load()
            entries = data.get("entries") or []
            by_key = {e["citekey"].lower(): e for e in entries if e.get("citekey")}
            by_doi = {_lab_lib._normalize_doi(e.get("doi") or "").lower(): e for e in entries if e.get("doi")}

            found_keys = sorted(set(re.findall(r"@([a-zA-Z0-9_\-]+)", raw)))
            found_dois = sorted(
                set(_lab_lib._normalize_doi(d) for d in re.findall(r"\b10\.\d{4,9}/[^\s\"<>]+", raw))
            )
            missing_items: List[str] = []
            unver_items: List[str] = []

            for k in found_keys:
                hit = by_key.get(k.lower())
                if hit:
                    citation_summary["matched"] += 1
                    if not hit.get("verified"):
                        citation_summary["unverified"] += 1
                        unver_items.append(f"@{k}")
                else:
                    citation_summary["missing"] += 1
                    missing_items.append(f"@{k}")

            for d in found_dois:
                hit = by_doi.get(d.lower())
                if hit:
                    citation_summary["matched"] += 1
                    if not hit.get("verified"):
                        citation_summary["unverified"] += 1
                        unver_items.append(f"doi:{d}")
                else:
                    citation_summary["missing"] += 1
                    missing_items.append(f"doi:{d}")

            if unver_items:
                warnings.append(f"Unverified library citation(s): {', '.join(unver_items[:8])}")
            if missing_items:
                warnings.append(f"Citation(s) not yet filed in Lab Library: {', '.join(missing_items[:8])}")

    return {
        "file": str(path),
        "body_words": body_words,
        "max_words": max_words,
        "estimated_pages": page_est["estimated_pages"],
        "target_pages": target_pages,
        "page_breakdown": page_est,
        "vancouver": vanc_report,
        "citations": citation_summary,
        "errors": errors,
        "warnings": warnings,
        "ok": len(errors) == 0,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Pre-flight quality gate for academic drafts (.md or .docx)")
    parser.add_argument("draft", help="Path to Markdown or Word draft")
    parser.add_argument("--max-words", type=int, help="Maximum allowed body prose word count")
    parser.add_argument("--preset", choices=("brief", "manuscript", "thesis"), default="brief", help="Word layout preset for page estimation (default: brief)")
    parser.add_argument("--target-pages", type=float, default=None, help="Target printed A4 page budget (warns if estimate exceeds target by >15%)")
    parser.add_argument("--check-vancouver", action="store_true", help="Verify sequential first-appearance Vancouver numbering and References completeness")
    parser.add_argument("--us-english", action="store_true", help="Disable British English spelling check")
    parser.add_argument("--no-library-check", action="store_true", help="Skip Lab Reference Library check")
    parser.add_argument("--library-dir", help="Optional override path to Lab Reference Library")
    parser.add_argument("--forbidden", default="", help="Comma-separated confidential terms/names to block")
    parser.add_argument("--strict", action="store_true", help="Fail (exit 2) on warnings as well as errors")
    args = parser.parse_args(argv)

    p = Path(args.draft).expanduser().resolve()
    if not p.is_file():
        print(f"Draft not found: {p}", file=sys.stderr)
        return 2

    forbidden = [x.strip() for x in args.forbidden.split(",") if x.strip()]
    res = run_preflight(
        p,
        max_words=args.max_words,
        us_english=args.us_english,
        check_library=not args.no_library_check,
        library_dir=args.library_dir,
        forbidden=forbidden,
        preset=args.preset,
        target_pages=args.target_pages,
        check_vancouver=args.check_vancouver,
    )

    cap_txt = f" / {res['max_words']} max" if res["max_words"] else ""
    tgt_txt = f" / target {res['target_pages']:g}" if res["target_pages"] else ""
    pb = res["page_breakdown"]
    print(f"Pre-flight report for {p.name}:")
    print(f"  Body word count: {res['body_words']}{cap_txt}")
    print(
        f"  Estimated pages: {res['estimated_pages']:.1f} A4 ({pb['preset']} preset; "
        f"{pb['table_rows']} table rows, {pb['ref_count']} refs){tgt_txt}"
    )
    if res.get("vancouver"):
        vr = res["vancouver"]
        print(f"  Vancouver check: {vr['in_text_unique']} unique cited, {vr['ref_count']} numbered refs")
    c = res["citations"]
    print(f"  Library DOIs/keys: {c['matched']} matched, {c['unverified']} unverified, {c['missing']} missing")
    print(f"  Errors: {len(res['errors'])} | Warnings: {len(res['warnings'])}")
    for e in res["errors"]:
        print(f"  [ERROR] {e}")
    for w in res["warnings"]:
        print(f"  [WARN]  {w}")

    if res["errors"] or (args.strict and res["warnings"]):
        return 2
    print("PRE-FLIGHT PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
