---
name: research-workspace-icm
description: ICM-inspired research project workspace scaffolding and cold-start Walk Test for multi-week PhD chapters, systematic reviews, grant bids, and policy evaluations. Owned by the Lab Administrator to keep folders, stage CONTEXT.md contracts, and multi-session handovers clean.
---

# Research Workspace ICM SOP

Use this workflow (owned by `lab-administrator`, running on `flash`) for **multi-session academic projects** such as PhD thesis chapters, systematic reviews, multi-week grant bids, and longitudinal data analyses. Skip it for quick one-off notes or 15-minute tasks.

## 1. Scaffold a New Project Workspace

```bash
python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/research-workspace-icm/scripts/init_research_workspace.py \
  init /path/to/project_dir \
  --title "Your Study or Grant Title" \
  --type phd-chapter
```

This creates:
- `PROJECT_MAP.md`: Root orientation map listing active stage, shared Lab Reference Library tag, and locked decisions.
- `_reference/`: Read-only funder rules, target journal guidelines, ethics approvals, and data dictionaries.
- `01_protocol/` through `06_review_and_submission/`: Numbered stage folders, each containing a concise `CONTEXT.md` contract declaring inputs, purpose, outputs, and completion gate.

## 2. Cold-Start Rule for All Specialists

When returning to a project in a brand-new conversation:
1. Read `PROJECT_MAP.md` first to confirm the active stage and locked decisions.
2. Read the `CONTEXT.md` inside your assigned stage folder before editing or generating files.
3. Never overwrite source files inside `02_data_raw/`.
4. Update `PROJECT_MAP.md` when a stage gate completes.

## 3. Run the Automated Walk Test

Before pausing a multi-week study or assembling a submission pack, run the Walk Test to confirm a zero-memory specialist could resume cleanly:

```bash
python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/research-workspace-icm/scripts/init_research_workspace.py \
  walk-test /path/to/project_dir
```
