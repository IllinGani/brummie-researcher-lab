"""Brummie Researcher Lab Workflow: 1-Page Academic Commentary / Policy Brief Pipeline.

Run via Antigravity `run_workflow`:
  Args = {
    "project_dir": "/abs/path/to/commentary_dir",
    "topic": "Topic and key findings or source file path",
    "max_words": 850
  }
"""

project_dir = args.get("project_dir", ".")
topic = args.get("topic", "Applied public health commentary")
max_words = int(args.get("max_words", 850))

SUMMARY_SCHEMA = {
    "type": "object",
    "properties": {
        "file_path": {"type": "string"},
        "summary": {"type": "string"},
    },
    "required": ["file_path", "summary"],
}

phase("1. Parallel Evidence, Quantitative Audit & Equity Framing")
stage1_specs = [
    (
        "public-health-reviewer",
        "inherit",
        "Public Health Reviewer (Library & Evidence)",
        f"Search the shared Lab Reference Library (lab_library.py search) and verify 4 to 6 authoritative peer-reviewed references with exact DOIs for this commentary topic. Save verified Vancouver references and 3 framing angles to {project_dir}/drafts/evidence_and_refs.md, and write any newly discovered DOIs (one per line as 'DOI | takeaway') to {project_dir}/drafts/refs_to_file.txt for the Lab Administrator.\n\nTOPIC:\n{topic}",
    ),
    (
        "quantitative-statistician",
        "inherit",
        "Quantitative Methodologist",
        f"Audit every empirical number, denominator, and methodological nuance in the topic brief below, design a tight {max_words}-word commentary blueprint plus a compact 4-row summary Box 1, and enforce confidentiality hygiene (no internal staff names). Save to {project_dir}/drafts/metrics_and_structure.md.\n\nTOPIC:\n{topic}",
    ),
    (
        "ppie-officer",
        "flash",
        "PPIE & Equity Officer",
        f"Draft a concise, non-stigmatising UK public health equity and participant-dignity contribution (~180 words + 3 actionable principles) for this commentary. Save to {project_dir}/drafts/equity_lens.md.\n\nTOPIC:\n{topic}",
    ),
]

stage1 = await parallel(
    stage1_specs,
    lambda s: agent(
        prompt=s[3],
        schema=SUMMARY_SCHEMA,
        role=s[2],
        type_name=s[0],
        model=s[1],
    ),
)
log("Stage 1 briefs saved:", [r["file_path"] for r in stage1])

phase("2. Draft Publication-Grade Commentary")
draft = await agent(
    prompt=(
        "Read these three briefs:\n"
        + "\n".join(f"- {r['file_path']}" for r in stage1)
        + f"\n\nWrite a cohesive British English academic commentary strictly under {max_words} body words (zero em-dashes, zero horizontal dividers, zero inline bolding in body paragraphs, sequential Vancouver citations from verified references only, plus compact Box 1). Save to {project_dir}/drafts/commentary_draft.md."
    ),
    schema=SUMMARY_SCHEMA,
    role="Academic Editor (Drafting)",
    type_name="academic-editor",
    model="inherit",
)
log("Draft saved:", draft["file_path"])

phase("3. Independent Peer Reviewer #2 Audit & Pre-Flight Word Export")
audit = await agent(
    prompt=(
        f"Perform an independent pre-submission audit of {draft['file_path']} against {project_dir}/drafts/metrics_and_structure.md. "
        f"Check every figure, confidentiality hygiene, British English, and citation accuracy. Do not edit the draft directly; write at most 3 surgical micro-edits to {project_dir}/review/commentary_audit.md."
    ),
    schema=SUMMARY_SCHEMA,
    role="Peer Reviewer #2 (Pre-Submission Audit)",
    type_name="peer-reviewer",
    model="inherit",
)
log("Peer audit saved:", audit["file_path"])

final_doc = await agent(
    prompt=(
        f"Apply any valid micro-edits from {audit['file_path']} to {draft['file_path']}, then export "
        f"{project_dir}/Commentary_Final.docx using md_to_academic_docx.py --preset manuscript --preflight --max-words {max_words}."
    ),
    schema=SUMMARY_SCHEMA,
    role="Academic Editor (Final Word Export)",
    type_name="academic-editor",
    model="inherit",
)
log("Final commentary Word file ready:", final_doc["file_path"])
print(final_doc["file_path"])
