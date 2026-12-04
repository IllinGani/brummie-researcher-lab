---
name: ppie-pirit-protocol
description: >-
  Structured Patient and Public Involvement and Engagement (PPIE) workflow using
  the PIRIT toolkit (Public Involvement in Research Impact Toolkit — Planning Tool
  and Tracking Tool), NIHR UK Standards for Public Involvement, trauma-informed
  safeguarding, NIHR Payment Guidance, GRIPP2 reporting, and plain-English impact
  translation. Use when designing, budgeting, tracking, or reporting PPIE work.
---

# PPIE & PIRIT Impact Protocol SOP

Follow this workflow whenever designing, planning, safeguarding, tracking, or reporting Patient and Public Involvement and Engagement (PPIE) activities across applied health, public health, violence prevention, mental health, or social policy studies.

## 1. Establish Core PPIE Distinctions & Ethos

- Distinguish clearly between:
  - **Involvement**: research carried out *with* or *by* members of the public (advisory contributors, co-applicants, co-researchers) — not research subjects.
  - **Engagement**: sharing, discussing, and co-disseminating research knowledge with communities, practitioners, and the public.
  - **Participation**: taking part as research subjects providing data (requires formal research ethics consent).
- Use non-stigmatising, asset-based, equity-conscious framing aligned with UK **PROGRESS-Plus** and **NHS CORE20PLUS5** priorities, avoiding tokenism and consultation fatigue.

## 2. Apply the PIRIT Toolkit (Planning & Tracking)

Use **PIRIT** (Public Involvement in Research Impact Toolkit, co-developed by public contributors and researchers at the Wales Cancer Research Centre and Marie Curie Research Centre, Cardiff University) mapped explicitly onto all six **NIHR UK Standards for Public Involvement** (*Inclusive Opportunities, Working Together, Support and Learning, Governance, Communications, Impact*):

### A. PIRIT Planning Tool (Map Across the Research Cycle)

| Research Stage | Planned Public Involvement Activity | Linked NIHR UK Standard(s) | Intended Real-World Influence |
| :--- | :--- | :--- | :--- |
| **Question & Design** | Co-refine study aims, primary/secondary outcomes, and equity lens with lived-experience panel | Inclusive Opportunities, Governance | Outcomes reflect lived priorities rather than purely clinical/service metrics |
| **Recruitment & Instruments** | Co-review topic guides, survey wording, and outreach channels for accessibility and stigma | Working Together, Communications | Higher trust, safer phrasing, and more equitable reach across underserved groups |
| **Analysis & Co-interpretation** | Sense-check qualitative themes and mixed-methods meta-inferences with public contributors | Working Together, Support & Learning | Prevents misinterpretation and grounds findings in community context |
| **Dissemination & Impact** | Co-produce plain-English summaries, VCSE briefings, and "You Said, We Did" feedback | Communications, Impact | Actionable uptake by communities, local authorities, ICBs, and VRPs |

### B. PIRIT Tracking Tool (Record Tangible Difference)

Maintain a shared living log with `lab-administrator` capturing six fields for every involvement touchpoint:
`Date & Stage | How Public Contributed | What Contributors Aimed to Influence | What Actually Changed (or Why Not) | Why It Matters (Impact) | Linked NIHR UK Standard`

## 3. Trauma-Informed Safeguarding, Governance & Reimbursement

For sensitive topics (e.g., knife and youth violence, mental health, custody/justice, domestic/gender-based violence, gambling harms):
1. **Safeguarding & Distress Protocol**: Avoid prompting graphic recounting of traumatic events; agree pause/opt-out signals upfront; partner with trusted VCSE, youth, or lived-experience organisations for co-facilitation and warm post-session signposting/debriefs.
2. **UK GDPR & Ethics Clarity**: Record public-contributor contact and payment details separately from research participant datasets; offer pseudonymised or anonymous acknowledgement options.
3. **Fair Reimbursement (NIHR Payment Guidance)**: Budget proactively for contributor honoraria, travel, childcare/carer cover, digital access/data top-ups, and translation/interpretation. Offer flexible payment methods and confidential signposting to independent welfare-benefits advice so involvement never jeopardises state benefits.

## 4. Reporting, Lab Handoffs & Word Export

- **Lab handoffs**: Coordinate directly with `qualitative-researcher` (topic guides and theme sense-checks), `quantitative-statistician` (outcome relevance and plain-English takeaways), `mixed-methods-researcher` (triangulated meta-inferences), and `lab-administrator` (budgets, safeguarding, and PIRIT log).
- **Reporting standard**: Align manuscript and grant sections with **GRIPP2** (Short Form for general papers/grants; Long Form for standalone PPIE papers) and NIHR Plain English Summary guidance.
- **Integrity rule**: Never fabricate contributor quotes, attendance counts, or completed workshops; clearly label proposed plans as `[PLANNED PPIE]`.
- **Fast Word export**: Convert structured Markdown PPIE plans directly to A4 Word (`.docx`) using `skills/word-manuscript-prep/scripts/md_to_academic_docx.py --preset brief`.
