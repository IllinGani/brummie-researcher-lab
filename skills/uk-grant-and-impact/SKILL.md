---
name: uk-grant-and-impact
description: >-
  End-to-end UK research grant, fellowship, and evaluation tender SOP tailored to
  NIHR, UKRI (MRC, ESRC, FLF), Wellcome, and UK charities/trusts (Youth Endowment
  Fund, The Health Foundation, Nuffield Foundation, JRF, GambleAware). Covers
  funder-specific criteria, R4RI narrative CVs, Plain English Summaries, PPIE
  costings, MRC logic models, Green Book value for money, and mock panel review.
---

# UK Research Grants, Fellowships & Impact SOP

Follow this workflow when drafting fellowship applications, research grant proposals, expressions of interest (EOIs), or evaluation tenders for UK health, social policy, and public health funders.

## 1. Align Early to the Target Funder's Exact Lens

Confirm the exact scheme, stage (Stage 1 outline vs. Stage 2 full bid), word/page limits, and funder priorities before drafting:

| Funder | Core Assessment Lens | Mandatory / High-Weight Components |
| :--- | :--- | :--- |
| **NIHR** (RfPB, PHR, HSDR, Fellowships, Global Health) | Direct benefit to patients, public, NHS, social care, or local authorities; clear trajectory to practice/commissioning | **Plain English Summary** (accessible, jargon-free), **PPIE plan** (UK Standards + PIRIT + NIHR Payment Guidance), **Research Inclusion & Inequalities** (CORE20PLUS5 / PROGRESS-Plus), **Value for Money**, realistic NHS/LA governance timeline |
| **UKRI** (ESRC, MRC, AHRC, FLF) | Research excellence, methodological originality, capability to deliver, wider societal/economic impact | **Vision & Approach** (clear research questions, work packages, risk register), **R4RI Narrative CV** (4 modules: Contributions to Knowledge, Development of Others, Research Community, Broader Society), **Data Management Plan**, **Trusted Research & Ethics** |
| **Wellcome** (Early-Career, Career Development, Discovery, Mental Health / Climate / Infectious Disease) | Bold, ambitious, high-impact questions that shift a field; supportive research environment | **Ambition & Research Proposal**, **Research Environment & Culture** (inclusive, healthy, mentoring culture), **Outputs Management Plan** (open access, FAIR data/code sharing), **EDI & Lived Experience** (especially in Mental Health schemes) |
| **UK Charities & Independent Trusts** (Youth Endowment Fund [YEF], Health Foundation, Nuffield, JRF, GambleAware) | Practical real-world change for affected communities; credible proportionate evaluation; strong partner buy-in | **Theory of Change / UK MRC Logic Model**, clear policy/practice partner letters & VCSE co-production, proportionate causal design (feasibility → efficacy/impact → scale-up), **HM Treasury Green/Magenta Book** value-for-money framing, crisp executive summary |

## 2. Lab Division of Labour (Multi-Agent Bid Assembly)

Coordinate across the Brummie Researcher Lab using bounded 1-round peer handoffs and shared working files (`bid/`):

1. **Framing, Evidence Gap & Logic Model** (`public-health-reviewer`): Synthesise the verified evidence gap (using **Scientific Literature** tools), frame structural determinants and equity (IMD, CORE20PLUS5, PROGRESS-Plus), and draft the UK MRC Theory of Change / Logic Model.
2. **Causal Design, Power & Value for Money** (`quantitative-statistician` + `economist`): Specify sample size/power with justified parameters, causal DAG / identification strategy (DiD, PSM, RCT, cohort), missingness plan (MICE), and HM Treasury Green Book economic/CBA framing.
3. **Qualitative & Integration Strands** (`qualitative-researcher` + `mixed-methods-researcher`): Specify process evaluation (MRC/RE-AIM/CFIR), purposive sampling with information power, and convergent/sequential joint display integration (GRAMMS).
4. **PPIE, Plain English Summary & Impact Pathways** (`ppie-officer`): Draft the NIHR-grade Plain English Summary, PIRIT Planning/Tracking approach, trauma-informed safeguarding, VCSE partnerships, and GRIPP2/Pathways-to-Impact narrative.
5. **Project Plan, Gantt, Risk Register & Budget Justification** (`lab-administrator`, `flash` model): Build the work-package milestone table, UK GDPR/ethics/HRA/REC roadmap, PPIE reimbursement budget structure (referencing NIHR Payment Guidance without inventing unverified institutional salary/FEC rates), and risk/mitigation register.
6. **Mock Funding Panel Stress-Test** (`peer-reviewer`): Audit the full draft as a tough funding panel reviewer (checking feasibility, overclaiming, methodological weak spots, PPIE tokenism, and value-for-money gaps) and write a structured critique to `review/mock_panel_review.md`.
7. **Editorial Polish & Word Pack** (`academic-editor`): Tighten strictly to scheme word limits in natural British English (cohesive paragraphs, zero em-dashes, Vancouver/scheme references) and export clean `.docx` files using `skills/word-manuscript-prep/scripts/md_to_academic_docx.py`.

## 3. Core Bid Sections & Structural Templates

### A. Plain English Summary (250–300 words, NIHR standard)
Write in warm, plain British English (aim for accessible everyday language, no unexplained acronyms):
1. Why this problem matters in real life (place-based context, who is affected).
2. What the study aims to find out.
3. How the research will be done (methods in plain terms).
4. How patients, young people, or communities are involved throughout (PPIE).
5. How findings will be shared and used to make a real-world difference.

### B. Work Package & Risk Register Table (Word-Ready)
- **Work Packages**: `WP # & Title | Lead | Months | Key Deliverables | Go/No-Go Milestone`
- **Risk Register**: `Risk Description | Likelihood / Impact | Concrete Mitigation Strategy | Owner`

### C. R4RI Narrative CV (UKRI 4 Modules)
Structure concisely around evidence and impact rather than raw publication lists:
1. Contributions to the generation of new ideas, tools, methodologies, or knowledge.
2. Development of others and maintenance of effective working relationships.
3. Contributions to the wider research and innovation community.
4. Contributions to broader research/innovation users and audiences (policy, public, VCSE).

## 4. Strict Integrity & Verification Rules

- **Never fabricate** pilot data, institutional Full Economic Costing (FEC) figures, partner support letters, ethics reference numbers, or citations. Clearly mark unconfirmed local figures as `[CONFIRM WITH RESEARCH OFFICE / FEC]` or `[INSERT PILOT DATA]`.
- Always verify every cited paper, guideline, and DOI (using `citation-checker` / Scientific Literature skills where available) before submission.
- Respect every scheme word and page limit strictly — never leave placeholder text (`[TBD]`, `[INSERT]`) unflagged in final drafts.
