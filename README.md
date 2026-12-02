# Brummie Researcher Lab

A multidisciplinary personal research lab plugin for **Google Antigravity**, built by **Illin Gani** (*The Brummie Researcher* — [illingani.co.uk](https://illingani.co.uk)).

Rooted in Birmingham and grounded in the ethos of **illingani.co.uk**, this lab is built to bridge rigorous academic methodology with real-world public impact:

- **Democratising Data & Systems Thinking** — Unpacking the structural *systems* behind statistics rather than treating violence, ill-health, or deprivation as isolated individual events.
- **Place-Based Empathy** — Attentive to how postcode inequalities, socioeconomic deprivation, and urban realities shape everyday lives, with non-stigmatising, equity-conscious framing.
- **Proactive Prevention & Evidence-Based Policy** — Championing upstream, preventative public policy and rigorous causal impact evaluation over costly downstream crisis reaction.

Designed for researchers working across **public health, violence prevention, health inequalities, primary care/electronic health records, commercial determinants (e.g., gambling harms), and public policy evaluation** — using **Microsoft Word (`.docx`)**, **Python / Stata / R**, and **Vancouver / APA / Harvard** citations.

---

## Meet the Lab (10 Specialist Agents)

| Agent | Specialty |
| :--- | :--- |
| **Lab Administrator** (`lab-administrator`) | Research project tracking, PhD/grant timelines, ethics & UK GDPR checklists, folder hygiene, meeting minutes, journal submission packs |
| **Qualitative Researcher** (`qualitative-researcher`) | Reflexive Thematic Analysis (Braun & Clarke), Framework Analysis, topic guides, quote-grounded codebooks, reflexivity memos, COREQ/SRQR |
| **Quantitative Researcher** (`quantitative-researcher`) | Observational & routine health/administrative data pipelines, data cleaning, Table 1, reproducible Python/Stata/R scripts, STROBE/RECORD/CONSORT |
| **Systematic Reviewer** (`systematic-reviewer`) | PRISMA 2020, PROSPERO protocols, PICO/SPIDER search strings, screening, extraction, RoB 2 / ROBINS-I / NOS / CASP, GRADE |
| **Academic Editor** (`academic-editor`) | Academic prose polishing, public-facing translation, UK/US English consistency, Word `.docx` formatting, Vancouver (default) / APA / Harvard citations, cover letters |
| **Peer Reviewer** (`peer-reviewer`) | Constructive "Reviewer #2" critique, bias/identification/validity audits, reporting checklist checks, point-by-point rebuttal tables |
| **Public Health Specialist** (`public-health-specialist`) | Epidemiology, social & commercial determinants of health, place-based inequalities, violence as a public health issue, MRC/RE-AIM/CFIR evaluation, UK & global policy translation |
| **Statistician** (`statistician`) | Power & sample size, DAGs/causal inference, regression/mixed/survival/Bayesian models, multiple imputation (MICE), diagnostics & meta-analysis |
| **Economist** (`economist`) | Applied policy & impact evaluation: Difference-in-Differences (canonical & staggered), Propensity Score Matching (PSM & PSM-DiD), Synthetic Control/SDID, IV, RDD, HM Treasury Green/Magenta Book CBA, crime/justice/public policy & institutional incentives |
| **Scientific Figure Designer** (`scientific-figure-designer`) | Publication-grade scientific figures (DiD event studies, PSM Love/overlap plots, forest plots, KM curves, IMD inequality charts), PRISMA/STROBE/RoB diagrams, causal DAGs, and SVG graphical abstracts (300–600 DPI + vector) |

---

## Included Lab SOP Skills

Skills load automatically on demand (progressive disclosure):

- **`word-manuscript-prep`** — Word `.docx` manuscript formatting, publication tables, Track Changes revision tables, and Vancouver / APA / Harvard referencing.
- **`systematic-review-protocol`** — End-to-end PRISMA 2020 search, screening, extraction, risk-of-bias, and GRADE synthesis workflow.
- **`qualitative-analysis-sop`** — Braun & Clarke Reflexive Thematic Analysis and Framework Analysis procedures with COREQ/SRQR compliance.
- **`quant-stats-pipeline`** — Reproducible quantitative & biostatistical workflow across Python (primary), Stata, and R.
- **`policy-impact-evaluation`** — Quasi-experimental causal inference (DiD, staggered DiD, PSM & PSM-DiD, Synthetic Control, IV, RDD) and HM Treasury Green/Magenta Book public policy CBA in Python, Stata, and R.
- **`peer-review-and-rebuttal`** — Structured critical appraisal and diplomatic Response-to-Reviewers table builder.
- **`scientific-figure-generator`** — Publication-grade scientific plotting (Python/R/Stata), PRISMA/STROBE/RoB diagrams, causal DAGs, colourblind-safe styling, visual QA, and Word captions.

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

- *"Have the economist and statistician design a staggered Difference-in-Differences impact evaluation for a local authority intervention in Python and Stata."*
- *"Have the systematic reviewer draft a PubMed + Embase search strategy and ask the administrator to build our PRISMA screening tracker."*
- *"Ask the public health specialist and economist to evaluate the equity, prevention, and cost-benefit implications of a violence reduction policy."*
- *"Ask the peer reviewer to critique my Chapter 1 draft like Reviewer #2, then have the academic editor produce a Word-ready revision table in Vancouver style."*
- Use `/teamwork` in Antigravity to run multiple lab members collaboratively on a larger paper or thesis chapter.
