#!/usr/bin/env python3
"""Pre-flight validator and Desktop/Mobile/Dark-Mode preview builder for Brevo HTML newsletters."""

from __future__ import annotations

import argparse
import html as html_lib
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


BRAND_SCRIPT_DIR = str(Path(__file__).resolve().parents[2] / "comms-brand-studio" / "scripts")
if BRAND_SCRIPT_DIR not in sys.path:
    sys.path.insert(0, BRAND_SCRIPT_DIR)

try:
    from brand_kit import load_brand  # type: ignore[import-not-found]
except Exception:
    load_brand = None  # type: ignore[assignment]


CSS_VAR_RE = re.compile(r"var\s*\(\s*--[a-zA-Z0-9_-]+")
SVG_TAG_RE = re.compile(r"<svg\b", re.IGNORECASE)
IMG_TAG_RE = re.compile(r"<img\b[^>]*>", re.IGNORECASE)
ALT_ATTR_RE = re.compile(r'\balt\s*=\s*(?:"([^"]*)"|\'([^\']*)\')', re.IGNORECASE)
PLACEHOLDER_RE = re.compile(r"(\{\{[A-Z0-9_]+\}\}|\[(?:TODO|TBD|INSERT|SET_)[^\]]*\])")
EM_DASH_RE = re.compile(r"\u2014")
SENSITIVE_TOPIC_RE = re.compile(
    r"\b(gambling harm|gambling disorder|suicid|self-harm|knife crime|youth violence)\b",
    re.IGNORECASE,
)
HELPLINE_RE = re.compile(
    r"(0808\s*8020\s*133|116\s*123|gamcare|samaritans|nhs\.uk|helpline|support service)",
    re.IGNORECASE,
)


def audit_brevo_html(raw_html: str, brand: Optional[Dict[str, Any]] = None) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []

    if CSS_VAR_RE.search(raw_html):
        errors.append("CSS custom properties (var(--...)) found in email HTML; compile inline hex values instead.")

    if SVG_TAG_RE.search(raw_html):
        errors.append("Raw <svg> tag found in Brevo email HTML; embed 2x Retina PNG on a solid white card instead.")

    if "{{ unsubscribe }}" not in raw_html and "{{unsubscribe}}" not in raw_html:
        errors.append("Missing mandatory Brevo '{{ unsubscribe }}' tag (PECR/UK GDPR).")

    if "{{ mirror }}" not in raw_html and "{{mirror}}" not in raw_html:
        warnings.append("Missing Brevo '{{ mirror }}' view-in-browser link.")

    if "max-width:600px" not in raw_html.replace(" ", "") and 'width="600"' not in raw_html:
        warnings.append("No 600px container width detected; verify email renders cleanly in Outlook/Gmail.")

    for match in IMG_TAG_RE.finditer(raw_html):
        tag = match.group(0)
        alt_m = ALT_ATTR_RE.search(tag)
        alt_val = (alt_m.group(1) or alt_m.group(2) or "").strip() if alt_m else ""
        if not alt_val:
            errors.append(f"Image tag missing non-empty alt attribute: {tag[:80]}")

    placeholders = PLACEHOLDER_RE.findall(raw_html)
    if placeholders:
        errors.append(f"Unresolved template placeholders found: {', '.join(sorted(set(placeholders))[:6])}")

    if EM_DASH_RE.search(raw_html):
        warnings.append("Em-dash (—) detected in email copy; replace with commas, colons, or full stops.")

    # PECR / UK GDPR legal footer checks
    lower = raw_html.lower()
    if "privacy" not in lower:
        errors.append("Missing privacy notice link/text in email footer (UK GDPR).")

    if brand:
        brevo = brand.get("brevo_compliance", {})
        entity = str(brevo.get("legal_entity", "")).strip()
        if entity and "[SET_" not in entity and entity.lower() not in lower:
            warnings.append(f"Brand legal entity '{entity}' not found in email footer.")

    # Topic-triggered safeguarding check
    if SENSITIVE_TOPIC_RE.search(raw_html) and not HELPLINE_RE.search(raw_html):
        errors.append("Sensitive topic (gambling harm, suicide, or violence) detected without UK helpline signposting.")

    return errors, warnings


def build_preview_html(raw_html: str, title: str) -> str:
    escaped = html_lib.escape(raw_html, quote=True)
    return f"""<!doctype html>
<html lang="en-GB">
<head>
  <meta charset="utf-8">
  <title>Brevo Preview: {html_lib.escape(title)}</title>
  <style>
    body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; background:#0F172A; color:#E2E8F0; padding:20px; }}
    h1 {{ font-size:18px; margin:0 0 14px; color:#F8FAFC; }}
    .grid {{ display:flex; flex-wrap:wrap; gap:20px; align-items:flex-start; }}
    .pane {{ background:#1E293B; border:1px solid #334155; border-radius:10px; padding:12px; }}
    .label {{ font-size:12px; font-weight:700; text-transform:uppercase; letter-spacing:0.06em; color:#94A3B8; margin-bottom:10px; }}
    iframe {{ border:1px solid #334155; border-radius:6px; background:#FFFFFF; display:block; }}
    .dark-frame {{ filter: invert(0.9) hue-rotate(180deg); }}
  </style>
</head>
<body>
  <h1>Brevo Pre-Flight Preview &mdash; {html_lib.escape(title)}</h1>
  <div class="grid">
    <div class="pane">
      <div class="label">Desktop (600px)</div>
      <iframe width="620" height="720" sandbox="" srcdoc="{escaped}"></iframe>
    </div>
    <div class="pane">
      <div class="label">Mobile (375px)</div>
      <iframe width="375" height="720" sandbox="" srcdoc="{escaped}"></iframe>
    </div>
    <div class="pane">
      <div class="label">Simulated Dark Mode (600px)</div>
      <iframe class="dark-frame" width="620" height="720" sandbox="" srcdoc="{escaped}"></iframe>
    </div>
  </div>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Brevo HTML newsletter & build local preview")
    parser.add_argument("html_file", help="Path to HTML newsletter file")
    parser.add_argument("--brand", default=None, help="Optional Brand Kit slug")
    parser.add_argument("--preview", action="store_true", help="Write side-by-side Desktop/Mobile/Dark preview HTML")
    parser.add_argument("--preview-out", default=None, help="Optional custom output path for preview HTML")
    args = parser.parse_args()

    p = Path(args.html_file).expanduser().resolve()
    raw = p.read_text(encoding="utf-8")

    brand = None
    if args.brand and load_brand is not None:
        try:
            brand, _ = load_brand(args.brand)
        except Exception:
            brand = None

    errors, warnings = audit_brevo_html(raw, brand)
    print(f"Brevo Pre-Flight: {p.name}")
    for e in errors:
        print(f"  [ERROR] {e}")
    for w in warnings:
        print(f"  [WARN]  {w}")
    if not errors and not warnings:
        print("  [PASS]  0 errors, 0 warnings.")
    elif not errors:
        print(f"  [PASS WITH WARNINGS] 0 errors, {len(warnings)} warning(s).")

    if args.preview:
        out_p = Path(args.preview_out) if args.preview_out else p.with_name(f"{p.stem}_preview.html")
        out_p.write_text(build_preview_html(raw, p.name), encoding="utf-8")
        print(f"  [PREVIEW] {out_p}")

    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
