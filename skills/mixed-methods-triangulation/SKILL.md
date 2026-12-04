---
name: mixed-methods-triangulation
description: >-
  Structured mixed-methods research and triangulation SOP bridging quantitative
  and qualitative strands: Creswell & Plano Clark designs, Pillar Integration
  Process (PIP), convergence/complementarity/silence/dissonance matrices,
  publication-ready Joint Display tables for Word (.docx), and GRAMMS/MMAT
  reporting. Use when designing or integrating mixed-methods studies.
---

# Mixed Methods Integration & Triangulation SOP

Follow this workflow whenever designing a mixed-methods study or integrating quantitative (`quantitative-statistician` / `economist`) and qualitative (`qualitative-researcher`) evidence into defensible meta-inferences.

## 1. Specify the Integration Architecture

State explicitly:
1. **Core Design** (Creswell & Plano Clark / Fetters et al.):
   - **Convergent Parallel (`QUANT + QUAL`)**: Both strands collected/analysed independently, then merged via joint display and triangulation protocol.
   - **Explanatory Sequential (`QUANT → qual`)**: Qualitative strand purposefully samples/explores mechanisms, subgroup heterogeneity, or unexpected quantitative estimates.
   - **Exploratory Sequential (`QUAL → quant`)**: Qualitative themes inform instrument/survey development or hypothesis testing in the quantitative strand.
   - **Embedded / Multiphase**: Nested qualitative process evaluation within a quasi-experimental or trial impact evaluation (aligned with the **UK MRC Complex Interventions Framework**).
2. **Integration Levels**: Explicitly describe integration at the **Design**, **Methods** (connecting, building, merging, embedding), and **Interpretation/Reporting** levels.

## 2. Execute the Triangulation Protocol & Pillar Integration Process (PIP)

Apply the four-stage **Pillar Integration Process** (Johnson et al.) alongside the **Triangulation Protocol** (Farmer et al.; O'Cathain et al.):

1. **Listing**: Extract verified quantitative findings (exact effect estimates, 95% CIs, subgroup strata, missingness caveats) from `quantitative-statistician` and verified qualitative themes (theme definitions, deviant cases, verbatim quote IDs) from `qualitative-researcher`.
2. **Matching**: Align quantitative indicators and qualitative themes horizontally across shared conceptual domains or research questions.
3. **Checking**: Assign each domain an explicit **Triangulation Verdict**:
   - **Convergence**: Both strands agree and reinforce the same conclusion.
   - **Complementarity**: Strands illuminate different facets, mechanisms, or contexts of the same phenomenon.
   - **Silence**: A finding appears in one strand but is absent in the other (investigate whether due to measurement gaps, sampling scope, or participant salience).
   - **Dissonance**: Strands contradict one another — **never smooth over dissonance**; treat it as an analytical signal requiring explicit investigation (measurement validity, subgroup masking, reporting bias, or contextual heterogeneity).
4. **Pillar-Building (Meta-Inferences)**: Synthesise an integrated meta-inference explaining *what we know jointly that neither strand could establish alone*, and sense-check it with `ppie-officer` for real-world resonance.

## 3. Publication-Ready Joint Display Table (Word `.docx`)

Format joint displays cleanly as three-line academic tables using this standard schema:

| Domain / Question | Quantitative Strand (Estimate, 95% CI, Subgroup) | Qualitative Strand (Theme & Verbatim Quote ID) | Triangulation Verdict | Integrated Meta-Inference & Policy/Practice Implication |
| :--- | :--- | :--- | :--- | :--- |
| Domain 1 | `[AWAITING QUANT INPUT]` | `[AWAITING QUAL INPUT]` | `[VERDICT: TBD]` | Integrated synthesis grounded in both strands |

## 4. Reporting Quality, Integrity & Fast Export

- **Reporting checklists**: Verify every protocol or manuscript against **GRAMMS** (Good Reporting of a Mixed Methods Study — 6 items) and **MMAT** (Mixed Methods Appraisal Tool).
- **Strict zero-fabrication rule**: Never invent statistical values or participant quotes. Cite exact figures and verbatim quote IDs supplied by `quantitative-statistician` and `qualitative-researcher`, or explicitly mark pending inputs (`[AWAITING QUANT INPUT]`, `[AWAITING QUAL INPUT]`, `[VERDICT: TBD]`).
- **Visual joint displays**: Pass verified joint display data files to `scientific-figure-designer` when a visual matrix or logic diagram is needed.
- **Fast Word export**: Convert completed Markdown briefs/joint displays to A4 Word (`.docx`) using `skills/word-manuscript-prep/scripts/md_to_academic_docx.py`.
