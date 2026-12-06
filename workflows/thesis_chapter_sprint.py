"""Brummie Researcher Lab Workflow: PhD Thesis Chapter Sprint (Two-Gate Verified).

Packages the proven thesis chapter pipeline:
  Phase 1: One-shot extraction (thesis_extract.py) -> shared read-only extracted_cache/
  Phase 2: Evidence Matrix & Spec (THESIS_EVIDENCE_MATRIX.md) + Stage-1 Academic Spec Audit
  Phase 3: Synthesis & Chapter Drafting (Academic Editor) + UK PhD Word export (--preset thesis)
  Phase 4: Gate 1 Automated Checks (preflight_check.py --check-vancouver + lab_library.py audit --strict)
           & Dual Gate 2 Cold-Start Audit (Peer Reviewer #2 + Fact & Grounding Challenger)
  Phase 5: Surgical Repair, Re-Verification & Final Thesis Word Export

Run via Antigravity `run_workflow`:
  Args = {
    "source_dir": "/abs/path/to/Thesis_material",
    "output_dir": "/abs/path/to/Chapter_7_discussion",
    "chapter_title": "Chapter 7: General Discussion",
    "target_words": 8000,
    "target_pages": 30
  }
"""

source_dir = args.get("source_dir", ".")
output_dir = args.get("output_dir", "./chapter_sprint")
chapter_title = args.get("chapter_title", "Chapter 7: General Discussion")
target_words = int(args.get("target_words", 8000))
target_pages = float(args.get("target_pages", 30))
cache_dir = f"{output_dir}/extracted_cache"

SUMMARY_SCHEMA = {
    "type": "object",
    "properties": {
        "file_path": {"type": "string"},
        "summary": {"type": "string"},
    },
    "required": ["file_path", "summary"],
}

AUDIT_SCHEMA = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string", "enum": ["PASS", "REVISE"]},
        "report_path": {"type": "string"},
        "summary": {"type": "string"},
    },
    "required": ["verdict", "report_path", "summary"],
}

phase("1. One-Shot Thesis Material Extraction (Shared Cache)")
extract_res = await agent(
    prompt=(
        f"Run the bundled one-shot extractor on '{source_dir}' once so all downstream specialists share one verified text cache:\n"
        f"  python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/word-manuscript-prep/scripts/thesis_extract.py "
        f"'{source_dir}' --out-dir '{cache_dir}'\n\n"
        f"Inspect '{cache_dir}/INDEX.md' and '{cache_dir}/manifest.json', flag any duplicate chapter versions by SHA-256 or mtime, "
        f"and report the canonical latest file for each chapter and supplementary CSV."
    ),
    schema=SUMMARY_SCHEMA,
    role="Lab Administrator (One-Shot Thesis Cache)",
    type_name="lab-administrator",
    model="flash",
)
log("Cached thesis index:", extract_res["file_path"])

phase("2. Thesis Evidence Matrix & Stage-1 Spec Audit")
matrix_res = await agent(
    prompt=(
        f"Read '{cache_dir}/INDEX.md' and the cached chapter/CSV files in '{cache_dir}/' (do NOT re-parse raw .docx/.pdf files).\n"
        f"Also query the shared Lab Reference Library in one batch using:\n"
        f"  python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/lab-reference-library/scripts/lab_library.py search --any '<comma-separated key authors/topics>' --format compact\n\n"
        f"Build '{output_dir}/01_spec/THESIS_EVIDENCE_MATRIX.md' mapping every empirical finding, exact denominator, effect size, confidence interval, "
        f"subgroup gradient, sensitivity result, and verified citation across chapters, plus a chapter outline for '{chapter_title}' (~{target_words} body words). "
        f"Save any newly discovered DOIs to '{output_dir}/01_spec/refs_to_file.txt'."
    ),
    schema=SUMMARY_SCHEMA,
    role="Public Health Reviewer (Thesis Spec & Evidence Miner)",
    type_name="public-health-reviewer",
    model="inherit",
)

spec_audit = await agent(
    prompt=(
        f"Perform an independent Stage-1 Academic Spec Audit of '{matrix_res['file_path']}' against the cached chapters and CSV summaries in '{cache_dir}/'. "
        f"Check version reconciliation, exact numbers, denominators, and missing chapter links. Save critique to '{output_dir}/03_review/SPEC_AUDIT_REPORT.md'."
    ),
    schema=AUDIT_SCHEMA,
    role="Peer Reviewer #2 (Academic Spec Auditor)",
    type_name="peer-reviewer",
    model="inherit",
)
log("Spec audit:", spec_audit["verdict"], spec_audit["report_path"])

