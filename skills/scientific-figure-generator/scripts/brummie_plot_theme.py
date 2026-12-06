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


# =============================================================================
# Floor 2 (Comms Studio) Fixed-Pixel Export Profiles (Brevo, Carousel, Reels)
# =============================================================================

OKABE_ITO_DARK = [
    "#56B4E9",  # High-luminance sky blue (WCAG >= 4.5:1 on dark video)
    "#E69F00",  # Amber orange
    "#009E73",  # Bluish green
    "#F0E442",  # Yellow
    "#CC79A7",  # Reddish purple
]

COMMS_PROFILES = {
    "email_600": {
        "width_px": 1200,
        "height_px": 750,
        "display_width_px": 600,
        "dpi": 200,
        "facecolor": "#FFFFFF",
        "text_color": "#0F172A",
        "base_font": 12.0,
        "formats": ("png",),  # Never raw SVG or transparent PNG inside Brevo email
        "margins": {"left": 0.12, "right": 0.95, "top": 0.88, "bottom": 0.16},
    },
    "carousel_4x5": {
        "width_px": 1080,
        "height_px": 1350,
        "display_width_px": 1080,
        "dpi": 150,
        "facecolor": "#FFFFFF",
        "text_color": "#0F172A",
        "base_font": 17.0,
        "formats": ("png",),
        "margins": {"left": 0.14, "right": 0.93, "top": 0.86, "bottom": 0.14},
    },
    "reel_9x16_dark": {
        "width_px": 1080,
        "height_px": 1920,
        "display_width_px": 1080,
        "dpi": 150,
        "facecolor": "#0B1928",
        "text_color": "#F8FAFC",
        "base_font": 18.0,
        "formats": ("png", "svg"),
        # Instagram/TikTok UI-chrome safe zone: top 250px, bottom 420px, right 160px, left 64px
        "safe_zone_px": {"top": 250, "bottom": 420, "right": 160, "left": 64},
        "margins": {"left": 0.12, "right": 0.84, "top": 0.86, "bottom": 0.24},
    },
    "reel_9x16_transparent": {
        "width_px": 1080,
        "height_px": 1920,
        "display_width_px": 1080,
        "dpi": 150,
        "facecolor": "none",
        "text_color": "#F8FAFC",
        "base_font": 18.0,
        "formats": ("png", "svg"),
        "safe_zone_px": {"top": 250, "bottom": 420, "right": 160, "left": 64},
        "margins": {"left": 0.12, "right": 0.84, "top": 0.86, "bottom": 0.24},
    },
}


def apply_comms_theme(profile: str = "email_600") -> dict:
    """Apply fixed-pixel Floor 2 Comms theme (retaining Okabe-Ito data encoding)."""
    if profile not in COMMS_PROFILES:
        raise ValueError(f"Unknown comms profile '{profile}'. Choose from: {sorted(COMMS_PROFILES)}")
    cfg = COMMS_PROFILES[profile]
    import matplotlib as mpl
    from cycler import cycler

    is_dark = profile.startswith("reel_9x16")
    palette = OKABE_ITO_DARK if is_dark else PALETTE
    face = "#0B1928" if cfg["facecolor"] == "none" else cfg["facecolor"]
    text_col = cfg["text_color"]
    grid_col = "#334155" if is_dark else "#CBD5E1"

    apply_brummie_theme(base_font_size=cfg["base_font"], dpi=cfg["dpi"])
    mpl.rcParams.update(
        {
            "figure.facecolor": face,
            "axes.facecolor": face,
            "text.color": text_col,
            "axes.labelcolor": text_col,
            "axes.edgecolor": text_col,
            "xtick.color": text_col,
            "ytick.color": text_col,
            "grid.color": grid_col,
            "lines.linewidth": 2.2,
            "axes.linewidth": 1.2,
            "axes.prop_cycle": cycler(color=palette),
            "svg.fonttype": "path",  # Lock typography for Remotion/web overlays
        }
    )
    return cfg


def create_comms_figure(profile: str = "email_600"):
    """Create a locked-pixel matplotlib Figure & Axes sized for a Comms profile."""
    import matplotlib.pyplot as plt

    cfg = apply_comms_theme(profile)
    w_in = cfg["width_px"] / cfg["dpi"]
    h_in = cfg["height_px"] / cfg["dpi"]
    fig, ax = plt.subplots(figsize=(w_in, h_in), dpi=cfg["dpi"])
    m = cfg["margins"]
    fig.subplots_adjust(left=m["left"], right=m["right"], top=m["top"], bottom=m["bottom"])
    return fig, ax, cfg


def save_comms_figure(fig, output_stem: str | Path, profile: str = "email_600") -> Tuple[Path, ...]:
    """Save a fixed-pixel Comms figure without bbox_inches='tight' so social dimensions stay locked."""
    if profile not in COMMS_PROFILES:
        raise ValueError(f"Unknown comms profile '{profile}'")
    cfg = COMMS_PROFILES[profile]
    stem = Path(output_stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    transparent = cfg["facecolor"] == "none"
    saved = []
    for fmt in cfg["formats"]:
        target = stem.with_suffix(f".{fmt}")
        fig.savefig(
            target,
            dpi=cfg["dpi"],
            transparent=transparent,
            facecolor="none" if transparent else cfg["facecolor"],
        )
        saved.append(target)
    return tuple(saved)

