---
name: word-manuscript-prep
description: >-
  Formats academic manuscripts, publication tables, Track Changes revision tables,
  and Vancouver (default), APA 7th, or Harvard references for Microsoft Word (.docx)
  workflows. Use when preparing, editing, converting, or exporting papers, thesis
  chapters, or submission packs in Word format.
---

# Word Manuscript Preparation & Referencing SOP

Use this workflow whenever preparing or polishing academic manuscripts, PhD chapters, or tables for **Microsoft Word (`.docx`)**.

## 1. Confirm Target Journal & Style Defaults

Unless specified otherwise by the user or target journal:
- **Writing format**: Microsoft Word (`.docx`)
- **Citation style**: **Vancouver** (switch cleanly to **APA 7th** or **Harvard** if requested)
- **Spelling**: **UK English** (switch to US English if the target journal is US-based)

## 2. Citation Style Quick Rules

| Style | In-Text Citation | Reference List Order & Format |
| :--- | :--- | :--- |
| **Vancouver (Default)** | Sequential numbers in order of first appearance — e.g. `¹` or `(1)` / `[1]` consistently | Numbered in order of appearance; `Surname AB, Surname CD. Title. NLM Abbrev J. Year;Vol(Issue):Pages. doi:...` (list up to 6 authors, then `et al.`) |
| **APA 7th** | Author-date — `(Smith & Jones, 2024)` or `(Smith et al., 2024)` for 3+ authors | Alphabetical; hanging indent; `Surname, A. B., & Surname, C. D. (Year). Title in sentence case. *Journal Name*, *Vol*(Issue), pages. https://doi.org/...` |
| **Harvard** | Author-date — `(Smith and Jones, 2024)` or `(Smith et al., 2024)` | Alphabetical; `Surname, A.B. and Surname, C.D. (Year) 'Title', *Journal Name*, Vol(Issue), pp. pages. doi:...` |

**Integrity check**: Never fabricate missing authors, years, volumes, pages, or DOIs. Mark incomplete references `[VERIFY CITATION]` and suggest running `citation-checker` if available.

## 3. Word-Ready Manuscript & Table Standards

1. **Heading Hierarchy**: Use clean semantic headings (`Heading 1` Title, `Heading 2` IMRaD sections, `Heading 3` Subsections) with no manual ALL-CAPS hacks.
2. **Publication Tables**:
   - Place a descriptive, self-contained title **above** the table (e.g., *Table 1. Baseline sociodemographic and clinical characteristics of participants (N = ...)*).
   - Use three-line academic styling (top rule, header rule, bottom rule; no vertical gridlines).
   - Place abbreviations, statistical test notes, and missing-data footnotes directly **below** the table.
3. **Editing & Track Changes Delivery**:
   - When revising an existing Word draft, provide:
     1. A **Revision Summary** (key structural and stylistic improvements).
     2. A **Track Changes Table** (`Section / Para | Original Text | Suggested Revision | Rationale`) for fast review in Word.
     3. The clean updated text ready to paste or export.

## 4. Generating `.docx` Deliverables Programmatically

When the user asks for an actual `.docx` file:
- **Bundled instant converter & pre-flight gate (preferred for speed & house style)**: Run the zero-dependency script shipped with this skill rather than writing a fresh OOXML generator from scratch. Pass `--preflight` (and optional `--max-words N`) to verify body word count, British English spelling, zero em-dashes/placeholders, PII hygiene, and verified Lab Library citations automatically before generating Word output:
  ```bash
  python3 ~/.gemini/config/plugins/brummie-researcher-lab/skills/word-manuscript-prep/scripts/md_to_academic_docx.py \
    draft.md output.docx --preset brief --subtitle "Operational Brief · Date" --preflight --max-words 850
  ```
  - You can also run `scripts/preflight_check.py draft.md --max-words 850` standalone on `.md` or `.docx` files before submission.
  - Use `--preset brief` for compact 1–2 page policy/PPIE/operational briefs (Arial 9.5 pt, 1.5 cm margins, navy `#12344D` headings, teal `#14B8A6` masthead rule, three-line tables, dynamic `Page X of Y` footer).
  - Use `--preset manuscript` for full journal manuscripts and PhD chapters (Calibri 11 pt, 1.5 spacing, 2.54 cm margins).
- **Custom Python (`python-docx`)**: Use when complex embedded charts or journal-specific multi-section templates are required.
- **Pandoc**: Useful for fast Markdown-to-Word conversion (`pandoc draft.md -o draft.docx --reference-doc=template.docx`).
- **Stata (`putdocx`)**: Preferred when exporting regression or Table 1 outputs straight from a Stata `.do` pipeline.
- Always verify the output file exists and opens cleanly (`zipfile.testzip()` / `textutil`) before handing back.
