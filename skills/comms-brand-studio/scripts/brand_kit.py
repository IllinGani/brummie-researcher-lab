#!/usr/bin/env python3
"""Zero-dependency CLI for managing private Brummie Lab Brand Kits outside GitHub."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple


PLUGIN_ROOT = Path(__file__).resolve().parents[3]
TEMPLATE_BRAND = PLUGIN_ROOT / "skills" / "comms-brand-studio" / "templates" / "example-brand.json"
HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")


def get_comms_dir() -> Path:
    env_dir = os.environ.get("BRUMMIE_COMMS_DIR", "").strip()
    if env_dir:
        return Path(env_dir).expanduser()
    return Path.home() / ".gemini" / "brummie-lab-comms"


def get_brands_dir() -> Path:
    return get_comms_dir() / "brands"


def list_brand_files() -> List[Path]:
    bdir = get_brands_dir()
    if bdir.is_dir():
        found = sorted(p for p in bdir.glob("*.json") if p.is_file())
        if found:
            return found
    return [TEMPLATE_BRAND] if TEMPLATE_BRAND.is_file() else []


def load_brand(slug: str) -> Tuple[Dict[str, Any], Path]:
    clean = re.sub(r"[^a-zA-Z0-9_-]", "", slug).lower()
    bdir = get_brands_dir()
    candidate = bdir / f"{clean}.json"
    if candidate.is_file():
        return json.loads(candidate.read_text(encoding="utf-8")), candidate
    if clean in ("example-brand", "example", "default") and TEMPLATE_BRAND.is_file():
        return json.loads(TEMPLATE_BRAND.read_text(encoding="utf-8")), TEMPLATE_BRAND
    raise FileNotFoundError(f"Brand kit '{slug}' not found in {bdir}")


def validate_brand_dict(data: Dict[str, Any]) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []

    for key in ("slug", "display_name", "handle", "evidence_strictness", "palette"):
        if not data.get(key):
            errors.append(f"Missing required field: {key}")

    strictness = data.get("evidence_strictness", "")
    if strictness not in ("strict-academic", "brand-accurate"):
        errors.append("evidence_strictness must be 'strict-academic' or 'brand-accurate'")

    palette = data.get("palette", {})
    if isinstance(palette, dict):
        for col_key in ("primary", "secondary", "accent", "background_light", "text_light"):
            val = str(palette.get(col_key, ""))
            if not HEX_RE.match(val):
                errors.append(f"palette.{col_key} must be a 6-digit hex colour (got '{val}')")
    else:
        errors.append("palette must be a JSON object")

    firewall = data.get("commercial_firewall", {})
    if not isinstance(firewall, dict):
        errors.append("Missing commercial_firewall object")
    else:
        if not firewall.get("brevo_list_segment"):
            errors.append("commercial_firewall.brevo_list_segment is required to isolate subscriber lists")
        if firewall.get("no_learner_pii") is not True:
            errors.append("commercial_firewall.no_learner_pii must be true (UK Children's Code & GDPR)")
        if strictness == "strict-academic" and firewall.get("ban_cross_brand_commercial_ctas") is not True:
            warnings.append("strict-academic brand should set commercial_firewall.ban_cross_brand_commercial_ctas=true")

    brevo = data.get("brevo_compliance", {})
    if not isinstance(brevo, dict):
        errors.append("Missing brevo_compliance object")
    else:
        for bkey in ("legal_entity", "postal_address", "privacy_url"):
            val = str(brevo.get(bkey, "")).strip()
            if not val:
                errors.append(f"brevo_compliance.{bkey} is required for PECR/UK GDPR")
            elif "[SET_" in val or "TODO" in val.upper():
                warnings.append(f"brevo_compliance.{bkey} still contains placeholder '{val}' (replace before live sending)")
        req_tags = brevo.get("required_tags", [])
        if "{{ unsubscribe }}" not in req_tags:
            errors.append("brevo_compliance.required_tags must include '{{ unsubscribe }}'")

    tools = data.get("tool_workspaces", {})
    if isinstance(tools, dict):
        if strictness == "brand-accurate" and not tools.get("remotion_licensed", False):
            warnings.append("remotion_licensed is false: commercial Remotion renders are blocked (use FFmpeg fallback until licensed)")

    return errors, warnings


def export_css_tokens(data: Dict[str, Any]) -> str:
    pal = data.get("palette", {})
    typo = data.get("typography", {})
    slug = data.get("slug", "brand")
    lines = [
        f"/* Web App & Microsite CSS Tokens for '{slug}' */",
        "/* DO NOT USE CSS CUSTOM PROPERTIES INSIDE BREVO HTML EMAILS — compile inline hex styles instead. */",
        ":root {",
        f"  --brand-primary: {pal.get('primary', '#0F3D5E')};",
        f"  --brand-secondary: {pal.get('secondary', '#14B8A6')};",
        f"  --brand-accent: {pal.get('accent', '#F59E0B')};",
        f"  --brand-bg-light: {pal.get('background_light', '#F8FAFC')};",
        f"  --brand-bg-dark: {pal.get('background_dark', '#0B1928')};",
        f"  --brand-text-light: {pal.get('text_light', '#0F172A')};",
        f"  --brand-text-dark: {pal.get('text_dark', '#F8FAFC')};",
        f"  --brand-font-heading: {typo.get('heading', 'sans-serif')};",
        f"  --brand-font-body: {typo.get('body', 'sans-serif')};",
        f"  --brand-font-mono: {typo.get('mono', 'monospace')};",
        "}",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Manage private Brummie Lab Brand Kits")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="List available local Brand Kits")

    p_show = sub.add_parser("show", help="Show a Brand Kit JSON")
    p_show.add_argument("slug")

    p_val = sub.add_parser("validate", help="Validate governance, Brevo PECR/GDPR, and Remotion licence fields")
    p_val.add_argument("slug")
    p_val.add_argument("--require-remotion-licence", action="store_true")

    p_css = sub.add_parser("css", help="Export CSS custom properties (web apps only, never Brevo email)")
    p_css.add_argument("slug")
    p_css.add_argument("--out", help="Optional CSS output file path")

    p_scaf = sub.add_parser("scaffold-campaign", help="Scaffold standard 01_briefs..04_approved_renders folders")
    p_scaf.add_argument("slug")
    p_scaf.add_argument("target_dir")

    args = parser.parse_args()

    if args.cmd == "list":
        files = list_brand_files()
        summary = []
        for f in files:
            try:
                d = json.loads(f.read_text(encoding="utf-8"))
                summary.append({
                    "slug": d.get("slug", f.stem),
                    "display_name": d.get("display_name", f.stem),
                    "handle": d.get("handle", ""),
                    "strictness": d.get("evidence_strictness", ""),
                    "primary": d.get("palette", {}).get("primary", ""),
                    "source": "local" if f != TEMPLATE_BRAND else "template",
                })
            except Exception as exc:
                summary.append({"slug": f.stem, "error": str(exc)})
        print(json.dumps(summary, indent=2))
        return 0

    if args.cmd == "show":
        data, path = load_brand(args.slug)
        print(json.dumps({"path": str(path), "brand": data}, indent=2))
        return 0

    if args.cmd == "validate":
        data, path = load_brand(args.slug)
        errors, warnings = validate_brand_dict(data)
        if args.require_remotion_licence:
            licensed = bool(data.get("tool_workspaces", {}).get("remotion_licensed", False))
            if not licensed:
                errors.append("Commercial Remotion render blocked: tool_workspaces.remotion_licensed is false")
        print(f"Brand Kit: {data.get('slug')} ({path})")
        for e in errors:
            print(f"  [ERROR] {e}")
        for w in warnings:
            print(f"  [WARN]  {w}")
        if not errors and not warnings:
            print("  [PASS]  All governance, firewall, and Brevo checks passed.")
        elif not errors:
            print(f"  [PASS WITH WARNINGS] 0 errors, {len(warnings)} warning(s).")
        return 1 if errors else 0

    if args.cmd == "css":
        data, _ = load_brand(args.slug)
        css = export_css_tokens(data)
        if args.out:
            out_p = Path(args.out)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(css, encoding="utf-8")
            print(f"Wrote web CSS tokens to {out_p}")
        else:
            print(css)
        return 0

    if args.cmd == "scaffold-campaign":
        data, _ = load_brand(args.slug)
        root = Path(args.target_dir).expanduser().resolve()
        for sub_name in ("01_briefs", "02_drafts", "03_review", "04_approved_renders"):
            (root / sub_name).mkdir(parents=True, exist_ok=True)
        readme = root / "01_briefs" / "CAMPAIGN_META.json"
        if not readme.exists():
            readme.write_text(
                json.dumps(
                    {
                        "brand_slug": data.get("slug"),
                        "evidence_strictness": data.get("evidence_strictness"),
                        "consent_verified": False,
                        "embargo_cleared": False,
                        "naming_convention": "YYYY-MM-DD_<brand>_<slug>_v01",
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )
        print(f"Scaffolded campaign folders at {root}")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
