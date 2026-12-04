#!/usr/bin/env python3
"""Reusable publication-grade matplotlib theme and helpers for Brummie Researcher Lab.

Provides Okabe-Ito colourblind-safe palettes, journal/Word physical widths,
clean spine/grid defaults, dual PNG (300/600 DPI) + vector SVG export, and
quick plot helpers for DiD event studies and PSM Love covariate-balance plots.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Optional, Sequence, Tuple

# Okabe-Ito colourblind-safe palette (default for all data encodings)
OKABE_ITO = {
    "blue": "#0072B2",
    "vermilion": "#D55E00",
    "green": "#009E73",
    "purple": "#CC79A7",
    "orange": "#E69F00",
    "sky": "#56B4E9",
    "charcoal": "#222222",
    "grey": "#7F7F7F",
}

PALETTE = [
    OKABE_ITO["blue"],
    OKABE_ITO["vermilion"],
    OKABE_ITO["green"],
    OKABE_ITO["purple"],
    OKABE_ITO["orange"],
    OKABE_ITO["sky"],
]

# Brummie Researcher Lab house accents (matches plugin logo)
BRAND = {
    "navy": "#12344D",
    "teal": "#14B8A6",
    "sky": "#38BDF8",
    "amber": "#FBBF24",
    "slate": "#475569",
    "light_bg": "#F8FAFC",
}

# Standard physical widths in inches for journal and Microsoft Word (.docx)
WIDTH_SINGLE = 3.35   # ~85 mm single-column journal figure
WIDTH_DOUBLE = 6.50   # ~165 mm full-width Word / double-column journal figure


def apply_brummie_theme(base_font_size: float = 9.0, dpi: int = 300) -> None:
    """Apply clean publication-grade matplotlib rcParams."""
    import matplotlib as mpl
    from cycler import cycler

    mpl.rcParams.update(
        {
            "figure.dpi": dpi,
            "savefig.dpi": dpi,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.edgecolor": "#334155",
            "axes.linewidth": 0.8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "axes.grid.axis": "y",
            "grid.color": "#CBD5E1",
            "grid.linestyle": "--",
            "grid.linewidth": 0.6,
            "grid.alpha": 0.45,
            "axes.axisbelow": True,
            "axes.prop_cycle": cycler(color=PALETTE),
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
            "font.size": base_font_size,
            "axes.titlesize": base_font_size + 1.0,
            "axes.titleweight": "bold",
            "axes.labelsize": base_font_size,
            "xtick.labelsize": base_font_size - 0.5,
            "ytick.labelsize": base_font_size - 0.5,
            "legend.fontsize": base_font_size - 0.5,
            "legend.frameon": False,
            "svg.fonttype": "none",  # Keep vector text editable in Illustrator/Inkscape
        }
    )


def add_panel_label(ax, letter: str, x: float = -0.12, y: float = 1.06) -> None:
    """Add a bold uppercase journal panel label (e.g. A, B, C) to an Axes."""
    ax.text(
        x,
        y,
        letter,
        transform=ax.transAxes,
        fontsize=11.5,
        fontweight="bold",
        va="top",
        ha="left",
        color=BRAND["navy"],
    )


def save_publication_figure(
    fig,
    output_stem: str | Path,
    dpi: int = 300,
    formats: Iterable[str] = ("png", "svg"),
) -> Tuple[Path, ...]:
    """Save a matplotlib figure as both high-DPI raster PNG and editable vector SVG."""
    stem = Path(output_stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    saved = []
    for fmt in formats:
        target = stem.with_suffix(f".{fmt.lstrip('.')}")
        fig.savefig(target, dpi=dpi, bbox_inches="tight", facecolor="white")
        saved.append(target)
    return tuple(saved)


def plot_event_study(
    ax,
    event_times: Sequence[float],
    estimates: Sequence[float],
    ci_low: Sequence[float],
    ci_high: Sequence[float],
    ref_time: float = -1,
    ylabel: str = "Estimated Effect (95% CI)",
    xlabel: str = "Time Relative to Policy Implementation",
    title: Optional[str] = None,
) -> None:
    """Draw a clean publication-grade Difference-in-Differences event-study plot."""
    yerr_low = [est - lo for est, lo in zip(estimates, ci_low)]
    yerr_high = [hi - est for est, hi in zip(estimates, ci_high)]

    ax.axhline(0, color=OKABE_ITO["charcoal"], linewidth=0.9, linestyle="-", zorder=1)
    ax.axvline(ref_time + 0.5, color=OKABE_ITO["vermilion"], linewidth=1.0, linestyle="--", zorder=1)

    ax.errorbar(
        event_times,
        estimates,
        yerr=[yerr_low, yerr_high],
        fmt="o",
        color=OKABE_ITO["blue"],
        ecolor=OKABE_ITO["blue"],
        elinewidth=1.2,
        capsize=3,
        markersize=5,
        zorder=3,
    )
    ax.scatter([ref_time], [0.0], color="white", edgecolor=OKABE_ITO["blue"], s=34, linewidth=1.4, zorder=4)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title, pad=8)


def plot_love_balance(
    ax,
    covariates: Sequence[str],
    smd_unmatched: Sequence[float],
    smd_matched: Sequence[float],
    threshold: float = 0.1,
    title: Optional[str] = "Covariate Balance (Love Plot)",
) -> None:
    """Draw a sorted PSM covariate-balance Love plot with a 0.1 |SMD| threshold."""
    order = sorted(range(len(covariates)), key=lambda i: abs(smd_unmatched[i]))
    names = [covariates[i] for i in order]
    u_vals = [abs(smd_unmatched[i]) for i in order]
    m_vals = [abs(smd_matched[i]) for i in order]
    y = list(range(len(names)))

    ax.axvline(threshold, color=OKABE_ITO["vermilion"], linestyle="--", linewidth=1.0, label=f"|SMD| = {threshold}")
    ax.scatter(u_vals, y, color=OKABE_ITO["grey"], marker="o", s=34, label="Unmatched", zorder=3)
    ax.scatter(m_vals, y, color=OKABE_ITO["green"], marker="s", s=36, label="Matched", zorder=4)
    ax.set_yticks(y)
    ax.set_yticklabels(names)
    ax.set_xlabel("Absolute Standardised Mean Difference (|SMD|)")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.grid(axis="y", visible=False)
    if title:
        ax.set_title(title, pad=8)
    ax.legend(loc="lower right")
