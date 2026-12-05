# Reusable Brummie Researcher Lab Pipelines (`run_workflow`)

These three ready-to-run Python workflow scripts use Antigravity's native `run_workflow` primitives (`agent`, `parallel`, `phase`, `log`) with smart model tiering (`flash` for administrative/equity checks, `inherit` for methodological and critical appraisal desks) and strict independent Peer Reviewer #2 audit trails.

| Workflow Script | Purpose | Required `Args` |
| :--- | :--- | :--- |
| `grant_bid_sprint.py` | Parallel domain ideation + compliance rubric -> Mock Funding Panel stress-test -> Word `.docx` shortlist | `project_dir`, `funder_brief`, `researcher_focus` |
| `commentary_brief_pipeline.py` | Parallel Lab Library evidence + quant audit + PPIE equity -> 1-page draft -> Reviewer #2 -> Pre-flight `.docx` | `project_dir`, `topic`, `max_words` |
| `manuscript_pre_submission_audit.py` | Parallel EQUATOR, stats, and equity audits -> Pre-flight citation check -> Word Track Changes revision pack | `manuscript_path`, `output_dir`, `target_journal`, `reporting_guideline` |

Invoke any workflow directly from Antigravity by passing its absolute `ScriptPath` and `Args` to `run_workflow`.
