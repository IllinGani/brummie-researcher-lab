#!/usr/bin/env python3
"""Zero-dependency Online Survey Security & Quality Assurance Audit for Brummie Researcher Lab.

Automates the lab's online survey data-integrity pipeline on any CSV survey export:
  1. Quality cascade: Total -> Automated checks (reCAPTCHA >= threshold, non-duplicate, completed)
     -> Consent & eligibility included sample
  2. Empirical completion-time calibration: 5th percentile of duration among a trusted partner
     cohort (or an explicit --threshold-sec override)
  3. Channel-stratified speeding table: n, sub-threshold n (%), median minutes, relative risk vs trusted cohort
  4. Optional subgroup quota-gap table (--quotas JSON string or file)
  5. Optional paired sensitivity analysis (--outcome-col) comparing primary estimates with vs without flagged records
  6. Exports Markdown summary + optional formatted Word (.docx) via md_to_academic_docx.py
"""

from __future__ import annotations

import argparse
import csv
import json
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
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def _is_truthy(val: Any) -> bool:
    s = str(val or "").strip().lower()
    return s in ("1", "true", "yes", "y", "complete", "completed", "finished", "eligible", "consented")


def _is_empty_or_false(val: Any) -> bool:
    s = str(val or "").strip().lower()
    return s in ("", "0", "false", "no", "n", "none", "na", "nan")


