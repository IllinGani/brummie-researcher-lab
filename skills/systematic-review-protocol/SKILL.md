---
name: systematic-review-protocol
description: >-
  Guides PRISMA 2020 systematic reviews and scoping reviews end-to-end: PICO/SPIDER
  question framing, multi-database Boolean/MeSH search strategies, screening logs,
  structured data extraction, risk-of-bias appraisal (RoB 2, ROBINS-I, NOS, CASP),
  and GRADE certainty synthesis. Use when designing or running a literature review.
---

# Systematic Review & Evidence Synthesis SOP (PRISMA 2020)

Follow this reproducible workflow for systematic reviews, scoping reviews (PRISMA-ScR), rapid reviews, and meta-analyses.

## Step 1: Frame the Question & Eligibility Criteria

Choose the matching framework:
- **PICO / PECO**: Interventions or epidemiological exposures (Population, Intervention/Exposure, Comparator, Outcome, plus Study Design & Setting).
- **SPIDER**: Qualitative or mixed-methods reviews (Sample, Phenomenon of Interest, Design, Evaluation, Research type).
- **PCC**: Scoping reviews (Population, Concept, Context).

Produce an explicit **Eligibility Table** (`Domain | Inclusion Criteria | Exclusion Criteria | Rationale`) suitable for PROSPERO / OSF registration (PRISMA-P compliant).

## Step 2: Build Reproducible Search Strategies

1. Map each concept into two parallel blocks: **Controlled Vocabulary** (MeSH for PubMed/MEDLINE, Emtree for Embase, CINAHL Headings) + **Free-Text Synonyms** (`[tiab]`, truncation `*`, phrase quotes).
2. Combine synonyms with `OR` and concepts with `AND`.
3. Translate syntax explicitly per target database (PubMed, Ovid MEDLINE, Embase, Scopus, Web of Science, Cochrane CENTRAL) and log exact search dates and filters.
4. When **Scientific Literature** skills (`pubmed-database`, `literature-search-openalex`, `literature-search-europepmc`, `clinical-trials-database`, `literature-search-biorxiv`) are installed, test queries and gather records directly rather than guessing hit counts.

## Step 3: Screening & PRISMA 2020 Flow Tracking

- Maintain a structured screening log (`Record ID | Citation | Stage [Title/Abstract or Full-Text] | Decision [Include/Exclude/Unclear] | Exclusion Reason Code | Notes`).
- Standardise full-text exclusion reasons (e.g., *Wrong population*, *Wrong exposure/intervention*, *Wrong outcome*, *Wrong study design*, *Conference abstract only*, *Duplicate*) so PRISMA 2020 flow counts reconcile exactly.

## Step 4: Data Extraction & Risk-of-Bias Appraisal

1. Define a standardised extraction schema (and use `dataset-curator` / `paper-processing` when processing PDFs at scale): Study ID, Country, Setting, Design, Sample Size & Characteristics, Exposure/Intervention, Comparator, Follow-up, Outcome Measures, Effect Estimates (95% CI), Covariates Adjusted, Funding/COI.
2. Match the appraisal tool to study design:
   - RCTs → **Cochrane RoB 2**
   - Non-randomised intervention studies → **ROBINS-I**
   - Cohort / Case-Control → **Newcastle-Ottawa Scale (NOS)** or **JBI**
   - Cross-sectional → **JBI Analytical Cross-Sectional** or **AXIS**
   - Qualitative → **CASP** or **JBI Qualitative**
   - Mixed methods → **MMAT**

## Step 5: Synthesis & Reporting

- Quantitative pooling: coordinate with `quantitative-statistician` for random-effects meta-analysis, heterogeneity ($I^2$, $\tau^2$, prediction intervals), sensitivity analyses, and publication bias checks.
- Narrative synthesis: follow **SWiM** (Synthesis Without Meta-analysis) reporting items.
- Rate certainty of evidence using **GRADE** (or **GRADE-CERQual** for qualitative evidence) and format Summary of Findings tables cleanly for **Microsoft Word (`.docx`)** using **Vancouver** citations by default.
