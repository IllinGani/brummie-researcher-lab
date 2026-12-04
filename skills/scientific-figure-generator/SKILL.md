---
name: scientific-figure-generator
description: >-
  Generates publication-grade scientific figures, statistical/econometric plots
  (event-study DiD, PSM Love/overlap plots, forest plots, Kaplan-Meier curves,
  IMD inequality charts), structured diagrams (PRISMA 2020, STROBE, RoB traffic
  lights, causal DAGs), and clean SVG graphical abstracts formatted for journals
  and Microsoft Word (.docx). Use whenever creating, styling, or fixing academic
  figures and diagrams.
---

# Scientific Figure Generator SOP

Follow this workflow whenever producing academic figures, plots, flow diagrams, or graphical abstracts for manuscripts, PhD chapters, policy briefs, or `illingani.co.uk` explainers.

## 1. Choose the Right Rendering Engine

| Visual Type | Required Method | Strict Rule |
| :--- | :--- | :--- |
| **Data Plots** (DiD event studies, PSM Love/overlap, forest, KM, RDD, Synthetic Control, IMD charts, maps) | Reproducible code in **Python** (`matplotlib`/`seaborn`), **R** (`ggplot2`/`patchwork`), or **Stata** (`coefplot`/`twoway`) | **Never** use AI image generation for quantitative data, error bars, axes, or exact statistics. |
| **Exact Flow & Appraisal Diagrams** (PRISMA 2020, STROBE, CONSORT, RoB traffic lights, causal DAGs) | Programmatic **Python** (`matplotlib.patches` / `graphviz`) or clean hand-crafted **SVG** rendered to high-DPI PNG | Every count and arrow must reconcile exactly with manuscript text/tables. |
| **Conceptual Diagrams & Graphical Abstracts** (logic models, social determinants frameworks, editorial illustrations) | Clean editable **SVG** (preferred for sharp text) or brief for Antigravity's `image-generator` (non-quantitative artwork only) | Clearly label conceptual vs. empirical figures. |

## 2. Publication Style Defaults (Journal & Word `.docx`)

Apply these defaults unless the target journal specifies otherwise:

- **Physical Widths**:
  - Single-column journal figure: `3.35 in` (~85 mm)
  - Full-width Word (`.docx`) / double-column journal figure: `6.5 in` (~165–175 mm)
- **Resolution & Formats**: Export **both** editable vector (`.svg` or `.pdf`) **and** raster `.png` at **300 DPI** (or **600 DPI** for line art/journals like *BMJ* / *The Lancet*).
- **Colourblind-Safe Palette (Okabe-Ito Default)**:
  - Blue `#0072B2` · Vermilion `#D55E00` · Bluish Green `#009E73` · Reddish Purple `#CC79A7` · Orange `#E69F00` · Sky Blue `#56B4E9` · Charcoal `#222222` · Muted Grey `#7F7F7F`
  - Continuous scales: `viridis` or `cividis` (never rainbow/`jet`).
- **Typography & Clean Axes**:
  - Sans-serif font (Arial / Helvetica / DejaVu Sans); axis titles 9–10 pt, tick labels 8–9 pt, bold multi-panel letters (`A`, `B`, `C`) at 11–12 pt top-left.
  - Remove top and right spines; keep gridlines light (`alpha=0.25`) or off; place legends cleanly without overlapping data or annotations.
- **Bundled Python House-Style Module (preferred)**: Import `scripts/brummie_plot_theme.py` from this skill (`~/.gemini/config/plugins/brummie-researcher-lab/skills/scientific-figure-generator/scripts`) to call `apply_brummie_theme()`, `WIDTH_SINGLE`/`WIDTH_DOUBLE`, `OKABE_ITO`, `add_panel_label()`, `plot_event_study()`, `plot_love_balance()`, and `save_publication_figure(fig, "figures/fig1", dpi=300)` for consistent dual PNG + editable SVG export.

## 3. Core Lab Figure Checklists

- **Event-Study DiD Plot**: Reference period ($t = -1$) anchored at $0$ without error bar; horizontal solid/dashed line at $y = 0$; vertical dashed policy-onset line between $t = -1$ and $t = 0$; point estimates + 95% CIs; pre-trend joint test or note in caption.
- **PSM Diagnostics (2-Panel Recommended)**:
  - *Panel A (Common Support)*: Overlaid/mirrored propensity score density or histogram for treated vs. control (showing trimmed off-support region if applicable).
  - *Panel B (Love Plot)*: Absolute Standardised Mean Differences (`|SMD|`) before vs. after matching for every covariate, sorted by unmatched imbalance, with a vertical dashed balance threshold at `0.1`.
- **Forest Plot**: Aligned left columns (Variable/Study, N), central CI whisker plot on log scale for OR/RR/HR (linear for $\beta$/RD), vertical null line (`1.0` or `0`), and right-aligned `Estimate (95% CI)` column.
- **PRISMA 2020 / STROBE Flow Diagram**: Crisp rectangular nodes, consistent arrow hierarchy, explicit exclusion reasons box on the right, and mathematically reconciled counts from identification to final included $N$.
- **Causal DAG**: Distinct visual styling for Exposure, Outcome, Observed Confounders, Mediators, Colliders, and Unmeasured variables; concise legend.

## 4. Mandatory Visual QA & Word Delivery Loop

1. **Generate**: Run the plotting script and save both `.png` (300+ DPI) and `.svg` to a clean `figures/` folder.
2. **Inspect**: Open the rendered `.png` using `read_file` to visually verify:
   - Zero clipped titles, axis labels, footnotes, or margins (`bbox_inches="tight"`).
   - Zero overlapping text, annotations, or legend collisions.
   - Crisp legibility at standard Word page size.
3. **Iterate**: Fix any visual flaw in code and re-inspect before presenting the figure.
4. **Deliver for Word (`.docx`)**:
   - Provide the file path(s) (`.png` + `.svg`) and reproducible script path.
   - Include a self-contained **Figure Caption** formatted for Word (bold figure number + title, key findings/encoding explanation, error bar definition, sample size, abbreviations).
   - If requested, embed the figure and caption directly into a `.docx` document via `python-docx`.