def percentile(values: List[float], p: float) -> float:
    """Linear-interpolated percentile (0..100) matching numpy/R type 7."""
    if not values:
        return float("nan")
    xs = sorted(values)
    if len(xs) == 1:
        return xs[0]
    k = (len(xs) - 1) * (p / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return xs[int(k)]
    return xs[f] + (xs[c] - xs[f]) * (k - f)


def run_survey_qa(
    rows: List[Dict[str, str]],
    recaptcha_col: str = "Q_RecaptchaScore",
    recaptcha_min: float = 0.5,
    dup_col: str = "Q_DuplicateRespondent",
    complete_col: str = "Finished",
    eligible_col: str = "Eligible",
    duration_col: str = "Duration_sec",
    channel_col: str = "Channel",
    trusted_channel: str = "Gamban",
    threshold_sec: Optional[float] = None,
    outcome_col: Optional[str] = None,
    quotas: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    total = len(rows)
    passed_quality: List[Dict[str, str]] = []
    included: List[Dict[str, str]] = []

    for r in rows:
        score = _to_float(r.get(recaptcha_col)) if recaptcha_col in r else 1.0
        ok_recap = (score is not None) and (score >= recaptcha_min)
        ok_dup = _is_empty_or_false(r.get(dup_col)) if dup_col in r else True
        ok_comp = _is_truthy(r.get(complete_col)) if complete_col in r else True

        if ok_recap and ok_dup and ok_comp:
            passed_quality.append(r)
            ok_elig = _is_truthy(r.get(eligible_col)) if eligible_col in r else True
            if ok_elig:
                included.append(r)

    # Calibrate completion-time threshold from trusted channel 5th percentile if not supplied
    trusted_durs = [
        d for r in included
        if (r.get(channel_col) or "").strip().lower() == trusted_channel.strip().lower()
        for d in [_to_float(r.get(duration_col))]
        if d is not None
    ]
    if threshold_sec is not None:
        bench = float(threshold_sec)
        bench_source = f"pre-specified threshold ({bench:.1f} s)"
    elif trusted_durs:
        bench = round(percentile(trusted_durs, 5.0), 1)
        bench_source = f"5th percentile among {len(trusted_durs)} {trusted_channel} respondents ({bench:.1f} s)"
    else:
        all_durs = [d for r in included for d in [_to_float(r.get(duration_col))] if d is not None]
        bench = round(percentile(all_durs, 5.0), 1) if all_durs else 0.0
        bench_source = f"5th percentile of all included respondents ({bench:.1f} s)"

    # Channel breakdown
    by_channel: Dict[str, List[Dict[str, str]]] = {}
    for r in included:
        ch = (r.get(channel_col) or "Unrecorded").strip() or "Unrecorded"
        by_channel.setdefault(ch, []).append(r)

    trusted_rate = None
    channel_rows: List[Dict[str, Any]] = []
    for ch, grp in sorted(by_channel.items(), key=lambda kv: (kv[0].lower() != trusted_channel.lower(), kv[0])):
        durs = [d for r in grp for d in [_to_float(r.get(duration_col))] if d is not None]
        below = sum(1 for d in durs if d < bench)
        n_grp = len(grp)
        pct = (100.0 * below / n_grp) if n_grp else 0.0
        med_min = (statistics.median(durs) / 60.0) if durs else 0.0
        if ch.lower() == trusted_channel.lower():
            trusted_rate = pct
        channel_rows.append(
            {
                "channel": ch,
                "n": n_grp,
                "below_n": below,
                "below_pct": round(pct, 2),
                "at_above_n": n_grp - below,
                "median_min": round(med_min, 2),
            }
        )

    for cr in channel_rows:
        if trusted_rate and trusted_rate > 0:
            cr["rr_vs_trusted"] = round(cr["below_pct"] / trusted_rate, 2)
        else:
            cr["rr_vs_trusted"] = None

    total_below = sum(cr["below_n"] for cr in channel_rows)
    total_pct = round((100.0 * total_below / len(included)) if included else 0.0, 2)

    # Optional paired sensitivity analysis on --outcome-col
    sensitivity: Optional[Dict[str, Any]] = None
    if outcome_col:
        full_vals = [v for r in included for v in [_to_float(r.get(outcome_col))] if v is not None]
        clean_vals = [
            v
            for r in included
            if (_to_float(r.get(duration_col)) or 0.0) >= bench
            for v in [_to_float(r.get(outcome_col))]
            if v is not None
        ]
        if full_vals and clean_vals:
            m_full = statistics.mean(full_vals)
            sd_full = statistics.stdev(full_vals) if len(full_vals) > 1 else 0.0
            m_clean = statistics.mean(clean_vals)
            sd_clean = statistics.stdev(clean_vals) if len(clean_vals) > 1 else 0.0
            sensitivity = {
                "outcome": outcome_col,
                "full_n": len(full_vals),
                "full_mean": round(m_full, 4),
                "full_sd": round(sd_full, 4),
                "clean_n": len(clean_vals),
                "clean_mean": round(m_clean, 4),
                "clean_sd": round(sd_clean, 4),
                "diff": round(m_clean - m_full, 4),
            }

    # Optional quota gap check: quotas format {"Column=Value": target_n, ...}
    quota_rows: List[Dict[str, Any]] = []
    if quotas:
        for spec, target_n in quotas.items():
            if "=" in spec:
                col, val = spec.split("=", 1)
                obs = sum(1 for r in included if (r.get(col.strip()) or "").strip().lower() == val.strip().lower())
            else:
                obs = sum(1 for r in included if _is_truthy(r.get(spec.strip())))
            tgt = int(target_n)
            gap = max(0, tgt - obs)
            quota_rows.append(
                {
                    "group": spec,
                    "observed_n": obs,
                    "observed_pct": round((100.0 * obs / len(included)) if included else 0.0, 2),
                    "target_n": tgt,
                    "remaining_n": gap,
                }
            )

    return {
        "total": total,
        "passed_quality_n": len(passed_quality),
        "passed_quality_pct": round((100.0 * len(passed_quality) / total) if total else 0.0, 2),
        "failed_quality_n": total - len(passed_quality),
        "failed_eligibility_n": len(passed_quality) - len(included),
        "included_n": len(included),
        "included_pct": round((100.0 * len(included) / total) if total else 0.0, 2),
        "benchmark_sec": bench,
        "benchmark_source": bench_source,
        "channels": channel_rows,
        "total_below_n": total_below,
        "total_below_pct": total_pct,
        "sensitivity": sensitivity,
        "quotas": quota_rows,
    }


def render_markdown(res: Dict[str, Any], title: str) -> str:
    lines = [
        f"# {title}",
        "",
        "## Quality Cascade Summary",
        "",
        f"Across {res['total']} recorded responses, {res['passed_quality_n']} ({res['passed_quality_pct']:.2f}%) passed automated quality screening and {res['included_n']} ({res['included_pct']:.2f}%) met consent and eligibility criteria for preliminary analysis.",
        "",
        "| Stage | Responses | Share of Total |",
        "| :--- | ---: | ---: |",
        f"| All response records | {res['total']} | 100.00% |",
        f"| Passed automated quality checks | {res['passed_quality_n']} | {res['passed_quality_pct']:.2f}% |",
        f"| Failed >=1 quality check | {res['failed_quality_n']} | {100.0 - res['passed_quality_pct']:.2f}% |",
        f"| Passed quality, failed eligibility/consent | {res['failed_eligibility_n']} | {(100.0 * res['failed_eligibility_n'] / res['total']) if res['total'] else 0.0:.2f}% |",
        f"| Included in preliminary analysis | {res['included_n']} | {res['included_pct']:.2f}% |",
        "",
        "## Completion-Time Screen by Recruitment Channel",
        "",
        f"Completion times were benchmarked against {res['benchmark_source']}. Shorter completion times act as a review and sensitivity marker rather than proof of fraudulent participation.",
        "",
        "| Recruitment Channel | Included n | Below Threshold n (%) | At/Above n | Median (min) | Ratio vs Trusted |",
        "| :--- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for cr in res["channels"]:
        rr = f"{cr['rr_vs_trusted']:.2f}x" if cr["rr_vs_trusted"] is not None else "Ref"
        lines.append(
            f"| {cr['channel']} | {cr['n']} | {cr['below_n']} ({cr['below_pct']:.2f}%) | {cr['at_above_n']} | {cr['median_min']:.2f} | {rr} |"
        )
    lines.append(
        f"| All included responses | {res['included_n']} | {res['total_below_n']} ({res['total_below_pct']:.2f}%) | {res['included_n'] - res['total_below_n']} | | |"
    )

    if res.get("sensitivity"):
        s = res["sensitivity"]
        lines.extend(
            [
                "",
                "## Paired Sensitivity Check (With vs Without Speed-Flagged Records)",
                "",
                "| Sample | n | Mean (SD) | Difference (Clean minus Full) |",
                "| :--- | ---: | ---: | ---: |",
                f"| Full included sample ({s['outcome']}) | {s['full_n']} | {s['full_mean']:.3f} ({s['full_sd']:.3f}) | Ref |",
                f"| Excluding < {res['benchmark_sec']:.1f} s ({s['outcome']}) | {s['clean_n']} | {s['clean_mean']:.3f} ({s['clean_sd']:.3f}) | {s['diff']:+.3f} |",
            ]
        )

    if res.get("quotas"):
        lines.extend(
            [
                "",
                "## Subgroup Recruitment Quota Tracker",
                "",
                "| Target Subgroup | Observed n (%) | Minimum Target n | Remaining to Target |",
                "| :--- | ---: | ---: | ---: |",
            ]
        )
        for q in res["quotas"]:
            rem = "Target met" if q["remaining_n"] == 0 else str(q["remaining_n"])
            lines.append(
                f"| {q['group']} | {q['observed_n']} ({q['observed_pct']:.2f}%) | {q['target_n']} | {rem} |"
            )

    lines.append("")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description="Run online survey quality and completion-time audit.")
    p.add_argument("input_csv", help="Path to survey CSV file")
    p.add_argument("--output-md", required=True, help="Output Markdown report path")
    p.add_argument("--output-docx", help="Optional output Word (.docx) path")
    p.add_argument("--title", default="Online Survey Response Quality and Security Audit")
    p.add_argument("--recaptcha-col", default="Q_RecaptchaScore")
    p.add_argument("--recaptcha-min", type=float, default=0.5)
    p.add_argument("--dup-col", default="Q_DuplicateRespondent")
    p.add_argument("--complete-col", default="Finished")
    p.add_argument("--eligible-col", default="Eligible")
    p.add_argument("--duration-col", default="Duration_sec")
    p.add_argument("--channel-col", default="Channel")
    p.add_argument("--trusted-channel", default="Gamban")
    p.add_argument("--threshold-sec", type=float, default=None)
    p.add_argument("--outcome-col", default=None)
    p.add_argument("--quotas-json", default=None, help="JSON string or file path mapping 'Col=Val' to target n")
    args = p.parse_args(argv)

    in_path = Path(args.input_csv).expanduser().resolve()
    with in_path.open("r", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))

    quotas = None
    if args.quotas_json:
        qp = Path(args.quotas_json)
        quotas = json.loads(qp.read_text(encoding="utf-8")) if qp.is_file() else json.loads(args.quotas_json)

    res = run_survey_qa(
        rows,
        recaptcha_col=args.recaptcha_col,
        recaptcha_min=args.recaptcha_min,
        dup_col=args.dup_col,
        complete_col=args.complete_col,
        eligible_col=args.eligible_col,
        duration_col=args.duration_col,
        channel_col=args.channel_col,
        trusted_channel=args.trusted_channel,
        threshold_sec=args.threshold_sec,
        outcome_col=args.outcome_col,
        quotas=quotas,
    )

    md_text = render_markdown(res, args.title)
    out_md = Path(args.output_md).expanduser().resolve()
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(md_text, encoding="utf-8")
    print(f"Wrote survey QA report: {out_md} (included={res['included_n']}/{res['total']}, bench={res['benchmark_sec']}s)")

    if args.output_docx:
        import md_to_academic_docx as docx_mod  # type: ignore[import-not-found]

        out_docx = Path(args.output_docx).expanduser().resolve()
        sz, _ = docx_mod.build_docx(md_text, out_docx, preset="brief", subtitle="Brummie Researcher Lab | Survey QA Audit")
        print(f"Wrote Word report: {out_docx} ({sz} bytes)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
