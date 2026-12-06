---
name: comms-brand-studio
description: Manage private local Brand Kits outside GitHub, detect external social/video tools cleanly, enforce commercial firewalls (strict-academic vs brand-accurate), and scaffold branded posts and campaign folders for Floor 2 (Comms Studio).
---

# Comms Brand Studio SOP

Use this skill whenever `comms-manager` or any Floor 2 Comms Studio specialist loads brand tokens, drafts branded social posts/carousels, validates compliance fields, or checks local tool availability (`ig-*`, `reel-machine`, Remotion, `ffmpeg`).

## 1. Private Storage Outside GitHub

- Store real Brand Kits outside the plugin repository at `~/.gemini/brummie-lab-comms/brands/<slug>.json` (override with `BRUMMIE_COMMS_DIR`).
- The public repository ships only the generic template [example-brand.json](templates/example-brand.json). Never commit personal handles, commercial venture details, or absolute local home-directory paths into the repository.

## 2. Brand Kit CLI (`scripts/brand_kit.py`)

```bash
python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/comms-brand-studio/scripts/brand_kit.py list
python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/comms-brand-studio/scripts/brand_kit.py show <slug>
python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/comms-brand-studio/scripts/brand_kit.py validate <slug>
python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/comms-brand-studio/scripts/brand_kit.py css <slug> --out brand_tokens.css
python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/comms-brand-studio/scripts/brand_kit.py scaffold-campaign <slug> <campaign-dir>
```

- `validate` checks required palette hexes, `evidence_strictness` (`strict-academic` or `brand-accurate`), `commercial_firewall` (`no_learner_pii`, isolated Brevo list segment), PECR/GDPR `brevo_compliance` fields, and `remotion_licensed` status.
- `css` exports `:root { --brand-... }` custom properties **strictly for web apps and microsites** (never for Brevo HTML emails, which require compiled inline hex styles).
- `scaffold-campaign` creates the standard `01_briefs/`, `02_drafts/`, `03_review/`, and `04_approved_renders/` directories.

## 3. Tool Discovery (`scripts/tool_adapter.py`)

```bash
python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/comms-brand-studio/scripts/tool_adapter.py --brand <slug>
```

Reports installed paths and versions for `ig-reel`/`ig-carousel`/`ig-caption`/`ig-human`, `reel-machine` (checking `REEL_MACHINE_HOME`), Remotion, and `ffmpeg` with clean fallback flags when any optional tool is absent.

## 4. Branded Post & Carousel Standards

- Write in natural British English without em-dashes, horizontal dividers, or inflated filler.
- Balance broad reach hashtags (~80%) with targeted niche hashtags (~20%) using accessible camelCase (`#PublicHealth`, `#HealthInequalities`).
- Route every draft to `fact-language-checker` before publishing; never auto-publish.
