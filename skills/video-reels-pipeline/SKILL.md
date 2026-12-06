---
name: video-reels-pipeline
description: Short-form Reels/Shorts scripting (ig-reel/hookscore/beats), 4-stage human-gated reel-machine editing with consent checks, Remotion motion graphics with licence validation, and portable FFmpeg video helpers for Floor 2 (Comms Studio).
---

# Video & Reels Production Pipeline SOP

Use this skill whenever `video-reels-producer` scripts, scores, edits, or renders short-form videos (Reels, TikTok, YouTube Shorts) or educational motion graphics.

## 1. Stage 0: Tool Discovery, Consent & Licensing Gate

1. Run `python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/comms-brand-studio/scripts/tool_adapter.py --brand <slug>` to see whether `ig-reel`, `reel-machine`, Remotion, and `ffmpeg` are available locally.
2. Confirm `consent_verified: true` (signed UK GDPR likeness/release consent) before editing any footage of speakers, interviewees, or lived-experience contributors. Never use identifiable learner or under-18 footage without explicit guardian consent (`no_learner_pii`).
3. Before any commercial Remotion render, run `brand_kit.py validate <slug> --require-remotion-licence`. If unconfirmed, fall back cleanly to `scripts/video_edit_toolkit.py` (FFmpeg) + `scientific-figure-designer` static/SVG overlays.

## 2. Stage 1: Hooks, Scripts & Pre-Production QA Gate

- Draft 3 distinct hooks, a spoken script (~145 WPM target), timed on-screen text, and a beat sheet (invoking local `ig-reel`, `hookscore.py`, and `beats.py` when present).
- **Mandatory Anti-Goodhart Gate**: Send the hooks and spoken script to `fact-language-checker` BEFORE cutting footage or creating Remotion compositions. A `BLOCK` on causal inflation, orphan numbers, safeguarding, or *Words Matter* Principle 5 always overrides `hookscore.py >= 80`.

## 3. Stage 2: Motion Graphics & Safe Zones (`1080 x 1920`, 30fps)

- Keep every title, chart axis, caption, and source line inside the vertical mobile UI-chrome safe zone:
  - Top margin: `250 px`
  - Bottom margin: `420 px`
  - Right margin: `160 px` (like/comment/share rail)
  - Left margin: `64 px`
- Request dark-canvas Okabe-Ito charts (`reel_9x16_dark` or `reel_9x16_transparent`) from `scientific-figure-designer`.

## 4. Stage 3: 4-Stage `reel-machine` Human Approval Gates

Always pass the brand's isolated `REEL_MACHINE_HOME` and stop at each gate:
1. **First cut**: pacing check -> stop for human approval.
2. **Animated hook**: visual hook check -> stop for human approval.
3. **Storyboard**: graphics, B-roll, sound, captions, and `fact-language-checker` visual-stigma audit -> stop for human approval.
4. **Final render**: export `1080 x 1920`, 30fps MP4 to `04_approved_renders/` and verify audio, `.srt` captions, and sync. Never publish automatically.

## 5. Portable FFmpeg Toolkit (`scripts/video_edit_toolkit.py`)

```bash
python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/video-reels-pipeline/scripts/video_edit_toolkit.py estimate-time script.txt
python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/video-reels-pipeline/scripts/video_edit_toolkit.py normalise input.mp4 output_norm.mp4
python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/video-reels-pipeline/scripts/video_edit_toolkit.py vertical-crop input.mp4 output_9x16.mp4
python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/video-reels-pipeline/scripts/video_edit_toolkit.py thumbnail input.mp4 thumb.png --at 00:00:02
```
