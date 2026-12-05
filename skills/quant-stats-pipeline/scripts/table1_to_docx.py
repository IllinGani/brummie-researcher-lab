#!/usr/bin/env python3
"""Zero-dependency Publication Table 1 Builder (Markdown + Word .docx) for Brummie Researcher Lab.

Computes journal-ready Table 1 baseline characteristics from any CSV file using Python stdlib only:
  - Continuous variables: mean (SD) or median (IQR) for --skewed variables
  - Categorical variables: n (%) per level
  - Explicit missingness n (%) per variable
  - Standardised Mean Difference (SMD) for two-group comparisons
  - Approximate two-sided p-values (Welch normal approximation for continuous, Pearson chi-square for categorical)
  - Direct export to three-line academic Word (.docx) via md_to_academic_docx.py
"""

from __future__ import annotations

import argparse
import csv
import math
import statistics
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

PLUGIN_ROOT = Path(__file__).resolve().parent.parent.parent.parent
DOCX_SCRIPTS = PLUGIN_ROOT / "skills" / "word-manuscript-prep" / "scripts"
if str(DOCX_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(DOCX_SCRIPTS))


def _to_float(val: Any) -> Optional[float]:
    if val is None:
        return None
    s = str(val).strip()
    if not s or s.lower() in ("na", "nan", "null", "none", "."):
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def _percentile(xs: List[float], p: float) -> float:
    s = sorted(xs)
    if len(s) == 1:
        return s[0]
    k = (len(s) - 1) * (p / 100.0)
    f, c = math.floor(k), math.ceil(k)
    return s[f] if f == c else s[f] + (s[c] - s[f]) * (k - f)


def _norm_sf_two_sided(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2.0))


def _chi2_sf(x: float, df: int) -> float:
    """Upper-tail chi-square p-value via Wilson-Hilferty normal approximation (exact for df=1)."""
    if x <= 0 or df <= 0:
        return 1.0
    if df == 1:
        return math.erfc(math.sqrt(x / 2.0))
    if df == 2:
        return math.exp(-x / 2.0)
    z = ((x / df) ** (1.0 / 3.0) - (1.0 - 2.0 / (9.0 * df))) / math.sqrt(2.0 / (9.0 * df))
    return 0.5 * math.erfc(z / math.sqrt(2.0))


def _fmt_p(p: Optional[float]) -> str:
    if p is None or not math.isfinite(p):
        return ""
    if p < 0.001:
        return "<0.001"
    return f"{p:.3f}"


def _welch_p(g1: List[float], g2: List[float]) -> Optional[float]:
    if len(g1) < 2 or len(g2) < 2:
        return None
    v1 = statistics.variance(g1)
    v2 = statistics.variance(g2)
    se = math.sqrt(v1 / len(g1) + v2 / len(g2))
    if se <= 0:
        return 1.0
    t = (statistics.mean(g1) - statistics.mean(g2)) / se
    return _norm_sf_two_sided(t)


def _cont_smd(g1: List[float], g2: List[float]) -> Optional[float]:
    if len(g1) < 2 or len(g2) < 2:
        return None
    v1 = statistics.variance(g1)
    v2 = statistics.variance(g2)
    pooled = math.sqrt((v1 + v2) / 2.0)
    if pooled <= 0:
        return 0.0
    return abs(statistics.mean(g1) - statistics.mean(g2)) / pooled


def _cat_smd_two_group(counts1: Dict[str, int], n1: int, counts2: Dict[str, int], n2: int, levels: List[str]) -> Optional[float]:
    """Max absolute binary-level SMD across levels (standard diagnostic bound)."""
    if n1 == 0 or n2 == 0:
        return None
    best = 0.0
    for lv in levels:
        p1 = counts1.get(lv, 0) / n1
        p2 = counts2.get(lv, 0) / n2
        denom = math.sqrt((p1 * (1.0 - p1) + p2 * (1.0 - p2)) / 2.0)
        if denom > 0:
            best = max(best, abs(p1 - p2) / denom)
    return best


