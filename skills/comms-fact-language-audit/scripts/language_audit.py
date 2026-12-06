#!/usr/bin/env python3
"""Deterministic Layer-1 Fact & Language QA linter for Floor 2 (Comms Studio)."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


PLUGIN_ROOT = Path(__file__).resolve().parents[3]
TEMPLATE_RULEPACKS_DIR = PLUGIN_ROOT / "skills" / "comms-fact-language-audit" / "templates"
BRAND_SCRIPT_DIR = str(PLUGIN_ROOT / "skills" / "comms-brand-studio" / "scripts")
if BRAND_SCRIPT_DIR not in sys.path:
    sys.path.insert(0, BRAND_SCRIPT_DIR)

try:
    from brand_kit import get_comms_dir, load_brand  # type: ignore[import-not-found]
except Exception:
    get_comms_dir = None  # type: ignore[assignment]
    load_brand = None  # type: ignore[assignment]


US_SPELLING_MAP = {
    "stigmatizing": "stigmatising",
    "stigmatize": "stigmatise",
    "behavior": "behaviour",
    "behaviors": "behaviours",
    "optimize": "optimise",
    "optimizing": "optimising",
    "analyze": "analyse",
    "analyzing": "analysing",
    "summarize": "summarise",
    "program": "programme (unless software program)",
    "centered": "centred",
    "organization": "organisation",
}
AI_CLICHES = [
    r"\bdelve into\b",
    r"\bin today's fast-paced world\b",
    r"\bgame-changer\b",
    r"\bunlock the power of\b",
    r"\bgroundbreaking\b",
    r"\btapestry of\b",
]
RELATIVE_RISK_RE = re.compile(
    r"\b(doubles?|triples?|quadruples?|\d+(?:\.\d+)?x\s+(?:higher|greater|more likely)|twice as likely|three times as likely)\b",
    re.IGNORECASE,
)
ABSOLUTE_CONTEXT_RE = re.compile(
    r"(\bper\s+\d|out of\s+\d|\bfrom\s+\d+(?:\.\d+)?%\s+to\s+\d+(?:\.\d+)?%|\bbaseline\b|\babsolute\b|\bn\s*=\s*\d)",
    re.IGNORECASE,
)
STAT_CLAIM_RE = re.compile(r"\b\d+(?:\.\d+)?\s*(?:%|(?:percent|per cent|million|thousand)\b)", re.IGNORECASE)
CITE_MARKER_RE = re.compile(r"(\[[0-9,\s-]+\]|@[A-Za-z][A-Za-z0-9_:-]+|doi:\s*10\.|<!--\s*source:|\([A-Z][a-z]+(?:\s+et\s+al\.)?,?\s*\d{4}\))")
SENSITIVE_SAFEGUARD_RE = re.compile(
    r"\b(gambling harm|gambling disorder|suicid|self-harm|knife crime|youth violence)\b",
    re.IGNORECASE,
)
UK_HELPLINE_RE = re.compile(
    r"(0808\s*8020\s*133|116\s*123|gamcare|samaritans|nhs\.uk|national gambling helpline|helpline|support service)",
    re.IGNORECASE,
)
HASHTAG_RE = re.compile(r"(?<!\w)#([A-Za-z0-9_]+)")


def _strip_html(text: str) -> str:
    if "<html" in text.lower() or "<table" in text.lower() or "<p" in text.lower():
        no_style = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", text, flags=re.IGNORECASE | re.DOTALL)
        return re.sub(r"<[^>]+>", " ", no_style)
    return text


def _quote_spans(text: str) -> List[Tuple[int, int]]:
    spans: List[Tuple[int, int]] = []
    for m in re.finditer(r'("[^"\n]{2,400}"|\u201c[^\u201d\n]{2,400}\u201d|\'[^\'\n]{4,300}\')', text):
        spans.append((m.start(), m.end()))
    return spans


def _inside_spans(pos: int, spans: List[Tuple[int, int]]) -> bool:
    return any(s <= pos < e for s, e in spans)


def _count_syllables(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    groups = re.findall(r"[aeiouy]{1,2}", w)
    return max(1, len(groups))


def readability_metrics(plain_text: str) -> Dict[str, Any]:
    sentences = [s.strip() for s in re.split(r"[.!?]+", plain_text) if len(s.strip().split()) >= 2]
    words = re.findall(r"\b[A-Za-z][A-Za-z'-]*\b", plain_text)
    if not words or not sentences:
        return {"words": len(words), "sentences": len(sentences), "fk_grade": 0.0, "avg_sentence_len": 0.0}
    syllables = sum(_count_syllables(w) for w in words)
    asl = len(words) / len(sentences)
    asw = syllables / len(words)
    fk_grade = round(0.39 * asl + 11.8 * asw - 15.59, 1)
    return {
        "words": len(words),
        "sentences": len(sentences),
        "avg_sentence_len": round(asl, 1),
        "fk_grade": fk_grade,
    }


def load_rulepack(rulepack_id: str) -> Optional[Dict[str, Any]]:
    clean = re.sub(r"[^a-zA-Z0-9_-]", "", rulepack_id)
    candidates: List[Path] = []
    if get_comms_dir is not None:
        candidates.append(get_comms_dir() / "rulepacks" / f"{clean}.json")
    else:
        candidates.append(Path.home() / ".gemini" / "brummie-lab-comms" / "rulepacks" / f"{clean}.json")
    candidates.append(TEMPLATE_RULEPACKS_DIR / f"{clean}.json")
    for c in candidates:
        if c.is_file():
            return json.loads(c.read_text(encoding="utf-8"))
    return None


def audit_text(
    raw_text: str,
    strictness: str = "strict-academic",
    rulepack_ids: Optional[List[str]] = None,
) -> Dict[str, Any]:
    plain = _strip_html(raw_text)
    q_spans = _quote_spans(plain)
    errors: List[str] = []
    warnings: List[str] = []
    quote_checks: List[str] = []

    # 1. Em-dashes & unresolved placeholders
    if "\u2014" in plain:
        warnings.append("Em-dash (—) detected; replace with commas, colons, or full stops.")
    if re.search(r"\[(?:TODO|TBD|INSERT|VERIFY)[^\]]*\]", plain):
        errors.append("Unresolved [TODO]/[TBD]/[INSERT]/[VERIFY] placeholder present.")

    # 2. British English spelling check (skip reference/DOI lines so official journal titles like 'Violent Behavior' do not trigger false positives)
    prose_lines = "\n".join(
        ln for ln in plain.splitlines()
        if "doi:" not in ln.lower() and not re.search(r"10\.\d{4,}/", ln)
    )
    for us, uk in US_SPELLING_MAP.items():
        if re.search(rf"\b{re.escape(us)}\b", prose_lines, re.IGNORECASE):
            warnings.append(f"US spelling '{us}' detected; prefer UK British English '{uk}'.")

    # 3. AI cliché check
    for pat in AI_CLICHES:
        m = re.search(pat, plain, re.IGNORECASE)
        if m:
            warnings.append(f"Generic AI phrasing '{m.group(0)}' detected; rewrite in plain human English.")

    # 4. Accessibility: camelCase hashtags for multi-word tags
    for hm in HASHTAG_RE.finditer(plain):
        tag = hm.group(1)
        if len(tag) >= 14 and tag.islower():
            warnings.append(f"Long lowercase hashtag '#{tag}' hurts screen-reader accessibility; use camelCase.")

    # 5. Strict-academic evidence checks: No Orphan Numbers + Absolute Risk denominator
    if strictness == "strict-academic":
        stats = STAT_CLAIM_RE.findall(plain)
        if stats and not CITE_MARKER_RE.search(raw_text):
            errors.append(
                "No-Orphan-Numbers violation (strict-academic): empirical figures found without any citekey, DOI, or <!-- source: ... --> link."
            )
        if RELATIVE_RISK_RE.search(plain) and not ABSOLUTE_CONTEXT_RE.search(plain):
            errors.append(
                "Denominator-free relative risk claim detected (e.g. 'doubles the risk'); include baseline or absolute rate alongside relative risk."
            )

    # 6. Domain rulepacks (quote-aware!)
    loaded_packs: List[str] = []
    for rp_id in rulepack_ids or []:
        rp = load_rulepack(rp_id)
        if not rp:
            warnings.append(f"Requested rulepack '{rp_id}' not found.")
            continue
        loaded_packs.append(rp.get("id", rp_id))
        for term in rp.get("terms", []):
            pat = term.get("pattern", "")
            if not pat:
                continue
            for m in re.finditer(pat, plain, re.IGNORECASE):
                in_quote = _inside_spans(m.start(), q_spans)
                msg = (
                    f"[{rp.get('id')} {term.get('principle', '')}] Matched '{m.group(0)}'. "
                    f"Prefer: {term.get('replacement', '')} ({term.get('rationale', '')})"
                )
                if in_quote and term.get("quote_aware", True):
                    quote_checks.append(
                        f"Quote-aware check (Words Matter P2/P3): '{m.group(0)}' appears inside quotation marks — verify consented self-identification rather than auto-rewriting."
                    )
                elif term.get("severity") == "error":
                    errors.append(msg)
                else:
                    warnings.append(msg)

    # 7. Topic-triggered UK Safeguarding & Signposting Gate
    if SENSITIVE_SAFEGUARD_RE.search(plain) and not UK_HELPLINE_RE.search(plain):
        errors.append(
            "Safeguarding & Signposting Gate: gambling harm, suicide, or violence topic detected without verified UK helpline signposting (e.g. National Gambling Helpline 0808 8020 133 or Samaritans 116 123)."
        )

    read = readability_metrics(plain)
    if read["fk_grade"] > 13.0:
        warnings.append(
            f"High reading grade (Flesch-Kincaid {read['fk_grade']}); simplify sentences for plain-English public audiences."
        )

    verdict = "BLOCK" if errors else ("REVISE" if warnings else "PASS")
    return {
        "verdict": verdict,
        "strictness": strictness,
        "rulepacks_loaded": loaded_packs,
        "readability": read,
        "errors": errors,
        "warnings": warnings,
        "quote_checks": quote_checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Layer-1 Fact & Language QA linter")
    parser.add_argument("input_file", help="Path to Markdown, text, or HTML draft")
    parser.add_argument("--brand", default=None, help="Optional Brand Kit slug")
    parser.add_argument("--strictness", default=None, choices=["strict-academic", "brand-accurate"])
    parser.add_argument("--rulepack", action="append", default=[], help="Additional domain rulepack ID")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    strictness = args.strictness or "strict-academic"
    rulepacks = list(args.rulepack)
    if args.brand and load_brand is not None:
        try:
            bdata, _ = load_brand(args.brand)
            if not args.strictness:
                strictness = bdata.get("evidence_strictness", strictness)
            for rp in bdata.get("domain_rulepacks", []):
                if rp not in rulepacks:
                    rulepacks.append(rp)
        except Exception:
            pass

    if not rulepacks:
        rulepacks = ["words-matter-gambling"]

    text = Path(args.input_file).expanduser().resolve().read_text(encoding="utf-8")
    res = audit_text(text, strictness=strictness, rulepack_ids=rulepacks)

    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(f"Fact & Language Audit [{res['verdict']}] (mode={res['strictness']}, FK={res['readability']['fk_grade']})")
        for e in res["errors"]:
            print(f"  [BLOCK] {e}")
        for w in res["warnings"]:
            print(f"  [WARN]  {w}")
        for q in res["quote_checks"]:
            print(f"  [QUOTE] {q}")
        if res["verdict"] == "PASS" and not res["quote_checks"]:
            print("  [PASS]  Layer-1 deterministic checks clean. Proceed to Layer-2 semantic & visual audit.")

    return 1 if res["verdict"] == "BLOCK" else 0


if __name__ == "__main__":
    raise SystemExit(main())
