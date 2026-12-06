"""Brummie Researcher Lab Workflow: Research-to-Public Dissemination Pack (Floor 1 -> Floor 2).

Translates a completed paper, thesis chapter, or academic commentary into:
  - Brevo inline-CSS responsive HTML newsletter (+ Desktop/Mobile/Dark preview)
  - Short-form Reel script, hooks, and storyboard brief (pre-production QA gated)
  - Branded LinkedIn + Instagram carousel copy

Run via Antigravity `run_workflow`:
  Args = {
    "project_dir": "/abs/path/to/campaign_dir",
    "source_paper": "/abs/path/to/paper_or_commentary.md",
    "brand_slug": "example-brand"
  }
"""

project_dir = args.get("project_dir", ".")
source_paper = args.get("source_paper", "")
brand_slug = args.get("brand_slug", "example-brand")

SUMMARY_SCHEMA = {
    "type": "object",
    "properties": {
        "file_path": {"type": "string"},
        "summary": {"type": "string"},
    },
    "required": ["file_path", "summary"],
}

phase("0. Readiness Gate & Evidence Boundaries Card (Floor 1)")
stage0_specs = [
    (
        "public-health-reviewer",
        "inherit",
        "Public Health Reviewer (Evidence Boundaries)",
        f"Read {source_paper}. Produce a crisp 5-line Evidence Boundaries Card covering: (1) T1-T4 certainty tier, (2) exact absolute effect + denominator alongside any relative risks, (3) UK/population scope, (4) explicit 'do not claim' causal guardrails, and (5) safeguarding trigger check. Save to {project_dir}/01_briefs/evidence_boundaries_card.md.",
    ),
    (
        "ppie-officer",
        "flash",
        "PPIE Officer (Plain-English & Safeguarding Check)",
        f"Read {source_paper}. Check embargo/readiness status, outline plain-English public framing and trauma-informed safeguarding/UK helpline needs, and note clearly that this is an AI engagement check rather than lived-experience GRIPP2 consultation. Save to {project_dir}/01_briefs/ppie_engagement_brief.md.",
    ),
    (
        "lab-administrator",
        "flash",
        "Lab Administrator (Scaffold & Governance Check)",
        f"Run brand_kit.py scaffold-campaign {brand_slug} {project_dir} and brand_kit.py validate {brand_slug}. Save consent, embargo, and Remotion licensing status to {project_dir}/01_briefs/governance_checklist.md.",
    ),
]
stage0 = await parallel(
    stage0_specs,
    lambda s: agent(prompt=s[3], schema=SUMMARY_SCHEMA, role=s[2], type_name=s[0], model=s[1]),
)
log("Stage 0 completed:", [r["file_path"] for r in stage0])

phase("1. Campaign Brief & Pre-Production Hook/Script Gate (Floor 2)")
brief = await agent(
    prompt=(
        f"Read the Brand Kit '{brand_slug}' via brand_kit.py show {brand_slug}, the source {source_paper}, "
        f"and Stage 0 files ({project_dir}/01_briefs/evidence_boundaries_card.md, {project_dir}/01_briefs/ppie_engagement_brief.md). "
        f"Draft the campaign brief, Brevo newsletter outline, and LinkedIn + Instagram carousel copy in {project_dir}/02_drafts/campaign_copy.md."
    ),
    schema=SUMMARY_SCHEMA,
    role="Comms Manager (Campaign Brief & Social Copy)",
    type_name="comms-manager",
    model="inherit",
)
script = await agent(
    prompt=(
        f"Read {brief['file_path']} and {project_dir}/01_briefs/evidence_boundaries_card.md. "
        f"Draft 3 distinct hooks, a 45-60s spoken script (~145 WPM via video_edit_toolkit.py estimate-time), timed on-screen text, and B-roll notes inside 1080x1920 UI safe zones. "
        f"Stop BEFORE any rendering and save to {project_dir}/02_drafts/reel_script.md."
    ),
    schema=SUMMARY_SCHEMA,
    role="Video & Reels Producer (Script & Hooks)",
    type_name="video-reels-producer",
    model="inherit",
)

pre_qa = await agent(
    prompt=(
        f"Perform the mandatory pre-production Fact & Language Gate on {brief['file_path']} and {script['file_path']} "
        f"against {project_dir}/01_briefs/evidence_boundaries_card.md. Run language_audit.py --brand {brand_slug}, check T1-T4 verbs, "
        f"quote-aware Words Matter principles, safeguarding signposting, and visual-stigma B-roll notes. "
        f"Write PASS/REVISE/BLOCK verdict to {project_dir}/03_review/pre_production_qa.md (a BLOCK always overrides hookscore)."
    ),
    schema=SUMMARY_SCHEMA,
    role="Fact & Language Checker (Pre-Production Gate)",
    type_name="fact-language-checker",
    model="inherit",
)
log("Pre-production QA:", pre_qa["file_path"])

phase("2. Brevo HTML Newsletter & Final Independent QA (Floor 2)")
newsletter = await agent(
    prompt=(
        f"Read {brief['file_path']} and {pre_qa['file_path']}. Build a Brevo-ready inline-CSS responsive HTML newsletter "
        f"(zero CSS var(--...) variables, valid Brevo tags, PECR/GDPR footer, UK helpline signposting if triggered) in {project_dir}/02_drafts/newsletter_brevo.html. "
        f"Run newsletter_preflight.py {project_dir}/02_drafts/newsletter_brevo.html --brand {brand_slug} --preview."
    ),
    schema=SUMMARY_SCHEMA,
    role="Web & Newsletter Designer (Brevo HTML)",
    type_name="web-newsletter-designer",
    model="inherit",
)

final_qa = await agent(
    prompt=(
        f"Run final independent QA across {newsletter['file_path']}, {brief['file_path']}, and {script['file_path']} "
        f"using language_audit.py --brand {brand_slug} and newsletter_preflight.py. Verify zero orphan numbers, accessible alt text and camelCase hashtags, "
        f"and commercial firewall compliance. Save final sign-off report to {project_dir}/03_review/final_qa_signoff.md."
    ),
    schema=SUMMARY_SCHEMA,
    role="Fact & Language Checker (Final Sign-Off)",
    type_name="fact-language-checker",
    model="inherit",
)

result = {
    "evidence_card": f"{project_dir}/01_briefs/evidence_boundaries_card.md",
    "campaign_copy": brief["file_path"],
    "reel_script": script["file_path"],
    "newsletter_html": newsletter["file_path"],
    "final_qa": final_qa["file_path"],
}