def _chi2_p(table: List[List[int]]) -> Optional[float]:
    r_sums = [sum(row) for row in table]
    c_sums = [sum(table[r][c] for r in range(len(table))) for c in range(len(table[0]))]
    total = sum(r_sums)
    if total == 0:
        return None
    # Drop zero-sum rows/cols
    active_r = [i for i, s in enumerate(r_sums) if s > 0]
    active_c = [j for j, s in enumerate(c_sums) if s > 0]
    if len(active_r) < 2 or len(active_c) < 2:
        return None
    chi2 = 0.0
    for i in active_r:
        for j in active_c:
            exp = r_sums[i] * c_sums[j] / total
            if exp > 0:
                chi2 += ((table[i][j] - exp) ** 2) / exp
    df = (len(active_r) - 1) * (len(active_c) - 1)
    return _chi2_sf(chi2, df)


def build_table1_markdown(
    rows: List[Dict[str, str]],
    continuous: List[str],
    categorical: List[str],
    skewed: Optional[List[str]] = None,
    group_col: Optional[str] = None,
    title: str = "Table 1. Baseline Characteristics of Study Cohort",
) -> str:
    skewed_set = {s.strip() for s in (skewed or []) if s.strip()}
    groups: List[Tuple[str, List[Dict[str, str]]]] = [("Overall", rows)]
    group_names: List[str] = []

    if group_col:
        by_g: Dict[str, List[Dict[str, str]]] = {}
        for r in rows:
            gv = (r.get(group_col) or "").strip()
            if gv:
                by_g.setdefault(gv, []).append(r)
        for gname in sorted(by_g.keys()):
            groups.append((gname, by_g[gname]))
            group_names.append(gname)

    two_group = len(group_names) == 2
    headers = ["Characteristic"] + [f"{g} (n={len(gr)})" for g, gr in groups] + ["Missing n (%)"]
    if two_group:
        headers.extend(["SMD", "p-value"])
    elif len(group_names) > 2:
        headers.append("p-value")

    aligns = [":---"] + ["---:"] * (len(headers) - 1)
    md = [
        f"# {title}",
        "",
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(aligns) + " |",
    ]

    total_n = len(rows)

    for col in continuous:
        is_skew = col in skewed_set
        label = f"{col}, median (IQR)" if is_skew else f"{col}, mean (SD)"
        cells = [label]
        grp_vals: List[List[float]] = []
        for idx, (_g, gr) in enumerate(groups):
            vals = [v for r in gr for v in [_to_float(r.get(col))] if v is not None]
            if idx > 0:
                grp_vals.append(vals)
            if not vals:
                cells.append("—".replace("—", "NA"))
            elif is_skew:
                q1, med, q3 = _percentile(vals, 25), _percentile(vals, 50), _percentile(vals, 75)
                cells.append(f"{med:.1f} ({q1:.1f}, {q3:.1f})")
            else:
                sd = statistics.stdev(vals) if len(vals) > 1 else 0.0
                cells.append(f"{statistics.mean(vals):.1f} ({sd:.1f})")

        miss = sum(1 for r in rows if _to_float(r.get(col)) is None)
        cells.append(f"{miss} ({(100.0 * miss / total_n) if total_n else 0.0:.1f}%)")
        if two_group:
            smd = _cont_smd(grp_vals[0], grp_vals[1])
            pval = _welch_p(grp_vals[0], grp_vals[1])
            cells.append(f"{smd:.3f}" if smd is not None else "")
            cells.append(_fmt_p(pval))
        elif len(group_names) > 2:
            cells.append("")
        md.append("| " + " | ".join(cells) + " |")

    for col in categorical:
        levels = sorted({(r.get(col) or "").strip() for r in rows if (r.get(col) or "").strip()})
        miss = sum(1 for r in rows if not (r.get(col) or "").strip())
        # Compute chi2 and SMD across groups
        counts_per_g: List[Dict[str, int]] = []
        n_per_g: List[int] = []
        for _g, gr in groups[1:]:
            cdict: Dict[str, int] = {}
            valid_n = 0
            for r in gr:
                v = (r.get(col) or "").strip()
                if v:
                    cdict[v] = cdict.get(v, 0) + 1
                    valid_n += 1
            counts_per_g.append(cdict)
            n_per_g.append(valid_n)

        pval = None
        smd = None
        if len(group_names) >= 2 and levels:
            contingency = [[cdict.get(lv, 0) for cdict in counts_per_g] for lv in levels]
            pval = _chi2_p(contingency)
        if two_group and levels:
            smd = _cat_smd_two_group(counts_per_g[0], n_per_g[0], counts_per_g[1], n_per_g[1], levels)

        header_row = [f"{col}, n (%)"] + [""] * len(groups) + [f"{miss} ({(100.0 * miss / total_n) if total_n else 0.0:.1f}%)"]
        if two_group:
            header_row.extend([f"{smd:.3f}" if smd is not None else "", _fmt_p(pval)])
        elif len(group_names) > 2:
            header_row.append(_fmt_p(pval))
        md.append("| " + " | ".join(header_row) + " |")

        for lv in levels:
            lv_cells = [f"  {lv}"]
            for _g, gr in groups:
                valid = [r for r in gr if (r.get(col) or "").strip()]
                cnt = sum(1 for r in valid if (r.get(col) or "").strip() == lv)
                pct = (100.0 * cnt / len(valid)) if valid else 0.0
                lv_cells.append(f"{cnt} ({pct:.1f}%)")
            lv_cells.append("")
            if two_group:
                lv_cells.extend(["", ""])
            elif len(group_names) > 2:
                lv_cells.append("")
            md.append("| " + " | ".join(lv_cells) + " |")

    md.extend(
        [
            "",
            "*Note: Continuous variables reported as mean (SD) or median (IQR); categorical variables reported as n (%) of non-missing responses. SMD denotes absolute standardised mean difference (threshold <0.10 indicates good covariate balance).*",
            "",
        ]
    )
    return "\n".join(md)


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description="Build publication Table 1 (Markdown + Word .docx) from CSV.")
    p.add_argument("input_csv", help="Path to CSV dataset")
    p.add_argument("--output-md", required=True, help="Output Markdown table path")
    p.add_argument("--output-docx", help="Optional output Word (.docx) path")
    p.add_argument("--group-col", default=None, help="Optional stratification column (e.g. exposure or arm)")
    p.add_argument("--continuous", default="", help="Comma-separated continuous column names")
    p.add_argument("--skewed", default="", help="Subset of continuous columns to report as median (IQR)")
    p.add_argument("--categorical", default="", help="Comma-separated categorical column names")
    p.add_argument("--title", default="Table 1. Baseline Characteristics of Study Cohort")
    args = p.parse_args(argv)

    in_path = Path(args.input_csv).expanduser().resolve()
    with in_path.open("r", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))

    cont = [c.strip() for c in args.continuous.split(",") if c.strip()]
    skew = [c.strip() for c in args.skewed.split(",") if c.strip()]
    cat = [c.strip() for c in args.categorical.split(",") if c.strip()]

    md_text = build_table1_markdown(rows, cont, cat, skewed=skew, group_col=args.group_col, title=args.title)
    out_md = Path(args.output_md).expanduser().resolve()
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(md_text, encoding="utf-8")
    print(f"Wrote Table 1 Markdown: {out_md} (N={len(rows)})")

    if args.output_docx:
        import md_to_academic_docx as docx_mod  # type: ignore[import-not-found]

        out_docx = Path(args.output_docx).expanduser().resolve()
        sz, _ = docx_mod.build_docx(md_text, out_docx, preset="manuscript", subtitle="Brummie Researcher Lab | Publication Table 1")
        print(f"Wrote Table 1 Word (.docx): {out_docx} ({sz} bytes)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
