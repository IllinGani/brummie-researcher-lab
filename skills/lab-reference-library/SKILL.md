---
name: lab-reference-library
description: Shared personal reference library for the Brummie Researcher Lab, organised by the Lab Administrator and accessible to all specialists. Supports Mendeley (.ris and .bib) import, live CrossRef/OpenAlex/PubMed DOI and PMID verification, project tagging, Vancouver/APA/Harvard citation formatting, and draft citation audits.
---

# Lab Reference Library SOP

The Brummie Researcher Lab maintains one private, deduplicated personal bibliography stored outside the public plugin repository at `~/.gemini/brummie-lab-library/` (`library.json`, auto-synced `library.bib`, and optional `pdfs/`). Every specialist in the lab can query it directly, while `lab-administrator` (running on `flash`) acts as Head Librarian for ingesting Mendeley exports, tagging by project, deduplicating, and verifying metadata.

## Bundled Zero-Dependency CLI

Run all library operations via the bundled script:

```bash
SCRIPT=~/.gemini/config/plugins/brummie-researcher-lab/skills/lab-reference-library/scripts/lab_library.py
```

### 1. Initialise or Check Library Stats

```bash
python3 "$SCRIPT" init
python3 "$SCRIPT" stats
```

### 2. Import from Mendeley (`.ris` or `.bib`)

In Mendeley Reference Manager or Mendeley Desktop, select a collection or your full library and choose **Export -> RIS (`.ris`)** or **BibTeX (`.bib`)**. Then have `lab-administrator` import, tag, and optionally verify DOIs online:

```bash
python3 "$SCRIPT" import-mendeley /path/to/mendeley_export.ris --project phd-knife-violence --tags violence-prevention --verify
```

Mendeley tags (`KW` / `mendeley-tags` / `keywords`), notes, and linked local PDFs are preserved automatically, and duplicate DOIs, PMIDs, or titles are merged cleanly rather than duplicated.

### 3. Add, Batch-Ingest, and Verify Papers by DOI or PMID

```bash
python3 "$SCRIPT" add --doi 10.1002/cl2.1338 --project ctp-uic-2026 --tags radicalisation,protective-factors --notes "Campbell review on protective factors."
python3 "$SCRIPT" add --pmid 34567890 --project youth-mental-health --tags epidemiology
python3 "$SCRIPT" ingest refs_to_file.txt --project survey-integrity --tags online-surveys
```

Whenever any specialist finds and verifies new references during a session, write one DOI or PMID per line (optionally `DOI | one-line takeaway`) into `refs_to_file.txt` and pass the path to `lab-administrator` (`flash`) to file with `ingest`. Entries added via `--doi`, `--pmid`, or `ingest` are verified live against CrossRef, OpenAlex, or PubMed and tagged `VERIFIED`. Manual entries without online verification are stored clearly as `UNVERIFIED` until checked with `verify`.

### 4. Search Before Drafting (All Specialists)

Before writing any background section, grant bid, or methods rationale, query the shared library so you pull only verified, relevant citations rather than guessing or re-searching:

```bash
python3 "$SCRIPT" search --query "knife violence" --project phd-knife-violence --verified-only
python3 "$SCRIPT" search --tag pirit --format vancouver
```

### 5. Export Formatted Reference Lists (Academic Editor)

Generate clean Vancouver (default, ICMJE 6-author rule + DOI), APA 7th, or Harvard reference lists by citekey:

```bash
python3 "$SCRIPT" cite smith2023_knife patel2024_pirit --style vancouver
```

### 6. Audit a Draft Before Word Export (Peer Reviewer / Academic Editor)

Check whether every citation in a Markdown or Word (`.docx`) draft exists and is verified in the library:

```bash
python3 "$SCRIPT" audit /path/to/manuscript_draft.md
```

## Integrity Rules

- Never fabricate a DOI, PMID, author list, or finding. If a citation is missing from the library, ask `lab-administrator` to verify and add it via DOI/PMID or the **Scientific Literature** plugin before finalising the manuscript.
- Never copy `~/.gemini/brummie-lab-library/` into the public `brummie-researcher-lab` plugin repository; keep personal PDFs and notes strictly inside the local library folder.
