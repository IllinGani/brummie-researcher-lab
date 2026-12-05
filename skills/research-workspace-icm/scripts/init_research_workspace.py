#!/usr/bin/env python3
"""Zero-dependency ICM-inspired Research Workspace Scaffolder & Walk-Test Validator.

Creates self-explanatory, cold-start-ready academic project directories with numbered stage
folders, a root PROJECT_MAP.md, concise CONTEXT.md stage contracts, and an automated Walk Test
so any fresh Antigravity session or lab specialist can pick up multi-week studies immediately.
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple


STAGES: List[Tuple[str, str, str, str, str]] = [
    (
        "_reference",
        "Stable Reference Context",
        "Read-only study protocol, target journal/funder guidelines, ethics approvals, and locked decisions.",
        "None (stable anchor material).",
        "Reference briefs, data dictionaries, DAGs, funder briefs.",
    ),
    (
        "01_protocol",
        "Protocol & Registration",
        "Study design, PICO/SPIDER framing, Statistical Analysis Plan (SAP), PIRIT PPIE plan, PROSPERO/OSF drafts.",
        "Briefs from `_reference/`.",
        "Frozen protocol, SAP, search strategy, and governance checklist.",
    ),
    (
        "02_data_raw",
        "Raw Data (Read-Only)",
        "Immutable source datasets, RIS/CSV exports, or transcripts. Never overwrite files inside this folder.",
        "Approved source extracts or open-source tables.",
        "Read-only source files plus `DATA_MANIFEST.md`.",
    ),
    (
        "03_analysis",
        "Analysis Scripts & Derived Data",
        "Reproducible Python/Stata/R scripts, cleaning pipelines, model diagnostics, and derived tables.",
        "Read-only inputs from `02_data_raw/` and frozen SAP in `01_protocol/`.",
        "Numbered scripts (`01_clean.py`, `02_table1.py`, `03_models.py`) and derived logs.",
    ),
    (
        "04_outputs",
        "Tables & Publication Figures",
        "Publication-ready Table 1, regression tables, Okabe-Ito PNG + SVG figures, and joint displays.",
        "Derived results from `03_analysis/`.",
        "Formatted Markdown/CSV tables and 300+ DPI PNG + SVG figures.",
    ),
    (
        "05_manuscript_docx",
        "Drafts & Word (.docx) Deliverables",
        "Cohesive British English manuscript drafts, grant narratives, and exported Word (`.docx`) files.",
        "Verified citations from Lab Library + outputs from `04_outputs/`.",
        "Pre-flight checked `.md` and `.docx` deliverables.",
    ),
    (
        "06_review_and_submission",
        "Independent Peer Review & Submission Pack",
        "Independent Reviewer #2 critiques, pre-flight audit reports, rebuttal tables, cover letters, and final packs.",
        "Complete drafts from `05_manuscript_docx/`.",
        "Audit log, rebuttal `.docx`, EQUATOR checklist, and final submission bundle.",
    ),
]

STALE_NAME_RE = re.compile(r"(?:_final_final|_final2|_v99|copy\s*\(\d+\))", re.IGNORECASE)
MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#]+)\)")


def _today() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def cmd_init(args: argparse.Namespace) -> int:
    root = Path(args.directory).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)

    stage_rows = []
    for folder, label, purpose, inputs, outputs in STAGES:
        stage_dir = root / folder
        stage_dir.mkdir(parents=True, exist_ok=True)
        ctx = stage_dir / "CONTEXT.md"
        if not ctx.exists() or args.force:
            ctx.write_text(
                "\n".join(
                    [
                        f"# {folder}: {label}",
                        "",
                        f"Purpose: {purpose}",
                        f"Inputs: {inputs}",
                        f"Outputs: {outputs}",
                        "Owner: Assign lead specialist before starting this stage.",
                        "Completion Gate: Verify outputs are saved cleanly, dated (`YYYY-MM-DD_...`), and linked from `PROJECT_MAP.md`.",
                        "",
                    ]
                ),
                encoding="utf-8",
            )
        stage_rows.append(f"| `{folder}/` | {label} | Pending | See `{folder}/CONTEXT.md` |")

    pmap = root / "PROJECT_MAP.md"
    if not pmap.exists() or args.force:
        pmap.write_text(
            "\n".join(
                [
                    f"# {args.title}",
                    "",
                    f"Project Type: {args.type}",
                    f"Initialised: {_today()}",
                    "Current Active Stage: `01_protocol/`",
                    "Shared Reference Library Tag: `" + re.sub(r"[^a-z0-9]+", "-", args.title.lower()).strip("-")[:40] + "`",
                    "",
                    "## Cold-Start Orientation (Read First)",
                    "",
                    "Any specialist joining this project in a fresh session should read this map, check `_reference/` for locked briefs or funder rules, and read the `CONTEXT.md` inside their assigned stage folder before editing any files. Raw files in `02_data_raw/` are strictly read-only.",
                    "",
                    "## Stage Map and Status",
                    "",
                    "| Stage Folder | Scope | Status | Contract |",
                    "| :--- | :--- | :--- | :--- |",
                    *stage_rows,
                    "",
                    "## Locked Decisions Log",
                    "",
                    f"- {_today()}: Workspace initialised using Brummie Researcher Lab ICM structure.",
                    "",
                ]
            ),
            encoding="utf-8",
        )

    print(f"Initialised ICM research workspace at {root}")
    print(f"  Root map: {pmap}")
    print(f"  Stages created: {len(STAGES)}")
    return 0


def cmd_walk_test(args: argparse.Namespace) -> int:
    root = Path(args.directory).expanduser().resolve()
    if not root.is_dir():
        print(f"Workspace directory not found: {root}", file=sys.stderr)
        return 2

    errors: List[str] = []
    warnings: List[str] = []

    pmap = root / "PROJECT_MAP.md"
    if not pmap.is_file():
        errors.append("Missing root PROJECT_MAP.md (cold-start agent cannot orient).")
    else:
        txt = pmap.read_text(encoding="utf-8", errors="replace")
        if "Current Active Stage:" not in txt:
            warnings.append("PROJECT_MAP.md does not declare 'Current Active Stage:'.")

    for folder, _label, _p, _i, _o in STAGES:
        sd = root / folder
        if not sd.is_dir():
            errors.append(f"Missing stage folder: {folder}/")
            continue
        ctx = sd / "CONTEXT.md"
        if not ctx.is_file() or ctx.stat().st_size < 40:
            errors.append(f"Missing or empty stage contract: {folder}/CONTEXT.md")

    # Check for stale naming patterns and broken relative Markdown links
    for p in root.rglob("*"):
        if not p.is_file() or p.name.startswith("."):
            continue
        if STALE_NAME_RE.search(p.name):
            warnings.append(f"Messy version filename detected: {p.relative_to(root)}")
        if p.suffix.lower() == ".md":
            content = p.read_text(encoding="utf-8", errors="replace")
            for target in MD_LINK_RE.findall(content):
                t = target.strip()
                if t.startswith(("http://", "https://", "mailto:", "file://", "customization://")):
                    continue
                resolved = (p.parent / t).resolve()
                if not resolved.exists():
                    warnings.append(f"Broken relative link in {p.relative_to(root)} -> {t}")

    print(f"ICM Walk Test for {root.name}:")
    print(f"  Errors: {len(errors)} | Warnings: {len(warnings)}")
    for e in errors:
        print(f"  [ERROR] {e}")
    for w in warnings:
        print(f"  [WARN]  {w}")

    if errors or (args.strict and warnings):
        return 2
    print("WALK TEST PASSED: cold-start ready")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Brummie Researcher Lab ICM workspace scaffolder and Walk Test")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialise a numbered ICM research project workspace")
    p_init.add_argument("directory", help="Target project directory path")
    p_init.add_argument("--title", required=True, help="Human-readable study or grant title")
    p_init.add_argument(
        "--type",
        choices=("phd-chapter", "systematic-review", "grant-bid", "policy-eval", "commentary"),
        default="policy-eval",
    )
    p_init.add_argument("--force", action="store_true", help="Overwrite existing PROJECT_MAP.md and CONTEXT.md files")

    p_wt = sub.add_parser("walk-test", help="Validate whether a cold-start agent can navigate the project cleanly")
    p_wt.add_argument("directory", help="Project directory to audit")
    p_wt.add_argument("--strict", action="store_true", help="Fail on warnings as well as errors")

    args = parser.parse_args(argv)
    return cmd_init(args) if args.command == "init" else cmd_walk_test(args)


if __name__ == "__main__":
    raise SystemExit(main())
