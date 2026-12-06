#!/usr/bin/env python3
"""Portable zero-dependency Python + FFmpeg toolkit for Floor 2 short-form video workflows."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path


def estimate_speaking_time(text: str, wpm: int = 145) -> dict:
    clean = re.sub(r"\[[^\]]+\]", " ", text)
    words = re.findall(r"\b[\w'-]+\b", clean)
    word_count = len(words)
    seconds = round((word_count / max(80, wpm)) * 60.0, 1)
    return {
        "words": word_count,
        "wpm": wpm,
        "estimated_seconds": seconds,
        "target_fit_60s": seconds <= 60.0,
        "note": "Estimated speaking time only; verify against the actual recorded audio.",
    }


def _require_ffmpeg() -> str:
    ff = shutil.which("ffmpeg")
    if not ff:
        raise RuntimeError("ffmpeg not found on PATH; install ffmpeg to run media commands.")
    return ff


def run_ffmpeg(args: list, dry_run: bool = False) -> int:
    ff = _require_ffmpeg()
    cmd = [ff, "-y"] + args
    if dry_run:
        print("DRY RUN:", " ".join(cmd))
        return 0
    res = subprocess.run(cmd)
    return res.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description="Brummie Lab Video & Reels FFmpeg toolkit")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_est = sub.add_parser("estimate-time", help="Estimate spoken duration of a script at ~145 WPM")
    p_est.add_argument("script_file")
    p_est.add_argument("--wpm", type=int, default=145)

    p_norm = sub.add_parser("normalise", help="Normalise loudness to -14 LUFS for social platforms")
    p_norm.add_argument("input_mp4")
    p_norm.add_argument("output_mp4")
    p_norm.add_argument("--dry-run", action="store_true")

    p_crop = sub.add_parser("vertical-crop", help="Centre-crop and scale video to 1080x1920 30fps MP4")
    p_crop.add_argument("input_mp4")
    p_crop.add_argument("output_mp4")
    p_crop.add_argument("--dry-run", action="store_true")

    p_sub = sub.add_parser("burn-srt", help="Burn accessible captions from an .srt file within safe zone")
    p_sub.add_argument("input_mp4")
    p_sub.add_argument("srt_file")
    p_sub.add_argument("output_mp4")
    p_sub.add_argument("--dry-run", action="store_true")

    p_thumb = sub.add_parser("thumbnail", help="Extract a representative PNG still frame")
    p_thumb.add_argument("input_mp4")
    p_thumb.add_argument("output_png")
    p_thumb.add_argument("--at", default="00:00:02")
    p_thumb.add_argument("--dry-run", action="store_true")

    args = parser.parse_args()

    if args.cmd == "estimate-time":
        txt = Path(args.script_file).read_text(encoding="utf-8")
        print(json.dumps(estimate_speaking_time(txt, args.wpm), indent=2))
        return 0

    if args.cmd == "normalise":
        return run_ffmpeg(
            [
                "-i", args.input_mp4,
                "-c:v", "copy",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                "-c:a", "aac", "-b:a", "192k",
                args.output_mp4,
            ],
            dry_run=args.dry_run,
        )

    if args.cmd == "vertical-crop":
        vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p"
        return run_ffmpeg(
            [
                "-i", args.input_mp4,
                "-vf", vf,
                "-c:v", "libx264", "-crf", "20", "-preset", "medium",
                "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart",
                args.output_mp4,
            ],
            dry_run=args.dry_run,
        )

    if args.cmd == "burn-srt":
        srt_escaped = str(Path(args.srt_file).resolve()).replace(":", "\\:")
        style = "FontName=Arial,FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=2,MarginV=95"
        return run_ffmpeg(
            [
                "-i", args.input_mp4,
                "-vf", f"subtitles='{srt_escaped}':force_style='{style}'",
                "-c:v", "libx264", "-crf", "20", "-c:a", "copy",
                args.output_mp4,
            ],
            dry_run=args.dry_run,
        )

    if args.cmd == "thumbnail":
        return run_ffmpeg(
            ["-ss", args.at, "-i", args.input_mp4, "-vframes", "1", args.output_png],
            dry_run=args.dry_run,
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
