---
name: comms-fact-language-audit
description: Independent two-layer Fact and Language QA audit for Floor 2 (Comms Studio) combining deterministic linting (UK English, readability, quote-aware stigma flags, orphan numbers, safeguarding signposting) with pluggable academic language rulepacks (Words Matter) and T1-T4 certainty calibration.
---

# Comms Fact & Language Audit SOP

Use this skill whenever `fact-language-checker` audits hooks, scripts, Brevo newsletters, web pages, carousels, or social posts. Always preserve an independent audit trail by writing reports into `03_review/` (`PASS`, `REVISE`, or `BLOCK`) rather than silently editing the original draft.

## 1. Layer 1: Deterministic Pre-Flight Linter (`scripts/language_audit.py`)

```bash
python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/comms-fact-language-audit/scripts/language_audit.py 02_drafts/script.md --brand <slug>
python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/comms-fact-language-audit/scripts/language_audit.py 02_drafts/script.md --strictness strict-academic --rulepack words-matter-gambling
```

Automated checks:
- **British English & Style Hygiene**: Flags US spellings (`stigma` variants like `stigmatizing`, `behavior`, `program`, `optimize`, `analyze`), em-dashes, unresolved `[TODO]` placeholders, and generic AI clichés.
- **Readability**: Reports Flesch-Kincaid Grade Level and average sentence length.
- **Quote-Aware Domain Rulepacks**: Loads local pluggable JSON rulepacks from `~/.gemini/brummie-lab-comms/rulepacks/` (falling back to bundled `templates/words-matter-gambling.json`). Terms detected **inside quotation marks** downgrade to contextual review (`[QUOTE-CHECK]`) so lived-experience self-identification (*Words Matter* Principles 2 and 3) is never automatically erased.
- **No-Orphan-Numbers & Absolute Risk Check** (`strict-academic` mode): Flags unreferenced percentages/multipliers lacking a citekey/source note and denominator-free relative-risk claims ("doubles the risk", "3x more likely").
- **Accessibility & Safeguarding**: Flags multi-word lowercase hashtags (requiring camelCase such as `#GamblingHarms`) and enforces topic-triggered UK helpline signposting (National Gambling Helpline, Samaritans, NHS) on gambling harm, suicide, self-harm, or violence topics.

## 2. Layer 2: Mandatory Semantic & Visual Audit

After Layer 1 passes or flags items, perform a structured semantic audit against:
1. **T1 to T4 Certainty-to-Verb Rubric**:
   - `T1` (systematic review, high/moderate GRADE) / `T2` (RCT or robust quasi-experimental): scoped impact verbs ("reduces", "led to").
   - `T3` (observational, low GRADE): associational phrasing only ("linked to", "associated with").
   - `T4` (descriptive, exploratory, or preprint): provisional wording ("early data suggest").
2. **Visual Stigma & Accessibility Check**: Reject cliché despair/roulette stock imagery, money-only framing of gambling harms, missing `alt` text, or missing `.srt` captions.
3. **Shared Library Cross-Check**: Query `~/.gemini/brummie-lab-library/` directly (`lab_library.py search --tag language-guide --verified-only`) and escalate complex methodological or UK-policy claims to `public-health-reviewer`, `quantitative-statistician`, or `economist`.
