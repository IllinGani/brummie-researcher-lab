"""Brummie Researcher Lab Workflow: Pre-Submission Manuscript Audit & Revision Pack.

Run via Antigravity `run_workflow`:
  Args = {
    "manuscript_path": "/abs/path/to/manuscript.md",
    "output_dir": "/abs/path/to/review_pack",
    "target_journal": "BMJ / Lancet Public Health / JECH",
    "reporting_guideline": "STROBE / PRISMA 2020 / CONSORT / GRAMMS"
  }
"""

manuscript_path = args.get("manuscript_path", "")
output_dir = args.get("output_dir", ".")
target_journal = args.get("target_journal", "UK public health journal")
guideline = args.get("reporting_guideline", "STROBE")

SUMMARY_SCHEMA = {
    "type": "object",
    "properties": {
        "file_path": {"type": "string"},
        "summary": {"type": "string"},
    },
    "required": ["file_path", "summary"],
}

phase("1. Parallel Independent Audits (EQUATOR, Methods, Equity & Citations)")
audits = await parallel(
    [
        (
            "peer-reviewer",
            "inherit",
            "Peer Reviewer #2 (EQUATOR Audit)",
            f"Conduct a rigorous Reviewer #2 audit of {manuscript_path} for {target_journal} against {guideline}. Check bias, causal claims, limitations, and over-claiming. Save independent report to {output_dir}/review/reviewer2_audit.md.",
        ),
        (
            "quantitative-statistician",
            "inherit",
            "Quantitative & Reproducibility Auditor",
            f"Audit all statistical numbers, denominators, model specs, missingness handling, and internal arithmetic in {manuscript_path}. Save audit to {output_dir}/review/stats_audit.md.",
        ),
        (
            "ppie-officer",
            "flash",
            "PPIE & Plain-English Auditor",
            f"Audit {manuscript_path} for non-stigmatising framing, equity lens, GRIPP2 alignment, and Plain English clarity. Save notes to {output_dir}/review/equity_audit.md.",
        ),
    ],
    lambda s: agent(
        prompt=s[3],
        schema=SUMMARY_SCHEMA,
        role=s[2],
        type_name=s[0],
        model=s[1],
    ),
)
log("Parallel audits complete:", [r["file_path"] for r in audits])

phase("2. Track-Changes Revision Table & Pre-Flight Citation Audit")
rebuttal_pack = await agent(
    prompt=(
        f"Run preflight_check.py on {manuscript_path} and synthesise the three independent audits:\n"
        + "\n".join(f"- {r['file_path']}" for r in audits)
        + f"\n\nProduce a Word-friendly Track Changes revision table (Location | Original | Suggested Edit | Rationale) and pre-submission checklist at {output_dir}/Pre_Submission_Revision_Pack.md, and export {output_dir}/Pre_Submission_Revision_Pack.docx via md_to_academic_docx.py --preset brief."
    ),
    schema=SUMMARY_SCHEMA,
    role="Academic Editor (Revision Pack)",
    type_name="academic-editor",
    model="inherit",
)
log("Revision pack ready:", rebuttal_pack["file_path"])
print(rebuttal_pack["file_path"])
