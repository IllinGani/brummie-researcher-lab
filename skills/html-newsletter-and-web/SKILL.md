---
name: html-newsletter-and-web
description: Build Brevo-ready inline-CSS responsive HTML newsletters (600px table layout, PECR/UK GDPR footers, dark-mode browser preview) and accessible web apps or data microsites for Floor 2 (Comms Studio).
---

# Brevo HTML Newsletter & Web Design SOP

Use this skill whenever `web-newsletter-designer` builds Brevo HTML emails or interactive web pages/microsites.

## 1. Non-Negotiable Brevo HTML Rules

1. **Inline CSS Only**: Compile Brand Kit hex values directly into inline `style=""` attributes on every element. Never use CSS custom properties (`var(--brand-...)`) in Brevo emails, as Gmail and Outlook strip them.
2. **600px Responsive Table Container**: Use nested `<table>` structure with explicit `width="600"` and `max-width:600px` for email-client reliability, plus a plain-text fallback `.txt`.
3. **PECR / UK GDPR & Brevo Merge Tags**: Include `{{ unsubscribe }}`, `{{ mirror }}`, legal sender entity name, postal address, and privacy notice link from the active Brand Kit.
4. **Images & Scientific Figures**: Embed charts exclusively as 2x Retina PNGs (`1200 px` wide displayed at `600 px`, under 200 KB) on solid `#FFFFFF` cards from `scientific-figure-designer` (`--comms email_600`). Never inline `<svg>` or transparent PNGs inside emails. Every `<img>` must include descriptive `alt` text.

## 2. Automated Pre-Flight & Dark-Mode Preview (`scripts/newsletter_preflight.py`)

```bash
python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/html-newsletter-and-web/scripts/newsletter_preflight.py 02_drafts/newsletter.html --brand <slug> --preview
```

Checks:
- Zero CSS `var(--...)` custom properties in email HTML.
- Zero raw `<svg>` tags inside email HTML.
- Valid `{{ unsubscribe }}` and `{{ mirror }}` Brevo tags.
- PECR/GDPR legal entity, postal address, and privacy link present (flagging placeholders).
- Preheader text present, image `alt` tags non-empty, zero em-dashes or `[TODO]` placeholders.
- Topic-triggered UK safeguarding helpline signposting if gambling harms, suicide, or violence terms appear.
- When `--preview` is passed, generates a self-contained side-by-side **Desktop (600px) / Mobile (375px) / Dark Mode** browser preview HTML file that can be opened directly from the Lab `Files` tab.

## 3. Web Apps & Microsites

For browser web apps (not emails), export Brand Kit CSS custom properties using `brand_kit.py css <slug> --out tokens.css`, use semantic HTML5 + WCAG 2.1 AA contrast, and use `svg.fonttype="path"` figures from `scientific-figure-designer`.
