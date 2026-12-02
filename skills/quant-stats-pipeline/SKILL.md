---
name: quant-stats-pipeline
description: >-
  Reproducible quantitative and biostatistical analysis SOP across Python (primary),
  Stata, and R. Covers project structure, data audits, missingness, DAGs, Table 1,
  regression/survival/mixed modeling, assumption diagnostics, sensitivity analyses,
  and Word (.docx) table export. Use when designing or coding quantitative studies.
---

# Quantitative & Statistical Analysis Pipeline SOP

Follow this reproducible workflow for observational studies, routine health data analyses, clinical trials, and statistical modelling across **Python** (primary), **Stata**, and **R**.

## 1. Reproducible Project Layout

Keep raw data immutable and separate scripts from outputs:

```text
analysis/
├── 01_data_raw/          # Read-only source files
├── 02_data_derived/      # Cleaned analytic datasets + data dictionary
├── 03_scripts/           # Numbered scripts: 01_clean, 02_table1, 03_models, 04_sensitivity
└── 04_outputs/
    ├── tables/           # Word (.docx) and CSV publication tables
    └── figures/          # 300+ DPI PNG/SVG/TIFF figures
```

Always declare package versions, set a fixed random seed (`np.random.seed` / `set seed` / `set.seed`), and log exact N retained/excluded at every filtering step for the STROBE/CONSORT flow diagram.

## 2. Pre-Modelling Data & Causal Audit

1. **Data Quality Check**: Verify unique IDs, impossible/out-of-range values, date chronology, and consistent units.
2. **Missing Data Audit**: Tabulate missingness (`n`, `%`) per variable and check whether missingness differs by outcome or exposure (MCAR vs MAR vs MNAR).
3. **Causal Specification**: Sketch or state the **DAG** (exposure, outcome, confounders, mediators, colliders). Do **not** adjust for mediators when estimating total effects, and never adjust for colliders.

## 3. Analysis Execution & Diagnostics

1. **Table 1 (Baseline Characteristics)**:
   - Report `mean (SD)` for approximately symmetric continuous variables, `median (IQR)` for skewed variables, and `n (%)` for categorical variables, plus explicit missing counts.
2. **Primary Model**:
   - Match link/family to outcome (linear, logistic, modified Poisson for common binary outcomes to estimate risk ratios, Cox PH / competing risks for time-to-event, mixed-effects / GEE for clustered or repeated measures).
   - Report **effect estimates + 95% CIs + exact p-values** (avoid interpreting solely via `p < 0.05`).
3. **Assumption & Sensitivity Checks**:
   - Check linearity (splines/residuals), multicollinearity (VIF), proportional hazards (Schoenfeld test), overdispersion, and influential outliers.
   - Run pre-specified sensitivity analyses (e.g., Multiple Imputation [MICE] vs complete case, alternative covariate sets, E-value for unmeasured confounding, subgroup interactions).

## 4. Stack-Specific Word (`.docx`) Export

- **Python (Primary)**: Export formatted tables using `python-docx` (three-line academic style, aligned decimals, footnotes) and save figures at `dpi=300`.
- **Stata**: Use clean `.do` headers (`version 18`, `clear all`, `set more off`) and export directly to Word via `putdocx` or `esttab ... using table.rtf`.
- **R**: Export clean Word tables with `gtsummary::as_flex_table()` + `flextable::save_as_docx()`.

Verify compliance with **STROBE**, **RECORD**, **CONSORT**, or **TRIPOD** before drafting Results for Word.
