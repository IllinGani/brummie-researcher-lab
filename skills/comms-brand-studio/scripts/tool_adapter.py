#!/usr/bin/env python3
"""Runtime discovery adapter for optional external creative tools (ig-*, reel-machine, Remotion, FFmpeg)."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, Optional

try:
    from brand_kit import load_brand  # type: ignore[import-not-found]
except Exception:
    load_brand = None  # type: ignore[assignment]


def _run_version(cmd: list) -> str:
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=4)
        out = (res.stdout or res.stderr or "").strip().splitlines()
        return out[0][:120] if out else ""
    except Exception:
        return ""


def discover_tools(brand_slug: Optional[str] = None) -> Dict[str, Any]:
    brand_ws: Dict[str, Any] = {}
    if brand_slug and load_brand is not None:
        try:
            data, _ = load_brand(brand_slug)
            brand_ws = data.get("tool_workspaces", {}) if isinstance(data, dict) else {}
        except Exception:
            brand_ws = {}

    ffmpeg_bin = shutil.which("ffmpeg")
    node_bin = shutil.which("node")
    npx_bin = shutil.which("npx")

    ig_dir_str = str(brand_ws.get("ig_skills_dir") or os.environ.get("IG_SKILLS_DIR", "")).strip()
    ig_dir = Path(ig_dir_str).expanduser() if ig_dir_str else None
    ig_skills = {}
    for sk in ("ig-reel", "ig-caption", "ig-carousel", "ig-human"):
        found = bool(ig_dir and (ig_dir / sk / "SKILL.md").is_file())
        ig_skills[sk] = found

    rm_home_str = str(brand_ws.get("reel_machine_home") or os.environ.get("REEL_MACHINE_HOME", "")).strip()
    rm_code = Path.home() / ".agents" / "skills" / "reel-machine" / "SKILL.md"
    rm_available = rm_code.is_file()

    remotion_dir_str = str(brand_ws.get("remotion_project") or os.environ.get("REMOTION_PROJECT", "")).strip()
    remotion_dir = Path(remotion_dir_str).expanduser() if remotion_dir_str else None
    remotion_pkg = bool(remotion_dir and (remotion_dir / "package.json").is_file())
    remotion_licensed = bool(brand_ws.get("remotion_licensed", False))

    return {
        "brand": brand_slug or "default",
        "ffmpeg": {
            "available": bool(ffmpeg_bin),
            "path": ffmpeg_bin or "",
            "version": _run_version([ffmpeg_bin, "-version"]) if ffmpeg_bin else "",
        },
        "node": {
            "available": bool(node_bin),
            "version": _run_version([node_bin, "--version"]) if node_bin else "",
            "npx_available": bool(npx_bin),
        },
        "instagram_skills": {
            "configured_dir_exists": bool(ig_dir and ig_dir.is_dir()),
            "skills": ig_skills,
            "fallback": "Use comms-brand-studio + video-reels-pipeline built-in hook & beat templates",
        },
        "reel_machine": {
            "skill_installed": rm_available,
            "workspace_configured": bool(rm_home_str),
            "fallback": "Use video_edit_toolkit.py (FFmpeg 9:16 crop, loudness norm, SRT burn-in)",
        },
        "remotion": {
            "project_configured": remotion_pkg,
            "commercial_licensed": remotion_licensed,
            "fallback": "Use scientific-figure-designer --comms reel_9x16 PNG/SVG overlays + FFmpeg",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect available local video/social tools and fallbacks")
    parser.add_argument("--brand", default=None, help="Optional Brand Kit slug")
    args = parser.parse_args()
    print(json.dumps(discover_tools(args.brand), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
