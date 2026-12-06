# Brummie Researcher Lab (v2.1.0)

A multidisciplinary personal research lab and creative communications studio plugin for **Google Antigravity**, built by **Illin Gani** (*The Brummie Researcher*, [illingani.co.uk](https://illingani.co.uk)).

Rooted in Birmingham and grounded in the ethos of **illingani.co.uk**, the lab bridges rigorous academic methodology with real-world public and policy impact:

- **Democratising Data & Systems Thinking**: Unpacking the structural systems behind statistics rather than treating violence, ill-health, or deprivation as isolated individual events.
- **Place-Based Empathy**: Attentive to how postcode inequalities, socioeconomic deprivation, and urban realities shape everyday lives, with non-stigmatising, equity-conscious framing.
- **Proactive Prevention & Evidence-Based Policy**: Championing upstream, preventative public policy and rigorous causal impact evaluation over costly downstream crisis reaction.

Designed for researchers working across **public health, violence prevention, health inequalities, primary care/electronic health records, commercial determinants (such as gambling harms), and public policy evaluation**, using **Microsoft Word (`.docx`)**, **Python / Stata / R**, **Vancouver / APA / Harvard** citations, and evidence-grounded public communication (Brevo newsletters, carousels, and short-form video).

## Live Pixel-Art Lab & Creative Comms Studio Visualiser

| Floor 1: Decorated Research Lab & WhatsApp Group Chat | Floor 2: Creative Comms Studio (Live Production Set) |
| :---: | :---: |
| ![Floor 1 Research Lab Overview](assets/media/lab_overview.png) | ![Floor 2 Creative Comms Studio](assets/media/lab_floor2_studio.png) |
| **Flat Panoramic View (Wall Switch Toggle)** | **Department-Filtered Deliverables (`Files` Tab)** |
| ![Flat Panoramic View](assets/media/lab_flat_view.png) | ![Files Tab Deliverables](assets/media/lab_files.png) |
| **Shared Reference Library & Brand Kits** | **Clickable Desk Inspector** |
| ![Lab Reference Library](assets/media/lab_library.png) | ![Desk Inspector Card](assets/media/lab_inspector.png) |

![Brummie Researcher Lab animated preview](assets/media/lab_demo.gif)

*Animated preview of Demo mode (watch the H.264 clip in [`assets/media/lab_demo.mp4`](assets/media/lab_demo.mp4)).*

The plugin ships with a built-in 2D pixel-art animated visualiser powered by Antigravity lifecycle hooks (`hooks.json`) and a zero-dependency Python 3 MCP App server (`mcp_config.json` + `server/lab_mcp_server.py`):

- **Two Floors or Flat Panoramic View**: Explore **Floor 1 (Research Lab)** with 10 themed research workstations (postcode heatmap, DiD easel, blinking compute rack, tea and biscuits community table, banker's lamp, citation trophy, and Okabe-Ito visual hub) and **Floor 2 (Creative Comms Studio)** with a matte charcoal concrete floor, exposed red-brick wall, live `ON AIR` marquee, cinema camera with blinking REC tally, ring light, seamless cyclorama backdrop, podcast boom mic, Brand Swatch Moodboard, and Style Guides Shelf. Climb the stairs between floors or flip the clickable **Wall View Switch** (`2-FL` / `FLAT`) to unfold both departments side-by-side through a frosted glass archway.
- **Drag-to-Pan & Zoom HUD**: Scroll, pinch, double-click, or use the floating `− | 100% | +` zoom HUD (`100%` to `300%`) and drag smoothly around any station.
- **WhatsApp-Style Lab Group Chat (`Comms` Tab)**: Watch agents coordinate in a chronological chat feed with outgoing PI teal bubbles (`✓✓`), specialist colour avatars, WhatsApp reply-quote headers on replies and peer handoffs, a live animated `"typing…"` indicator at the bottom whenever specialists are working, an unread count badge on the `Comms` tab, and tap-to-expand full message inspection with one-click Copy.
- **Unified Deliverables (`Files` Tab) & Shared Bookshelf (`Library` Tab)**: Filter outputs across `All | Research | Comms Studio` and by project folder, automatically discovering both research reports (`.docx`, `.svg`, `.md`) and rendered studio packs (carousel PNGs, Brevo HTML previews) with one-click **Open in Word**, **Preview in Browser**, and **Finder**. Switch between **References** and **Brand Kits** in the Library tab, or click the wooden Library Bookshelf (Floor 1) and Brand Swatch Wall (Floor 2) directly in the scene.
- **Built-in Demo & Session Replay**: Click **Demo** to watch a full Floor 1 to Floor 2 Birmingham violence-prevention evaluation and public campaign sprint, or click **Replay** to step through real recorded handoffs from any session.
- **Zero Extra Setup**: The MCP server uses only the Python standard library and the single-file CSP-safe UI bundle (`ui/dist/lab.html`) is pre-built in the repository. To customise the UI, edit `ui/src/` and run `npm install && npm run build` inside `ui/`.

## Meet the Team (14 Specialist Agents)

### Floor 1: Research Lab (10 Specialists)

| Agent | Specialty |
| :--- | :--- |
| **Lab Administrator** (`lab-administrator`) | Research operations, PhD/grant timelines, ethics & UK GDPR checklists, PPIE logistics, shared Reference Library curation, ICM folder hygiene, consent & licensing gates |
| **PPIE Officer** (`ppie-officer`) | Patient & Public Involvement and Engagement: real-world community/policy impact, co-production strategies, NIHR UK Standards, PIRIT toolkit, GRIPP2 reporting, trauma-informed framing |
| **Qualitative Researcher** (`qualitative-researcher`) | Reflexive Thematic Analysis (Braun & Clarke), Framework Analysis, topic guides, quote-grounded codebooks, reflexivity memos, COREQ/SRQR |
| **Mixed Methods Researcher** (`mixed-methods-researcher`) | Quantitative + qualitative triangulation (convergence, complementarity, silence, dissonance), joint displays, Pillar Integration Process, meta-inferences, GRAMMS/MMAT |
| **Quantitative & Statistician** (`quantitative-statistician`) | Combined applied quantitative pipelines & biostatistics: EHR/cohort cleaning, Table 1, SAPs, power/sample size, causal DAGs, regression/mixed/survival/Bayesian models, MICE, meta-analysis, STROBE/RECORD/CONSORT/TRIPOD in Python/Stata/R |
| **Economist** (`economist`) | Applied policy & impact evaluation: Difference-in-Differences (canonical & staggered), Propensity Score Matching (PSM & PSM-DiD), Synthetic Control/SDID, IV, RDD, HM Treasury Green/Magenta Book CBA, crime/justice & institutional incentives |
| **Public Health & Systematic Reviewer** (`public-health-reviewer`) | Combined epidemiology, social & commercial determinants, place-based inequalities (IMD/CORE20PLUS5), violence prevention, MRC/RE-AIM/CFIR, PRISMA 2020/PROSPERO protocols, Boolean/MeSH searches, RoB 2/ROBINS-I/E/NOS/CASP, GRADE |
| **Scientific Figure Designer** (`scientific-figure-designer`) | Publication-grade figures (DiD event studies, PSM Love/overlap plots, forest plots, KM curves, IMD inequality charts), PRISMA/STROBE/RoB diagrams, causal DAGs, SVG graphical abstracts, and fixed-pixel `--comms` chart exports |
| **Academic Editor** (`academic-editor`) | Academic prose polishing, public-facing translation, UK/US English consistency, Word `.docx` formatting, Vancouver (default) / APA / Harvard citations, cover letters |
| **Peer Reviewer** (`peer-reviewer`) | Constructive "Reviewer #2" critique, bias/identification/validity audits, EQUATOR reporting checks, point-by-point rebuttal tables |

### Floor 2: Creative Comms Studio (4 Specialists)

| Agent | Specialty |
| :--- | :--- |
| **Comms Manager** (`comms-manager`) | Campaign strategy, private Brand Kit governance, research-to-public translation, social posts, 4:5 carousels, and cross-floor launch calendars |
| **Web & Newsletter Designer** (`web-newsletter-designer`) | Brevo-ready inline-CSS responsive HTML newsletters (600px table layout, PECR/UK GDPR footers, desktop/mobile/dark-mode previews), landing pages, and data microsites |
| **Video & Reels Producer** (`video-reels-producer`) | Short-form hooks and scripts, 4-stage human-gated video editing workflows, Remotion motion graphics (with licence validation), SRT captions, and FFmpeg helpers |
| **Fact & Language Checker** (`fact-language-checker`) | Independent two-stage QA gate: Lab Reference Library claim verification (T1 to T4 certainty-to-verb calibration), quote-aware *Words Matter* and domain rulepack audits, No-Orphan-Numbers enforcement, visual stigma QA, and UK helpline signposting |

## Included Lab SOP Skills (16 Modular Workflows)

Skills load automatically on demand (progressive disclosure):

### Research Lab Skills (12)
- **`lab-reference-library`**: Shared personal reference library (`~/.gemini/brummie-lab-library/`, strictly outside GitHub) with zero-dependency CLI (`scripts/lab_library.py`) supporting Mendeley `.ris`/`.bib` import, earliest-year CrossRef/OpenAlex/PubMed verification, `update` metadata patching, AND (`--query`), multi-term OR (`--any`), and batch (`--batch`) searches with `--format compact`, Vancouver/APA/Harvard citing, batch DOI/PMID ingest, and strict Vancouver reference-list metadata auditing (`audit --strict`).
- **`word-manuscript-prep`**: Word `.docx` formatting, three-line tables, Track Changes revision tables, one-shot thesis material extractor (`scripts/thesis_extract.py` caching `.docx` prose, tables, comments, Mendeley CSL citations, PDFs, and CSV summaries), instant Markdown-to-Word export (`scripts/md_to_academic_docx.py` with `brief`, `manuscript`, and UK PhD `--preset thesis` 4cm binding margins + superscript Vancouver citations), and automated Pre-Flight Quality Gate (`scripts/preflight_check.py`: body word caps, printed A4 `--target-pages` page-budget estimator, `--check-vancouver` sequential numbering audit, UK English, zero em-dashes/placeholders, PII checks, and Lab Library citation audit).
- **`research-workspace-icm`**: ICM-inspired multi-session workspace scaffolding and cold-start Walk Test (`scripts/init_research_workspace.py`) for PhD chapters, systematic reviews, and grant bids.
- **`scientific-figure-generator`**: Publication-grade plotting (Python/R/Stata), PRISMA/STROBE/RoB diagrams, causal DAGs, Okabe-Ito colourblind-safe styling (`scripts/brummie_plot_theme.py`), and fixed-pixel `--comms` presets (`email_600`, `carousel_4x5`, `reel_9x16_dark`, `reel_9x16_transparent`).
- **`ppie-pirit-protocol`**: End-to-end PPIE workflow using the PIRIT toolkit, NIHR UK Standards, trauma-informed safeguarding, NIHR Payment Guidance, and GRIPP2 reporting.
- **`mixed-methods-triangulation`**: Creswell & Plano Clark designs, Pillar Integration Process (PIP), convergence/complementarity/silence/dissonance matrices, Joint Display tables, and GRAMMS/MMAT reporting.
- **`uk-grant-and-impact`**: UK grant, fellowship, and evaluation tender SOP tailored to **NIHR**, **UKRI** (R4RI narrative CVs), **Wellcome**, and UK charities/trusts (YEF, Health Foundation, Nuffield, JRF, GambleAware).
- **`systematic-review-protocol`**: PRISMA 2020 search, screening, extraction, risk-of-bias appraisal, and GRADE certainty synthesis.
- **`qualitative-analysis-sop`**: Braun & Clarke Reflexive Thematic Analysis and Ritchie & Spencer Framework Analysis with COREQ/SRQR compliance.
- **`quant-stats-pipeline`**: Reproducible quantitative and biostatistical workflow across Python (primary), Stata, and R, plus bundled zero-dependency **Online Survey QA Audit** (`scripts/survey_qa_audit.py`) and **Publication Table 1 to Word** (`scripts/table1_to_docx.py`) scripts.
- **`policy-impact-evaluation`**: Quasi-experimental causal inference (DiD, staggered DiD, PSM & PSM-DiD, Synthetic Control/SDID, IV, RDD) and HM Treasury Green/Magenta Book CBA.
- **`peer-review-and-rebuttal`**: Structured critical appraisal and diplomatic Response-to-Reviewers rebuttal tables.

### Creative Comms Studio Skills (4)
- **`comms-brand-studio`**: Private Brand Kit governance outside GitHub (`~/.gemini/brummie-lab-comms/brands/`), external tool auto-detection (`scripts/tool_adapter.py`), `strict-academic` vs `brand-accurate` commercial firewalls, campaign scaffolding (`scripts/brand_kit.py`), and pixel-exact 4:5 carousel rendering (`scripts/render_carousel.py`).
- **`html-newsletter-and-web`**: Brevo-ready inline-CSS responsive HTML newsletters (`templates/brevo_base.html`), automated CSS/SVG/merge-tag/PECR pre-flight validation, and interactive Desktop/Mobile/Dark Mode browser previews (`scripts/newsletter_preflight.py`).
- **`video-reels-pipeline`**: Short-form Reels/Shorts scripting, 145 WPM timing estimation, 4-stage human-gated editing checklists, Remotion licence validation, and portable FFmpeg loudness/9:16/SRT helpers (`scripts/video_edit_toolkit.py`).
- **`comms-fact-language-audit`**: Independent two-layer QA audit (`scripts/language_audit.py`) combining deterministic linting (UK English, readability, No-Orphan-Numbers, denominator-free relative-risk blocking, UK helpline signposting) with pluggable quote-aware academic language rulepacks (*Words Matter*) and T1 to T4 certainty calibration.

## Reusable Multi-Agent Pipelines & Automated Verification

- **One-command `run_workflow` pipelines (`workflows/`)**:
  - `workflows/thesis_chapter_sprint.py`: Two-gate PhD thesis chapter pipeline using `thesis_extract.py` shared caching, Evidence Matrix + Stage-1 Spec Audit, UK PhD `--preset thesis` export, sequential Vancouver & library metadata verification, and Dual Gate 2 Peer Reviewer #2 + Fact & Grounding Challenger audits.
  - `workflows/grant_bid_sprint.py`: Parallel UK grant/fellowship bid drafting with PIRIT PPIE, Green Book value for money, and mock panel review.
  - `workflows/commentary_brief_pipeline.py`: Fast 1 to 2 page academic commentary or policy brief pipeline with Reviewer #2 critique and `.docx` pre-flight.
  - `workflows/manuscript_pre_submission_audit.py`: Multi-angle pre-submission audit covering methods, reporting checklists, prose, and library citations.
  - `workflows/research_to_public_pack.py`: Cross-floor Floor 1 to Floor 2 pipeline translating a verified paper or chapter into a Brevo newsletter, carousel, and short-form video pack with mandatory independent Fact & Language QA.
  - `workflows/branded_campaign_sprint.py`: Branded multi-channel campaign sprint grounded in a local private Brand Kit with strict governance and commercial firewall checks.
- **Permanent 11-suite regression runner & GitHub Actions CI**: Run `python3 tests/run_all.py` anytime (and automatically on every push via `.github/workflows/ci.yml`) to validate all JSON configs, 14-agent roster sync, 16 skills, Python 3.9 syntax, `.docx` + page-budget pre-flight, Mendeley library import/earliest-year/update/search, Survey QA, Table 1, ICM Walk Test, hook/MCP Files + Brands protocol, all Floor 2 Comms Studio CLIs, UI CSP safety, and zero personal path leaks.

## Privacy & Commercial Firewall

All personal research data and private brand assets stay strictly outside this repository:
- Personal Reference Library: `~/.gemini/brummie-lab-library/`
- Private Brand Kits: `~/.gemini/brummie-lab-comms/brands/`
- Private Domain Language Rulepacks: `~/.gemini/brummie-lab-comms/rulepacks/`

Only generic example templates (`example-brand.json`, `words-matter-gambling.json`) are committed to GitHub.

## Lab Defaults

- **Citations**: Vancouver by default (supports APA 7th and Harvard per target journal)
- **Quantitative & Econometric stack**: Python (primary), Stata, and R
- **Writing format**: Microsoft Word (`.docx`)
- **Spelling**: British English (UK) by default (switches to US English when required by target journal)

## Installation (Use Anywhere)

Clone directly into your Antigravity global plugins directory so the lab is available across every workspace on your machine:

```bash
git clone https://github.com/IllinGani/brummie-researcher-lab.git \
  ~/.gemini/config/plugins/brummie-researcher-lab
```

Antigravity discovers the plugin automatically with no restart required.

### Updating

```bash
git -C ~/.gemini/config/plugins/brummie-researcher-lab pull
```

### Recommended Companion Plugin

Pair **Brummie Researcher Lab** with the official **Scientific Literature** plugin from the Antigravity Marketplace to give your specialists live access to PubMed, OpenAlex, Europe PMC, bioRxiv/medRxiv, ClinicalTrials.gov, full-text PDF extraction, and automated citation verification.

## Example Prompts

- *"Have the economist and quantitative-statistician design a staggered Difference-in-Differences impact evaluation for a local authority intervention in Python and Stata."*
- *"Have the public health & systematic reviewer draft a PubMed + Embase search strategy and ask the lab administrator to build our PRISMA screening tracker."*
- *"Build a 2-page Word policy brief on using SAIL Databank to study mental health among knife-crime survivors, audited by Peer Reviewer #2 and verified against our Lab Reference Library."*
- *"Translate Chapter 1 of my thesis into an 8-slide carousel and Brevo HTML newsletter using my local Brand Kit, gated by the Fact & Language Checker."*
- *"Draft a Stage 1 NIHR Public Health Research (or Wellcome / UKRI / Youth Endowment Fund) grant outline with a Plain English Summary, PIRIT PPIE plan, MRC logic model, and mock funding panel critique."*
- Use `/teamwork` in Antigravity to run multiple lab members collaboratively on a larger paper, thesis chapter, or cross-floor launch.
