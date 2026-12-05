"""Brummie Researcher Lab Workflow: Grant Bid Ideation & Sprint Pack.

Run via Antigravity `run_workflow`:
  Args = {
    "project_dir": "/abs/path/to/grant_project",
    "funder_brief": "Concise call rules, deadline, theme, and eligibility summary",
    "researcher_focus": "Brief summary of researcher strengths and target question"
  }
"""

project_dir = args.get("project_dir", ".")
funder_brief = args.get("funder_brief", "UK public health / policy grant call")
researcher_focus = args.get("researcher_focus", "Applied public health, violence prevention, causal inference")

SUMMARY_SCHEMA = {
    "type": "object",
    "properties": {
        "file_path": {"type": "string"},
        "summary": {"type": "string"},
    },
    "required": ["file_path", "summary"],
}

phase("1. Parallel Domain Ideation & Compliance Audit")
log(f"Launching 4 specialists in parallel for project: {project_dir}")

specs = [
    (
        "public-health-reviewer",
        "inherit",
        "Public Health & Evidence Lead",
        f"Review the call brief below and propose 2-3 high-impact public health / evidence synthesis concepts tailored to the researcher's expertise. Save to {project_dir}/ideas/public_health_ideas.md (British English, zero em-dashes, no fabricated citations).\n\nCALL:\n{funder_brief}\n\nRESEARCHER:\n{researcher_focus}",
    ),
    (
        "economist",
        "inherit",
        "Policy Evaluation Economist",
        f"Review the call brief below and propose 2 rigorous causal inference / HM Treasury Green Book concepts tailored to the researcher's expertise. Save to {project_dir}/ideas/economist_ideas.md (British English, zero em-dashes, no fabricated citations).\n\nCALL:\n{funder_brief}\n\nRESEARCHER:\n{researcher_focus}",
    ),
    (
        "quantitative-statistician",
        "inherit",
        "Quantitative & Bias Methodologist",
        f"Review the call brief below and propose 2 rigorous quantitative, epidemiological, or survey-integrity concepts. Save to {project_dir}/ideas/quant_ideas.md (British English, zero em-dashes, no fabricated citations).\n\nCALL:\n{funder_brief}\n\nRESEARCHER:\n{researcher_focus}",
    ),
    (
        "lab-administrator",
        "flash",
        "Lab Administrator (Compliance)",
        f"Audit eligibility, deadlines, governance gates, and feasibility constraints from the call brief below and save a practical compliance & milestone rubric to {project_dir}/ideas/compliance_and_feasibility.md.\n\nCALL:\n{funder_brief}",
    ),
]

stage1 = await parallel(
    specs,
    lambda s: agent(
        prompt=s[3],
        schema=SUMMARY_SCHEMA,
        role=s[2],
        type_name=s[0],
        model=s[1],
    ),
)
log("Stage 1 complete:", [r["file_path"] for r in stage1])

phase("2. Independent Mock Funding Panel Stress-Test")
review = await agent(
    prompt=(
        "Act as a tough, fair Mock Funding Panel Reviewer. Read these four working files:\n"
        + "\n".join(f"- {r['file_path']}" for r in stage1)
        + f"\n\nScore every candidate on moat, delivery feasibility, funder impact, and bid draftability. Select and rank the Top 5 distinct ideas with concrete fixes. Save your independent audit to {project_dir}/review/top5_stress_test.md."
    ),
    schema=SUMMARY_SCHEMA,
    role="Mock Funding Panel Reviewer #2",
    type_name="peer-reviewer",
    model="inherit",
)
log("Mock panel audit saved:", review["file_path"])

phase("3. Executive Word (.docx) Concept Pack")
final_pack = await agent(
    prompt=(
        f"Read {review['file_path']} and {project_dir}/ideas/compliance_and_feasibility.md. "
        f"Synthesise a polished, British English concept shortlist (zero em-dashes, cohesive paragraphs) at {project_dir}/Grant_Concept_Shortlist.md, "
        f"then run md_to_academic_docx.py with --preset brief --preflight to export {project_dir}/Grant_Concept_Shortlist.docx."
    ),
    schema=SUMMARY_SCHEMA,
    role="Academic Editor (Word Pack)",
    type_name="academic-editor",
    model="inherit",
)
log("Final Word concept pack ready:", final_pack["file_path"])
print(final_pack["file_path"])