phase("3. Chapter Synthesis Draft & UK PhD Thesis Word Export")
draft_res = await agent(
    prompt=(
        f"Read '{matrix_res['file_path']}', '{spec_audit['report_path']}', and relevant cached files in '{cache_dir}/'.\n"
        f"Draft '{chapter_title}' (~{target_words} body words) in cohesive British English (zero em-dashes, zero horizontal dividers, zero inline bolding in body paragraphs, "
        f"sequential Vancouver citations verified against the shared Lab Reference Library, and chapter-numbered Table/Figure captions).\n"
        f"Save:\n"
        f"  1. '{output_dir}/Chapter_Draft_v0.1.md'\n"
        f"  2. '{output_dir}/Chapter_Verification_and_Gaps_Log.md' (every empirical claim mapped to its source file + any genuine evidence gaps)\n"
        f"Then export Word (.docx) with UK PhD binding margins and automated Gate 1 checks:\n"
        f"  python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/word-manuscript-prep/scripts/md_to_academic_docx.py "
        f"'{output_dir}/Chapter_Draft_v0.1.md' '{output_dir}/Chapter_Draft_v0.1.docx' "
        f"--preset thesis --preflight --check-vancouver --target-pages {target_pages:g}\n"
        f"And run:\n"
        f"  python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/lab-reference-library/scripts/lab_library.py audit '{output_dir}/Chapter_Draft_v0.1.md' --strict"
    ),
    schema=SUMMARY_SCHEMA,
    role="Academic Editor (Thesis Synthesis Writer)",
    type_name="academic-editor",
    model="inherit",
)
log("Initial chapter draft:", draft_res["file_path"])

phase("4. Dual Gate 2 Cold-Start Audit (Peer Reviewer #2 + Fact & Grounding Challenger)")
gate2_specs = [
    (
        "peer-reviewer",
        "inherit",
        "Peer Reviewer #2 (Viva Examiner Audit)",
        f"Perform an independent cold-start UK PhD viva examiner critique of '{output_dir}/Chapter_Draft_v0.1.md' against '{matrix_res['file_path']}' and '{cache_dir}/'. "
        f"Audit theoretical contribution, causal overclaiming, methodological limitations, structure, and UK thesis conventions. Do not edit the draft; write critique to '{output_dir}/03_review/peer_review_v0.1.md'.",
    ),
    (
        "fact-language-checker",
        "inherit",
        "Fact & Grounding Challenger",
        f"Adversarially verify every numeric token, percentage, confidence interval, denominator, and numbered Vancouver citation in '{output_dir}/Chapter_Draft_v0.1.md' "
        f"against '{cache_dir}/' and lab_library.py (run preflight_check.py --check-vancouver and lab_library.py audit --strict). "
        f"Flag any numeric drift, year/volume/pages mismatch, or ungrounded claim in '{output_dir}/03_review/grounding_audit_v0.1.md'.",
    ),
]

gate2 = await parallel(
    gate2_specs,
    lambda s: agent(
        prompt=s[3],
        schema=AUDIT_SCHEMA,
        role=s[2],
        type_name=s[0],
        model=s[1],
    ),
)
log("Gate 2 verdicts:", [(r["verdict"], r["report_path"]) for r in gate2])

phase("5. Surgical Gate 2 Repairs & Final Thesis Word Export")
final_res = await agent(
    prompt=(
        f"Read both Gate 2 reports:\n"
        + "\n".join(f"- {r['report_path']} ({r['verdict']})" for r in gate2)
        + f"\n\nApply every valid correction surgically to '{output_dir}/Chapter_Draft_v0.1.md' and update '{output_dir}/Chapter_Verification_and_Gaps_Log.md'. "
        f"Re-export '{output_dir}/Chapter_Draft_v0.1.docx' using md_to_academic_docx.py --preset thesis --preflight --check-vancouver --target-pages {target_pages:g}, "
        f"and confirm lab_library.py audit --strict exits cleanly with zero errors."
    ),
    schema=SUMMARY_SCHEMA,
    role="Academic Editor (Final Thesis Export)",
    type_name="academic-editor",
    model="inherit",
)
log("Final verified thesis chapter ready:", final_res["file_path"])
print(final_res["file_path"])
