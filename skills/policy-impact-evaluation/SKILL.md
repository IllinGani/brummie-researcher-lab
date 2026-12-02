---
name: policy-impact-evaluation
description: >-
  Guides quasi-experimental policy and impact evaluation (Difference-in-Differences,
  staggered DiD, event studies, Propensity Score Matching [PSM] & PSM-DiD,
  Synthetic Control/SDID, IV/2SLS, RDD, comparative ITS) and public-sector
  cost-benefit appraisal (HM Treasury Magenta & Green Book) in Python, Stata,
  and R. Use when designing or coding causal policy evaluations.
---

# Policy & Impact Evaluation SOP (Quasi-Experimental Econometrics)

Use this workflow when designing, implementing, or critiquing causal evaluations of public, social, policing/justice, regulatory, or public health policies.

## 1. Define the Causal Identification Strategy First

Before writing any code, document these six elements clearly:
1. **Policy / Intervention & Timing**: Exact rollout dates, eligibility rules, intensity/dosage, and whether adoption is simultaneous or staggered across areas/cohorts.
2. **Estimand**: Average Treatment Effect on the Treated (**ATT**), Local Average Treatment Effect (**LATE**), or Intention-to-Treat (**ITT**).
3. **Counterfactual / Comparison Group**: Never-treated units, not-yet-treated units, synthetic weighted donor pool, or threshold-adjacent units.
4. **Core Identifying Assumptions**: Parallel trends & no anticipation (DiD), exclusion & monotonicity (IV), local continuity & no manipulation (RDD), no spillovers/SUTVA.
5. **Threats to Validity**: Concurrent policies, compositional shifts, spatial displacement/spillovers, anticipation, or measurement changes.
6. **Clustering & Inference**: Level at which treatment is assigned (e.g., Local Authority, Police Force Area, GP practice); use **wild cluster bootstrap** when cluster count is small ($G < 30$–$50$).

## 2. Select & Execute the Right Estimator

| Design | When to Use | Key Diagnostics & Robustness | Stack Implementations |
| :--- | :--- | :--- | :--- |
| **Canonical 2×2 DiD & Event Study** | Single rollout time across treated vs. never-treated units | Event-study pre-treatment leads (joint F-test + visual CI inspection); Rambachan-Roth HonestDiD sensitivity | **Python**: `pyfixest`, `statsmodels` · **Stata**: `reghdfe` · **R**: `fixest` |
| **Staggered DiD** | Units adopt policy at different times | **Never rely solely on naive TWFE**; run Goodman-Bacon decomposition and use heterogeneity-robust estimators (Callaway & Sant'Anna, Sun & Abraham, or imputation) | **Python**: `pyfixest`, `differences` · **Stata**: `csdid`, `eventstudyinteract`, `did_imputation`, `bacondecomp` · **R**: `did`, `fixest::sunab` |
| **Synthetic Control / SDID** | One or few treated cities/regions/local authorities | Pre-treatment RMSPE fit; placebo-in-space, placebo-in-time, leave-one-out donor checks | **Python**: `causalpy`, custom CVXPY · **Stata**: `sdid`, `synth` · **R**: `Synth`, `synthdid` |
| **Instrumental Variables (IV / 2SLS)** | Endogenous treatment with credible exogenous shifter | First-stage F-statistic ($F > 10$ / effective F); Anderson-Rubin weak-IV CIs; balance on observables; exclusion narrative | **Python**: `linearmodels` · **Stata**: `ivreghdfe` · **R**: `fixest::feols` |
| **Regression Discontinuity (RDD)** | Eligibility determined by a strict score/age/deprivation cutoff | Manipulation density test (McCrary / `rddensity`); covariate smoothness at cutoff; bandwidth sensitivity; donut-hole check | **Python**: `rdrobust` · **Stata**: `rdrobust`, `rddensity` · **R**: `rdrobust`, `rddensity` |
| **Propensity Score Matching (PSM) & PSM-DiD** | Selection into treatment on rich pre-treatment observables (combine with DiD when longitudinal pre/post data exist) | Pre-treatment covariates only; common support/overlap plot; covariate balance table + Love plot (SMD < 0.1, variance ratios 0.5–2.0); sensitivity across algorithms (caliper, kernel, CEM, IPTW); Abadie-Imbens SEs & Rosenbaum bounds for hidden bias | **Python**: `scikit-learn`, `statsmodels` · **Stata**: `psmatch2`, `teffects psmatch`, `pstest`, `rbounds`, `ebalance` · **R**: `MatchIt`, `cobalt`, `WeightIt`, `rbounds` |

## 3. Mandatory Robustness & Heterogeneity Battery

Every serious impact evaluation should report:
1. **Event-study plot** (for DiD/panel designs: showing pre-trends and dynamic post-policy trajectory with 95% CIs) or **Common Support & Love Plot** (for PSM designs: propensity score overlap histograms + pre-/post-matching Standardised Mean Differences targeting $\text{SMD} < 0.1$).
2. **Alternative control groups & matching estimators** (never-treated vs. not-yet-treated; or across 1:1 caliper, $k$:1 nearest-neighbour, kernel, CEM, and IPTW / doubly robust specifications).
3. **Placebo & Hidden-Bias Sensitivity Tests** (fake policy dates, unaffected placebo outcomes, spatial spillover rings for displacement, and **Rosenbaum bounds** / Oster $\delta$ / E-values for unobserved confounding in PSM).
4. **Subgroup / Equity Heterogeneity**: Test whether impacts vary by socioeconomic deprivation (e.g., IMD quintiles), urban/rural setting, age, or baseline risk.

## 4. Public-Sector Economic & Social Value Appraisal (Optional Extension)

When assessing value for money (aligned with **HM Treasury Magenta Book & Green Book**):
- Translate causal impact estimates ($\Delta Y$) into monetised social benefits using transparent, documented valuation sources (e.g., Home Office Economic & Social Costs of Crime, local public service unit costs — mark unsourced figures `[PLACEHOLDER]`).
- Adjust explicitly for **deadweight, displacement, leakage, and attribution**.
- Report **Net Present Social Value (NPSV)**, **Benefit-Cost Ratio (BCR)**, and sensitivity bounds (optimistic / central / conservative), noting distributional equity across deprived vs. affluent areas.

## 5. Word (`.docx`) Reporting Standards

- Present a clean **Identification & Specification Table**, a publication-ready **Event-Study Figure** (300+ DPI, clear zero-line and policy-onset reference line), and a **Main Results + Robustness Table** with fixed-effects rows, cluster counts, and explanatory footnotes formatted for **Microsoft Word (`.docx`)** in **Vancouver** style by default.
