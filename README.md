# Brummie Researcher Lab

A multidisciplinary personal research lab plugin for **Google Antigravity**, built by **Illin Gani** (*The Brummie Researcher* — [illingani.co.uk](https://illingani.co.uk)).

Rooted in Birmingham and grounded in the ethos of **illingani.co.uk**, this lab is built to bridge rigorous academic methodology with real-world public impact:

- **Democratising Data & Systems Thinking** — Unpacking the structural *systems* behind statistics rather than treating violence, ill-health, or deprivation as isolated individual events.
- **Place-Based Empathy** — Attentive to how postcode inequalities, socioeconomic deprivation, and urban realities shape everyday lives, with non-stigmatising, equity-conscious framing.
- **Proactive Prevention & Evidence-Based Policy** — Championing upstream, preventative public policy and rigorous causal impact evaluation over costly downstream crisis reaction.

Designed for researchers working across **public health, violence prevention, health inequalities, primary care/electronic health records, commercial determinants (e.g., gambling harms), and public policy evaluation** — using **Microsoft Word (`.docx`)**, **Python / Stata / R**, and **Vancouver / APA / Harvard** citations.

---

## Live Pixel-Art Lab Visualiser

![Brummie Researcher Lab live pixel-art demo](assets/media/lab_demo.gif)

*Animated preview of Demo mode (watch the full H.264 clip in [`assets/media/lab_demo.mp4`](assets/media/lab_demo.mp4)).*

| Live Lab & Comms Feed | Clickable Desk Inspector |
| :---: | :---: |
| ![Live Lab Overview](assets/media/lab_overview.png) | ![Desk Inspector Card](assets/media/lab_inspector.png) |
| **Shared Lab Reference Library** | **Project-Filtered Deliverables (`Files` Tab)** |
| ![Lab Reference Library](assets/media/lab_library.png) | ![Files Tab Deliverables](assets/media/lab_files.png) |

The plugin ships with a built-in 2D pixel-art animated lab visualiser powered by Antigravity lifecycle hooks (`hooks.json`) and a zero-dependency Python 3 MCP App server (`mcp_config.json` + `server/lab_mcp_server.py`).

- **Watch subagents collaborate live**: Each of the 10 specialists sits at their own themed pixel-art workstation around the central PI table (complete with a Birmingham skyline window, causal DAG whiteboard, and bubbling conical flask). When tasks are delegated or messages are exchanged, animated pixel envelopes fly between stations with speech bubbles, pulsing floor links, and a live Comms Feed. Supports both direct 1-level Brummie Lab delegations and deep multi-level `/teamwork` runs (rolling nested trees into one session and routing Teamwork roles to matching lab desks).
- **Interactive Command Centre (Clickable Desks, Visual Library Bookshelf, Project Filter & Model Badges)**: Click any specialist desk, roster chip, or peer name in the Comms Feed to open their Desk Inspector Card showing their wing, active SOP skills, model-tier badge (`FLASH` / `PRO` / `FULL`), current brief, recent handoffs, and deliverables. Click the warm wooden **Library Bookshelf** on the back wall to browse your shared verified reference library (with search, project/tag filters, one-click **Copy Vancouver** / **Copy APA**, and **Open PDF**), and watch animated books fly between the bookshelf and specialists whenever references are filed or cited. Click the roaming ginger office cat for a quick purr. In the **Files** tab, filter deliverables by project folder, spot fresh outputs with a `NEW` badge, launch Word (`.docx`) reports directly in Microsoft Word, open scripts/drafts/figures inside Antigravity's side pane, or reveal them in Finder.
- **Built-in Demo and Session Replay**: Click **Demo** to preview a scripted multi-agent Birmingham violence-prevention policy evaluation, or click **Replay** to play back the real recorded handoffs and speech bubbles from any completed session step by step.
- **Hybrid peer-to-peer handoffs**: Alongside PI synthesis, natural specialist pairs (`ppie-officer` ↔ `qualitative-researcher`, `ppie-officer` ↔ `quantitative-statistician`, `economist` ↔ `quantitative-statistician`, `mixed-methods-researcher` ↔ `quantitative-statistician`/`qualitative-researcher`, `ppie-officer` ↔ `mixed-methods-researcher`/`lab-administrator`, `peer-reviewer` → `academic-editor`, and `public-health-reviewer` ↔ `economist`) can perform bounded one-round peer cross-checks by passing file paths directly, cutting token overhead and preventing transcription drift.
- **Manual and auto-open**: Open **Brummie Lab** anytime from Antigravity's side pane `+` menu or full-page from the left sidebar. During multi-agent sessions, the PI also calls `open_lab` automatically so you can watch handoffs in real time.
- **Zero extra setup**: The MCP server uses only Python's standard library and the single-file UI bundle (`ui/dist/lab.html`) is pre-built in the repository. To customise the UI, edit files under `ui/src/` and run `npm install && npm run build` inside `ui/`.

---

## Meet the Lab (10 Specialist Agents)

| Agent | Specialty |
| :--- | :--- |
| **Lab Administrator** (`lab-administrator`) | Research project tracking, PhD/grant timelines, ethics & UK GDPR checklists, PPIE logistics, folder hygiene, meeting minutes, journal submission packs |
| **PPIE Officer** (`ppie-officer`) | Patient & Public Involvement and Engagement: real-world community/policy impact, co-production strategies, NIHR UK Standards, GRIPP2 reporting, trauma-informed engagement, plain-English lay summaries |
| **Qualitative Researcher** (`qualitative-researcher`) | Reflexive Thematic Analysis (Braun & Clarke), Framework Analysis, topic guides, quote-grounded codebooks, reflexivity memos, COREQ/SRQR |
| **Mixed Methods Researcher** (`mixed-methods-researcher`) | Quantitative + qualitative triangulation (convergence, complementarity, silence, dissonance), joint displays, Pillar Integration Process, meta-inferences, GRAMMS/MMAT |
| **Quantitative & Statistician** (`quantitative-statistician`) | Combined applied quantitative pipelines & biostatistics: routine EHR/cohort data cleaning, Table 1, SAPs, power/sample size, causal DAGs, regression/mixed/survival/Bayesian models, MICE, meta-analysis, diagnostics, STROBE/RECORD/CONSORT/TRIPOD in Python/Stata/R |
| **Economist** (`economist`) | Applied policy & impact evaluation: Difference-in-Differences (canonical & staggered), Propensity Score Matching (PSM & PSM-DiD), Synthetic Control/SDID, IV, RDD, HM Treasury Green/Magenta Book CBA, crime/justice/public policy & institutional incentives |
| **Public Health & Systematic Reviewer** (`public-health-reviewer`) | Combined epidemiology, social & commercial determinants, place-based inequalities (IMD/CORE20PLUS5), violence prevention, MRC/RE-AIM/CFIR, PRISMA 2020/PROSPERO protocols, Boolean/MeSH search strategies, RoB 2/ROBINS-I/E/NOS/CASP, GRADE & UK/global policy translation |
| **Scientific Figure Designer** (`scientific-figure-designer`) | Publication-grade scientific figures (DiD event studies, PSM Love/overlap plots, forest plots, KM curves, IMD inequality charts), PRISMA/STROBE/RoB diagrams, causal DAGs, visual joint displays, and SVG graphical abstracts (300–600 DPI + vector) |
| **Academic Editor** (`academic-editor`) | Academic prose polishing, public-facing translation, UK/US English consistency, Word `.docx` formatting, Vancouver (default) / APA / Harvard citations, cover letters |
| **Peer Reviewer** (`peer-reviewer`) | Constructive "Reviewer #2" critique, bias/identification/validity audits, reporting checklist checks, point-by-point rebuttal tables |

---

## Included Lab SOP Skills (12 Methodological Workflows)

Skills load automatically on demand (progressive disclosure):

- **`lab-reference-library`** — Shared personal reference library (`~/.gemini/brummie-lab-library/`, kept safely outside GitHub) curated by the Lab Administrator and searchable by every specialist, featuring a zero-dependency CLI (`scripts/lab_library.py`) with Mendeley `.ris` and `.bib` import, relevance-ranked prefix search, live CrossRef/OpenAlex/PubMed verification, Vancouver/APA/Harvard formatting, and draft citation auditing.
- **`word-manuscript-prep`** — Word `.docx` manuscript formatting, publication tables, Track Changes revision tables, Vancouver / APA / Harvard referencing, plus a bundled zero-dependency instant Markdown-to-Word converter (`scripts/md_to_academic_docx.py`) and automated Pre-Flight Quality Gate (`scripts/preflight_check.py`: body word caps, UK English, zero em-dashes/placeholders, PII check, and Lab Library citation audit).
- **`research-workspace-icm`** — ICM-inspired multi-session project workspace scaffolding and cold-start Walk Test (`scripts/init_research_workspace.py`) owned by the Lab Administrator for PhD chapters, systematic reviews, and multi-week grant bids.
- **`scientific-figure-generator`** — Publication-grade scientific plotting (Python/R/Stata), PRISMA/STROBE/RoB diagrams, causal DAGs, colourblind-safe styling, visual QA, plus a bundled matplotlib house-style module (`scripts/brummie_plot_theme.py`).
- **`ppie-pirit-protocol`** — End-to-end PPIE workflow using the PIRIT toolkit (Planning Tool & Tracking Tool), NIHR UK Standards for Public Involvement, trauma-informed safeguarding, NIHR Payment Guidance, and GRIPP2 reporting.
- **`mixed-methods-triangulation`** — Quantitative + qualitative integration workflow covering Creswell & Plano Clark designs, Pillar Integration Process (PIP), convergence/complementarity/silence/dissonance matrices, Joint Display tables, and GRAMMS/MMAT reporting.
- **`uk-grant-and-impact`** — UK grant, fellowship, and evaluation tender SOP tailored to **NIHR**, **UKRI** (R4RI narrative CVs), **Wellcome** (research environment & outputs plans), and **UK charities & trusts** (YEF, Health Foundation, Nuffield, JRF, GambleAware).
- **`systematic-review-protocol`** — End-to-end PRISMA 2020 search, screening, extraction, risk-of-bias, and GRADE synthesis workflow.
- **`qualitative-analysis-sop`** — Braun & Clarke Reflexive Thematic Analysis and Framework Analysis procedures with COREQ/SRQR compliance.
- **`quant-stats-pipeline`** — Reproducible quantitative & biostatistical workflow across Python (primary), Stata, and R, plus bundled zero-dependency **Online Survey QA Audit** (`scripts/survey_qa_audit.py`) and **Publication Table 1 to Word** (`scripts/table1_to_docx.py`) scripts.
- **`policy-impact-evaluation`** — Quasi-experimental causal inference (DiD, staggered DiD, PSM & PSM-DiD, Synthetic Control, IV, RDD) and HM Treasury Green/Magenta Book public policy CBA in Python, Stata, and R.
- **`peer-review-and-rebuttal`** — Structured critical appraisal and diplomatic Response-to-Reviewers table builder.

---

## Reusable Multi-Agent Pipelines & Automated Verification

- **One-command `run_workflow` scripts (`workflows/`)**: Ready-to-run Python orchestration pipelines for **Grant Bid Sprints** (`workflows/grant_bid_sprint.py`), **1-Page Academic Commentaries / Policy Briefs** (`workflows/commentary_brief_pipeline.py`), and **Pre-Submission Manuscript Audits** (`workflows/manuscript_pre_submission_audit.py`).
- **Permanent regression test suite & GitHub Actions CI**: Run `python3 tests/run_all.py` anytime (and automatically on every push via `.github/workflows/ci.yml`) to verify all JSON configs, 10-agent roster sync, 12 skills, Python 3.9 syntax, `.docx` + Pre-Flight gate, Mendeley library import/search, Survey QA, Table 1, ICM Walk Test, hook/MCP Files detection, and UI CSP integrity.

---

## Lab Defaults

- **Citations**: Vancouver by default (supports APA 7th and Harvard per target journal)
- **Quantitative & Econometric stack**: Python (primary), Stata, and R
- **Writing format**: Microsoft Word (`.docx`)
- **Spelling**: UK English by default (switches to US English when required by target journal)

---

## Installation (Use Anywhere)

Clone directly into your Antigravity global plugins directory so the lab is available across every workspace on your machine:

```bash
git clone https://github.com/IllinGani/brummie-researcher-lab.git \
  ~/.gemini/config/plugins/brummie-researcher-lab
```

Antigravity discovers the plugin automatically — no restart required.

### Updating

```bash
git -C ~/.gemini/config/plugins/brummie-researcher-lab pull
```

### Recommended Companion Plugin

Pair **Brummie Researcher Lab** with the official **Scientific Literature** plugin from the Antigravity Marketplace to give your Systematic Reviewer and Academic Editor live access to PubMed, OpenAlex, Europe PMC, bioRxiv/medRxiv, ClinicalTrials.gov, full-text PDF extraction, and automated citation verification.

---

## Example Prompts

- *"Have the economist and quantitative-statistician design a staggered Difference-in-Differences impact evaluation for a local authority intervention in Python and Stata."*
- *"Have the public health & systematic reviewer draft a PubMed + Embase search strategy and ask the lab administrator to build our PRISMA screening tracker."*
- *"Ask the qualitative researcher, quantitative-statistician, mixed methods researcher, and PPIE officer to triangulate findings and recommend real-world community engagement."*
- *"Draft a Stage 1 NIHR Public Health Research (or Wellcome / UKRI / Youth Endowment Fund) grant outline with a Plain English Summary, PIRIT PPIE plan, MRC logic model, and mock funding panel critique."*
- *"Ask the peer reviewer to critique my Chapter 1 draft like Reviewer #2, then have the academic editor produce a Word-ready revision table in Vancouver style."*
- Use `/teamwork` in Antigravity to run multiple lab members collaboratively on a larger paper or thesis chapter.
