# Reusable Brummie Researcher Lab Pipelines (`run_workflow`)

These six ready-to-run Python workflow scripts use Antigravity's native `run_workflow` primitives (`agent`, `parallel`, `phase`, `log`) with smart model tiering (`flash` for administrative/equity checks, `inherit` for methodological, creative, and critical appraisal desks) and strict independent audit trails (`peer-reviewer` on Floor 1, `fact-language-checker` on Floor 2).

| Workflow Script | Purpose | Required `Args` |
| :--- | :--- | :--- |
| `thesis_chapter_sprint.py` | One-shot `thesis_extract.py` cache -> Evidence Matrix + Stage-1 Spec Audit -> UK PhD `--preset thesis` draft -> Gate 1 Vancouver/library checks + Dual Gate 2 Peer Reviewer #2 & Fact Challenger -> Surgical repair | `source_dir`, `output_dir`, `chapter_title`, `target_words`, `target_pages` |
| `grant_bid_sprint.py` | Parallel domain ideation + compliance rubric -> Mock Funding Panel stress-test -> Word `.docx` shortlist | `project_dir`, `funder_brief`, `researcher_focus` |
| `commentary_brief_pipeline.py` | Parallel Lab Library evidence + quant audit + PPIE equity -> 1-page draft -> Reviewer #2 -> Pre-flight `.docx` | `project_dir`, `topic`, `max_words` |
| `manuscript_pre_submission_audit.py` | Parallel EQUATOR, stats, and equity audits -> Pre-flight citation check -> Word Track Changes revision pack | `manuscript_path`, `output_dir`, `target_journal`, `reporting_guideline` |
| `research_to_public_pack.py` | Floor 1 Evidence Boundaries Card + PPIE readiness -> Floor 2 Brevo HTML, Reel script & social pack -> Independent Fact & Language QA | `project_dir`, `source_paper`, `brand_slug` |
| `branded_campaign_sprint.py` | Floor 2 Brand Kit validation & tool discovery -> Branded social/carousel + Reel script -> Independent Fact & Language QA | `project_dir`, `brand_slug`, `campaign_brief` |

Invoke any workflow directly from Antigravity by passing its absolute `ScriptPath` and `Args` to `run_workflow`.
