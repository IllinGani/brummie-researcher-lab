"""Brummie Researcher Lab Workflow: Standalone Branded Campaign Sprint (Floor 2 Comms Studio).

For non-paper branded campaigns (education ventures, research tools, or public explainers)
enforcing Brand Kit governance, no_learner_pii, Remotion licence gating, Brevo preflight,
and mandatory independent Fact & Language QA.

Run via Antigravity `run_workflow`:
  Args = {
    "project_dir": "/abs/path/to/campaign_dir",
    "brand_slug": "example-brand",
    "campaign_brief": "Topic, audience, approved source material, and deliverables"
  }
"""

project_dir = args.get("project_dir", ".")
brand_slug = args.get("brand_slug", "example-brand")
campaign_brief = args.get("campaign_brief", "Branded educational campaign")

SUMMARY_SCHEMA = {
    "type": "object",
    "properties": {
        "file_path": {"type": "string"},
        "summary": {"type": "string"},
    },
    "required": ["file_path", "summary"],
}

phase("1. Brand Validation, Tool Discovery & Campaign Drafting")
gov = await agent(
    prompt=(
        f"Run brand_kit.py scaffold-campaign {brand_slug} {project_dir}, brand_kit.py validate {brand_slug}, "
        f"and tool_adapter.py --brand {brand_slug}. Log governance checks (no_learner_pii, Brevo compliance, Remotion licence, consent) "
        f"to {project_dir}/01_briefs/sprint_governance.md."
    ),
    schema=SUMMARY_SCHEMA,
    role="Lab Administrator (Sprint Governance)",
    type_name="lab-administrator",
    model="flash",
)

copy_out = await agent(
    prompt=(
        f"Read Brand Kit '{brand_slug}' via brand_kit.py show {brand_slug} and {gov['file_path']}. "
        f"Draft branded social posts, 7-slide 1080x1350 carousel copy (with alt text and camelCase hashtags), and newsletter brief in {project_dir}/02_drafts/branded_posts.md.\n\nBRIEF:\n{campaign_brief}"
    ),
    schema=SUMMARY_SCHEMA,
    role="Comms Manager (Branded Copy)",
    type_name="comms-manager",
    model="inherit",
)

script_out = await agent(
    prompt=(
        f"Read {copy_out['file_path']} and {gov['file_path']}. Draft 3 distinct hooks, a 40-50s spoken Reel script (~145 WPM), "
        f"and safe-zone visual cues. Stop before rendering and save to {project_dir}/02_drafts/reel_script.md."
    ),
    schema=SUMMARY_SCHEMA,
    role="Video & Reels Producer (Script)",
    type_name="video-reels-producer",
    model="inherit",
)

phase("2. Independent Pre-Publish Fact & Language Audit")
qa = await agent(
    prompt=(
        f"Audit {copy_out['file_path']} and {script_out['file_path']} using language_audit.py --brand {brand_slug}. "
        f"Enforce brand integrity floor (verifiable claims, honest disclosures, UK ASA hygiene, no_learner_pii, inclusive language). "
        f"Write PASS/REVISE/BLOCK report to {project_dir}/03_review/campaign_qa.md."
    ),
    schema=SUMMARY_SCHEMA,
    role="Fact & Language Checker (Campaign QA)",
    type_name="fact-language-checker",
    model="inherit",
)

result = {
    "governance": gov["file_path"],
    "branded_posts": copy_out["file_path"],
    "reel_script": script_out["file_path"],
    "qa_report": qa["file_path"],
}
