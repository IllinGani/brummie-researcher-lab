#!/usr/bin/env python3
"""Zero-dependency shared Reference Library manager for Brummie Researcher Lab.

Stores a single private, deduplicated personal bibliography outside the plugin repo
(default: ~/.gemini/brummie-lab-library/, override via BRUMMIE_LAB_LIBRARY_DIR or
--library-dir) so all 14 lab specialists across every workspace can search, cite,
and audit verified references without leaking private files to GitHub.

Supports:
  - Mendeley .ris and .bib import (preserving tags, collections, notes & local PDFs)
  - Live DOI verification (CrossRef + OpenAlex) and PMID lookup (PubMed E-utilities)
  - Fast keyword / tag / project search for low-token specialist retrieval
  - Journal-ready Vancouver (default), APA 7th, and Harvard reference formatting
  - Draft citation auditing (.md, .txt, .docx)
  - Automatic BibTeX sync (library.bib) for seamless Mendeley / Zotero / Quarto export
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


DEFAULT_LIBRARY_DIR = Path.home() / ".gemini" / "brummie-lab-library"
USER_AGENT = "BrummieResearcherLab/2.0.0 (https://illingani.co.uk; mailto:research@illingani.co.uk)"

STOPWORDS = {
    "a", "an", "the", "of", "in", "on", "for", "to", "and", "or", "with",
    "from", "by", "at", "as", "is", "are", "be", "into", "using", "across",
}


def resolve_library_dir(override: Optional[str] = None) -> Path:
    if override:
        return Path(override).expanduser().resolve()
    env = os.environ.get("BRUMMIE_LAB_LIBRARY_DIR")
    if env:
        return Path(env).expanduser().resolve()
    return DEFAULT_LIBRARY_DIR


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _clean_text(val: Any) -> str:
    if val is None:
        return ""
    s = str(val).strip()
    s = re.sub(r"\s+", " ", s)
    return s


def _normalize_doi(doi: str) -> str:
    d = _clean_text(doi)
    d = re.sub(r"^https?://(dx\.)?doi\.org/", "", d, flags=re.IGNORECASE)
    d = re.sub(r"^doi:\s*", "", d, flags=re.IGNORECASE)
    d = re.sub(
        r"/(?:format|figures|tables|asset|suppl_file|suppl|abstract|full|pdf|meta)(?:/.*)?$",
        "",
        d,
        flags=re.IGNORECASE,
    )
    return d.strip().rstrip(".")


def _normalize_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", _clean_text(title).lower())


def _normalize_tag(tag: str) -> str:
    t = re.sub(r"[^a-z0-9]+", "-", _clean_text(tag).lower()).strip("-")
    return t


def _parse_tags_arg(raw: Optional[str]) -> List[str]:
    if not raw:
        return []
    out: List[str] = []
    for part in re.split(r"[,;]", raw):
        t = _normalize_tag(part)
        if t and t not in out:
            out.append(t)
    return out


def _split_author_name(raw: str) -> Tuple[str, str]:
    """Return (surname, initials_compact) e.g. ('Smith', 'JD') from common author formats."""
    name = _clean_text(raw).strip("{}")
    if not name:
        return ("Unknown", "")
    if "," in name:
        surname, given = [p.strip() for p in name.split(",", 1)]
    else:
        parts = name.split()
        if len(parts) == 1:
            return (parts[0], "")
        surname = parts[-1]
        given = " ".join(parts[:-1])
    initials = "".join(
        re.sub(r"[^A-Za-z]", "", tok)[:1].upper()
        for tok in re.split(r"[\s\-]+", given)
        if re.sub(r"[^A-Za-z]", "", tok)
    )
    return (surname, initials)


def _format_author_vancouver(raw: str) -> str:
    surname, initials = _split_author_name(raw)
    return f"{surname} {initials}".strip()


def _format_author_apa(raw: str) -> str:
    surname, initials = _split_author_name(raw)
    if not initials:
        return surname
    dotted = " ".join(f"{ch}." for ch in initials)
    return f"{surname}, {dotted}"


def _format_author_harvard(raw: str) -> str:
    surname, initials = _split_author_name(raw)
    if not initials:
        return surname
    dotted = "".join(f"{ch}." for ch in initials)
    return f"{surname}, {dotted}"


def format_vancouver(entry: Dict[str, Any]) -> str:
    authors = entry.get("authors") or []
    if authors:
        formatted = [_format_author_vancouver(a) for a in authors]
        if len(formatted) > 6:
            auth_str = ", ".join(formatted[:6]) + ", et al."
        else:
            auth_str = ", ".join(formatted) + "."
    else:
        auth_str = "Anonymous."

    title = _clean_text(entry.get("title") or "Untitled").rstrip(".")
    journal = _clean_text(entry.get("journal_abbrev") or entry.get("journal") or "")
    year = _clean_text(entry.get("year") or "n.d.")
    vol = _clean_text(entry.get("volume") or "")
    issue = _clean_text(entry.get("issue") or "")
    pages = _clean_text(entry.get("pages") or "")
    doi = _normalize_doi(entry.get("doi") or "")

    pieces = [auth_str, f"{title}."]
    if journal:
        pub = f"{journal}. {year}"
    else:
        pub = f"{year}"
    if vol:
        pub += f";{vol}"
        if issue:
            pub += f"({issue})"
    if pages:
        pub += f":{pages}"
    pieces.append(pub.rstrip(".") + ".")
    if doi:
        pieces.append(f"doi:{doi}")
    elif entry.get("url"):
        pieces.append(f"Available from: {_clean_text(entry['url'])}")
    return " ".join(pieces)


def format_apa(entry: Dict[str, Any]) -> str:
    authors = entry.get("authors") or []
    if not authors:
        auth_str = "Anonymous."
    elif len(authors) == 1:
        auth_str = _format_author_apa(authors[0])
    elif len(authors) <= 20:
        formatted = [_format_author_apa(a) for a in authors]
        auth_str = ", ".join(formatted[:-1]) + ", & " + formatted[-1]
    else:
        formatted = [_format_author_apa(a) for a in authors]
        auth_str = ", ".join(formatted[:19]) + ", ... " + formatted[-1]

    year = _clean_text(entry.get("year") or "n.d.")
    title = _clean_text(entry.get("title") or "Untitled").rstrip(".")
    journal = _clean_text(entry.get("journal") or entry.get("journal_abbrev") or "")
    vol = _clean_text(entry.get("volume") or "")
    issue = _clean_text(entry.get("issue") or "")
    pages = _clean_text(entry.get("pages") or "")
    doi = _normalize_doi(entry.get("doi") or "")

    out = f"{auth_str} ({year}). {title}."
    if journal:
        out += f" {journal}"
        if vol:
            out += f", {vol}"
            if issue:
                out += f"({issue})"
        if pages:
            out += f", {pages}"
        out += "."
    if doi:
        out += f" https://doi.org/{doi}"
    elif entry.get("url"):
        out += f" {_clean_text(entry['url'])}"
    return out


def format_harvard(entry: Dict[str, Any]) -> str:
    authors = entry.get("authors") or []
    if not authors:
        auth_str = "Anonymous"
    elif len(authors) == 1:
        auth_str = _format_author_harvard(authors[0])
    elif len(authors) == 2:
        auth_str = f"{_format_author_harvard(authors[0])} and {_format_author_harvard(authors[1])}"
    elif len(authors) == 3:
        auth_str = (
            f"{_format_author_harvard(authors[0])}, "
            f"{_format_author_harvard(authors[1])} and {_format_author_harvard(authors[2])}"
        )
    else:
        auth_str = f"{_format_author_harvard(authors[0])} et al."

    year = _clean_text(entry.get("year") or "n.d.")
    title = _clean_text(entry.get("title") or "Untitled").rstrip(".")
    journal = _clean_text(entry.get("journal") or entry.get("journal_abbrev") or "")
    vol = _clean_text(entry.get("volume") or "")
    issue = _clean_text(entry.get("issue") or "")
    pages = _clean_text(entry.get("pages") or "")
    doi = _normalize_doi(entry.get("doi") or "")

    out = f"{auth_str} ({year}) '{title}'"
    if journal:
        out += f", {journal}"
        if vol:
            out += f", {vol}"
            if issue:
                out += f"({issue})"
        if pages:
            out += f", pp. {pages}"
    out += "."
    if doi:
        out += f" doi:{doi}."
    elif entry.get("url"):
        out += f" Available at: {_clean_text(entry['url'])}."
    return out


def make_citekey(entry: Dict[str, Any], existing_keys: set) -> str:
    authors = entry.get("authors") or []
    first_surname = _split_author_name(authors[0])[0] if authors else "ref"
    first_surname = re.sub(r"[^a-z]", "", first_surname.lower()) or "ref"
    year = re.sub(r"[^0-9]", "", str(entry.get("year") or ""))[:4] or "nd"
    words = [
        w for w in re.findall(r"[a-z0-9]+", _clean_text(entry.get("title") or "").lower())
        if w not in STOPWORDS and len(w) > 2
    ]
    slug = words[0] if words else "paper"
    base = f"{first_surname}{year}_{slug}"
    key = base
    suffix = 2
    while key in existing_keys:
        key = f"{base}{suffix}"
        suffix += 1
    return key


def _http_get_json(url: str, timeout: int = 12) -> Optional[Dict[str, Any]]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except Exception:
        # Fallback to native curl (uses macOS/OS trust store when Python CA bundle is absent)
        try:
            res = subprocess.run(
                [
                    "curl", "-fsSL",
                    "--max-time", str(timeout),
                    "-H", f"User-Agent: {USER_AGENT}",
                    "-H", "Accept: application/json",
                    url,
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            if res.returncode == 0 and res.stdout.strip():
                return json.loads(res.stdout)
        except Exception:
            pass
        return None


def _extract_crossref_year(msg: Dict[str, Any]) -> str:
    """Return earliest valid publication year across CrossRef publication date fields.

    Prefers the earliest valid 4-digit year across published-online, published-print,
    published, and issued so online-first articles do not drift to a later print issue year.
    Falls back to 'created' only when no publication date field is populated.
    """
    candidates: List[int] = []
    for field in ("published-online", "published-print", "published", "issued"):
        parts = ((msg.get(field) or {}).get("date-parts") or [[]])[0]
        if parts and parts[0]:
            try:
                yr = int(parts[0])
                if 1800 <= yr <= 2100:
                    candidates.append(yr)
            except (TypeError, ValueError):
                pass
    if candidates:
        return str(min(candidates))
    parts = ((msg.get("created") or {}).get("date-parts") or [[]])[0]
    if parts and parts[0]:
        try:
            yr = int(parts[0])
            if 1800 <= yr <= 2100:
                return str(yr)
        except (TypeError, ValueError):
            pass
    return ""


def fetch_crossref_doi(doi: str) -> Optional[Dict[str, Any]]:
    clean = _normalize_doi(doi)
    if not clean:
        return None
    encoded = urllib.parse.quote(clean, safe="")
    data = _http_get_json(f"https://api.crossref.org/works/{encoded}")
    msg = (data or {}).get("message")
    if not isinstance(msg, dict):
        return None

    authors: List[str] = []
    for a in msg.get("author") or []:
        if not isinstance(a, dict):
            continue
        fam = _clean_text(a.get("family") or a.get("name") or "")
        giv = _clean_text(a.get("given") or "")
        if fam:
            authors.append(f"{fam}, {giv}".strip(", "))

    year = _extract_crossref_year(msg)

    titles = msg.get("title") or []
    journals = msg.get("container-title") or []
    short_journals = msg.get("short-container-title") or []
    return {
        "title": _clean_text(titles[0] if titles else ""),
        "authors": authors,
        "year": year,
        "journal": _clean_text(journals[0] if journals else ""),
        "journal_abbrev": _clean_text(short_journals[0] if short_journals else (journals[0] if journals else "")),
        "volume": _clean_text(msg.get("volume") or ""),
        "issue": _clean_text(msg.get("issue") or ""),
        "pages": _clean_text(msg.get("page") or ""),
        "doi": clean,
        "url": f"https://doi.org/{clean}",
        "verified": True,
        "verification_source": "crossref",
        "verified_at": _now_iso(),
    }


def fetch_openalex_doi(doi: str) -> Optional[Dict[str, Any]]:
    clean = _normalize_doi(doi)
    if not clean:
        return None
    encoded = urllib.parse.quote(f"https://doi.org/{clean}", safe="")
    data = _http_get_json(f"https://api.openalex.org/works/{encoded}")
    if not isinstance(data, dict) or not data.get("title"):
        return None
    authors: List[str] = []
    for auth in data.get("authorships") or []:
        disp = _clean_text(((auth or {}).get("author") or {}).get("display_name") or "")
        if disp:
            authors.append(disp)
    loc = (data.get("primary_location") or {}).get("source") or {}
    biblio = data.get("biblio") or {}
    fp = _clean_text(biblio.get("first_page") or "")
    lp = _clean_text(biblio.get("last_page") or "")
    pages = f"{fp}-{lp}" if (fp and lp and fp != lp) else fp
    return {
        "title": _clean_text(data.get("title") or ""),
        "authors": authors,
        "year": str(data.get("publication_year") or ""),
        "journal": _clean_text(loc.get("display_name") or ""),
        "journal_abbrev": _clean_text(loc.get("abbreviated_title") or loc.get("display_name") or ""),
        "volume": _clean_text(biblio.get("volume") or ""),
        "issue": _clean_text(biblio.get("issue") or ""),
        "pages": pages,
        "doi": clean,
        "url": f"https://doi.org/{clean}",
        "verified": True,
        "verification_source": "openalex",
        "verified_at": _now_iso(),
    }


def fetch_pubmed_pmid(pmid: str) -> Optional[Dict[str, Any]]:
    clean_pmid = re.sub(r"[^0-9]", "", _clean_text(pmid))
    if not clean_pmid:
        return None
    url = (
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
        f"?db=pubmed&id={clean_pmid}&retmode=json"
    )
    data = _http_get_json(url)
    rec = ((data or {}).get("result") or {}).get(clean_pmid)
    if not isinstance(rec, dict) or not rec.get("title"):
        return None

    authors: List[str] = []
    for a in rec.get("authors") or []:
        nm = _clean_text((a or {}).get("name") or "")
        if nm:
            # PubMed esummary format is usually "Surname AB"
            parts = nm.split()
            if len(parts) >= 2:
                authors.append(f"{' '.join(parts[:-1])}, {parts[-1]}")
            else:
                authors.append(nm)

    doi = ""
    for aid in rec.get("articleids") or []:
        if (aid or {}).get("idtype") == "doi":
            doi = _normalize_doi(aid.get("value") or "")
            break

    pubdate = _clean_text(rec.get("pubdate") or "")
    ym = re.search(r"\b(19|20)\d{2}\b", pubdate)
    year = ym.group(0) if ym else ""
    return {
        "title": _clean_text(rec.get("title") or "").rstrip("."),
        "authors": authors,
        "year": year,
        "journal": _clean_text(rec.get("fulljournalname") or rec.get("source") or ""),
        "journal_abbrev": _clean_text(rec.get("source") or ""),
        "volume": _clean_text(rec.get("volume") or ""),
        "issue": _clean_text(rec.get("issue") or ""),
        "pages": _clean_text(rec.get("pages") or ""),
        "doi": doi,
        "pmid": clean_pmid,
        "url": f"https://pubmed.ncbi.nlm.nih.gov/{clean_pmid}/",
        "verified": True,
        "verification_source": "pubmed",
        "verified_at": _now_iso(),
    }


def _resolve_mendeley_pdf(raw_path: str) -> str:
    """Clean Mendeley RIS L1 (`file:///...`) or BibTeX `file = {:path:pdf}` strings."""
    if not raw_path:
        return ""
    s = raw_path.strip()
    if s.startswith("file://"):
        parsed = urllib.parse.urlparse(s)
        cand = urllib.parse.unquote(parsed.path)
        return cand if Path(cand).exists() else ""
    # Mendeley BibTeX format: {:path/to/file.pdf:pdf} or {:/path/to/file.pdf:pdf}
    for chunk in s.split(";"):
        parts = chunk.strip().split(":")
        if len(parts) >= 2:
            p = parts[1].strip()
            if p and not p.startswith("/"):
                p = "/" + p
            p = p.replace("\\_", "_")
            if p.lower().endswith(".pdf") and Path(p).exists():
                return str(Path(p).resolve())
    if s.lower().endswith(".pdf") and Path(s).exists():
        return str(Path(s).resolve())
    return ""


def parse_ris(text: str) -> List[Dict[str, Any]]:
    """Parse Mendeley / standard RIS reference exports."""
    text = text.lstrip("\ufeff")
    entries: List[Dict[str, Any]] = []
    cur: Dict[str, Any] = {}
    last_tag = ""

    def flush() -> None:
        nonlocal cur
        if cur.get("title"):
            sp = _clean_text(cur.get("sp") or "")
            ep = _clean_text(cur.get("ep") or "")
            pages = f"{sp}-{ep}" if (sp and ep and sp != ep) else sp
            entries.append(
                {
                    "title": _clean_text(cur.get("title") or ""),
                    "authors": cur.get("authors") or [],
                    "year": _clean_text(cur.get("year") or ""),
                    "journal": _clean_text(cur.get("journal") or ""),
                    "journal_abbrev": _clean_text(cur.get("journal_abbrev") or cur.get("journal") or ""),
                    "volume": _clean_text(cur.get("volume") or ""),
                    "issue": _clean_text(cur.get("issue") or ""),
                    "pages": pages,
                    "doi": _normalize_doi(cur.get("doi") or ""),
                    "pmid": _clean_text(cur.get("pmid") or ""),
                    "url": _clean_text(cur.get("url") or ""),
                    "tags": cur.get("tags") or [],
                    "notes": _clean_text(cur.get("notes") or "")[:400],
                    "pdf_path": _resolve_mendeley_pdf(cur.get("pdf_raw") or ""),
                    "verified": False,
                    "verification_source": "mendeley-ris",
                }
            )
        cur = {}

    for raw_line in text.splitlines():
        line = raw_line.rstrip("\r\n")
        m = re.match(r"^([A-Z0-9]{2})\s{2}-\s?(.*)$", line)
        if m:
            tag, val = m.group(1), m.group(2).strip()
            last_tag = tag
            if tag == "TY":
                if cur:
                    flush()
                cur = {"authors": [], "tags": []}
            elif tag == "ER":
                flush()
                last_tag = ""
            elif tag in ("TI", "T1"):
                cur["title"] = val
            elif tag in ("AU", "A1"):
                if val:
                    cur.setdefault("authors", []).append(val)
            elif tag in ("JF", "JO", "T2"):
                if not cur.get("journal") or tag == "JF":
                    cur["journal"] = val
            elif tag in ("JA", "J2"):
                cur["journal_abbrev"] = val
            elif tag in ("PY", "Y1", "DA"):
                ym = re.search(r"\b(19|20)\d{2}\b", val)
                if ym and not cur.get("year"):
                    cur["year"] = ym.group(0)
            elif tag == "VL":
                cur["volume"] = val
            elif tag == "IS":
                cur["issue"] = val
            elif tag == "SP":
                cur["sp"] = val
            elif tag == "EP":
                cur["ep"] = val
            elif tag == "DO":
                cur["doi"] = val
            elif tag == "AN":
                if re.fullmatch(r"\d{6,9}", val):
                    cur["pmid"] = val
            elif tag == "UR":
                cur["url"] = val
            elif tag == "KW":
                nt = _normalize_tag(val)
                if nt and nt not in cur.setdefault("tags", []):
                    cur["tags"].append(nt)
            elif tag in ("N1", "AB"):
                if not cur.get("notes") or tag == "N1":
                    cur["notes"] = val
            elif tag in ("L1", "L2"):
                if not cur.get("pdf_raw"):
                    cur["pdf_raw"] = val
        elif last_tag in ("TI", "T1", "N1", "AB") and line.strip():
            key_map = {"TI": "title", "T1": "title", "N1": "notes", "AB": "notes"}
            field = key_map[last_tag]
            cur[field] = (cur.get(field) or "") + " " + line.strip()

    if cur:
        flush()
    return entries


def _strip_bibtex_braces(val: str) -> str:
    s = val.strip()
    if (s.startswith("{") and s.endswith("}")) or (s.startswith('"') and s.endswith('"')):
        s = s[1:-1]
    s = s.replace("{", "").replace("}", "")
    s = re.sub(r"\\&", "&", s)
    s = re.sub(r"\\%", "%", s)
    return _clean_text(s)


def parse_bibtex(text: str) -> List[Dict[str, Any]]:
    """Parse Mendeley / standard BibTeX reference exports."""
    text = text.lstrip("\ufeff")
    entries: List[Dict[str, Any]] = []
    pos = 0
    n = len(text)

    while pos < n:
        at = text.find("@", pos)
        if at == -1:
            break
        brace = text.find("{", at)
        if brace == -1:
            break
        entry_type = text[at + 1 : brace].strip().lower()
        if entry_type in ("comment", "preamble", "string"):
            pos = brace + 1
            continue

        # Walk matching braces to isolate entry block
        depth = 0
        end = brace
        for i in range(brace, n):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    end = i
                    break
        if depth != 0:
            break

        block = text[brace + 1 : end]
        pos = end + 1

        comma = block.find(",")
        if comma == -1:
            continue
        citekey_raw = block[:comma].strip()
        body = block[comma + 1 :]

        fields: Dict[str, str] = {}
        i = 0
        blen = len(body)
        while i < blen:
            while i < blen and body[i] in " \t\r\n,":
                i += 1
            if i >= blen:
                break
            eq = body.find("=", i)
            if eq == -1:
                break
            fname = body[i:eq].strip().lower()
            j = eq + 1
            while j < blen and body[j] in " \t\r\n":
                j += 1
            if j >= blen:
                break
            if body[j] == "{":
                d = 0
                start = j
                while j < blen:
                    if body[j] == "{":
                        d += 1
                    elif body[j] == "}":
                        d -= 1
                        if d == 0:
                            j += 1
                            break
                    j += 1
                fval = body[start:j]
            elif body[j] == '"':
                start = j
                j += 1
                while j < blen and not (body[j] == '"' and body[j - 1] != "\\"):
                    j += 1
                j = min(blen, j + 1)
                fval = body[start:j]
            else:
                start = j
                while j < blen and body[j] not in ",\r\n}":
                    j += 1
                fval = body[start:j]
            fields[fname] = _strip_bibtex_braces(fval)
            i = j

        title = fields.get("title") or ""
        if not title:
            continue

        raw_authors = fields.get("author") or ""
        authors = [a.strip() for a in re.split(r"\s+and\s+", raw_authors) if a.strip()]
        tags: List[str] = []
        for tf in ("mendeley-tags", "keywords"):
            for t in _parse_tags_arg(fields.get(tf)):
                if t not in tags:
                    tags.append(t)

        entries.append(
            {
                "citekey_hint": re.sub(r"[^a-zA-Z0-9_\-]", "", citekey_raw),
                "title": title,
                "authors": authors,
                "year": re.sub(r"[^0-9]", "", fields.get("year") or "")[:4],
                "journal": fields.get("journal") or fields.get("booktitle") or "",
                "journal_abbrev": fields.get("journal") or fields.get("booktitle") or "",
                "volume": fields.get("volume") or "",
                "issue": fields.get("number") or "",
                "pages": (fields.get("pages") or "").replace("--", "-"),
                "doi": _normalize_doi(fields.get("doi") or ""),
                "pmid": re.sub(r"[^0-9]", "", fields.get("pmid") or ""),
                "url": fields.get("url") or "",
                "tags": tags,
                "notes": (fields.get("annote") or fields.get("note") or fields.get("abstract") or "")[:400],
                "pdf_path": _resolve_mendeley_pdf(fields.get("file") or ""),
                "verified": False,
                "verification_source": "mendeley-bib",
            }
        )
    return entries


class LabLibrary:
    def __init__(self, lib_dir: Path) -> None:
        self.lib_dir = lib_dir
        self.json_path = lib_dir / "library.json"
        self.bib_path = lib_dir / "library.bib"
        self.pdfs_dir = lib_dir / "pdfs"

    def ensure_init(self) -> None:
        self.lib_dir.mkdir(parents=True, exist_ok=True)
        self.pdfs_dir.mkdir(parents=True, exist_ok=True)
        if not self.json_path.exists():
            self.save({"version": "1.0", "updated_at": _now_iso(), "entries": []})

    def load(self) -> Dict[str, Any]:
        self.ensure_init()
        try:
            data = json.loads(self.json_path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("entries"), list):
                return data
        except Exception:
            pass
        return {"version": "1.0", "updated_at": _now_iso(), "entries": []}

    def _export_bibtex(self, entries: List[Dict[str, Any]]) -> str:
        blocks: List[str] = []
        for e in entries:
            key = e.get("citekey") or "ref"
            lines = [f"@article{{{key},"]
            if e.get("authors"):
                lines.append(f"  author = {{{' and '.join(e['authors'])}}},")
            if e.get("title"):
                lines.append(f"  title = {{{{{e['title']}}}}},")
            if e.get("journal"):
                lines.append(f"  journal = {{{e['journal']}}},")
            if e.get("year"):
                lines.append(f"  year = {{{e['year']}}},")
            if e.get("volume"):
                lines.append(f"  volume = {{{e['volume']}}},")
            if e.get("issue"):
                lines.append(f"  number = {{{e['issue']}}},")
            if e.get("pages"):
                lines.append(f"  pages = {{{e['pages']}}},")
            if e.get("doi"):
                lines.append(f"  doi = {{{e['doi']}}},")
            if e.get("pmid"):
                lines.append(f"  pmid = {{{e['pmid']}}},")
            if e.get("url"):
                lines.append(f"  url = {{{e['url']}}},")
            all_tags = sorted(set((e.get("tags") or []) + (e.get("projects") or [])))
            if all_tags:
                lines.append(f"  keywords = {{{', '.join(all_tags)}}},")
            if e.get("pdf_path"):
                lines.append(f"  file = {{:{e['pdf_path']}:pdf}},")
            lines.append("}")
            blocks.append("\n".join(lines))
        return "\n\n".join(blocks) + ("\n" if blocks else "")

    def save(self, data: Dict[str, Any]) -> None:
        self.lib_dir.mkdir(parents=True, exist_ok=True)
        self.pdfs_dir.mkdir(parents=True, exist_ok=True)
        data["updated_at"] = _now_iso()
        tmp = self.json_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        tmp.replace(self.json_path)

        bib_tmp = self.bib_path.with_suffix(".tmp")
        bib_tmp.write_text(self._export_bibtex(data.get("entries") or []), encoding="utf-8")
        bib_tmp.replace(self.bib_path)

    def _find_duplicate(self, entries: List[Dict[str, Any]], cand: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        c_doi = _normalize_doi(cand.get("doi") or "").lower()
        c_pmid = _clean_text(cand.get("pmid") or "")
        c_title = _normalize_title(cand.get("title") or "")
        c_year = _clean_text(cand.get("year") or "")

        for e in entries:
            e_doi = _normalize_doi(e.get("doi") or "").lower()
            if c_doi and e_doi and c_doi == e_doi:
                return e
            e_pmid = _clean_text(e.get("pmid") or "")
            if c_pmid and e_pmid and c_pmid == e_pmid:
                return e
            if c_title and len(c_title) > 15 and c_title == _normalize_title(e.get("title") or ""):
                if not c_year or not e.get("year") or c_year == _clean_text(e.get("year") or ""):
                    return e
        return None

    def upsert_entry(
        self,
        data: Dict[str, Any],
        cand: Dict[str, Any],
        extra_tags: Optional[List[str]] = None,
        extra_projects: Optional[List[str]] = None,
        added_by: str = "lab-administrator",
    ) -> Tuple[str, Dict[str, Any]]:
        entries: List[Dict[str, Any]] = data.setdefault("entries", [])
        tags = list(cand.get("tags") or [])
        for t in extra_tags or []:
            nt = _normalize_tag(t)
            if nt and nt not in tags:
                tags.append(nt)
        projects = list(cand.get("projects") or [])
        for p in extra_projects or []:
            np = _normalize_tag(p)
            if np and np not in projects:
                projects.append(np)

        existing = self._find_duplicate(entries, cand)
        if existing is not None:
            for t in tags:
                if t not in existing.setdefault("tags", []):
                    existing["tags"].append(t)
            for p in projects:
                if p not in existing.setdefault("projects", []):
                    existing["projects"].append(p)
            if cand.get("verified") and not existing.get("verified"):
                for k in (
                    "title", "authors", "year", "journal", "journal_abbrev",
                    "volume", "issue", "pages", "doi", "pmid", "url",
                    "verified", "verification_source", "verified_at",
                ):
                    if cand.get(k):
                        existing[k] = cand[k]
            if cand.get("notes") and not existing.get("notes"):
                existing["notes"] = cand["notes"]
            if cand.get("pdf_path") and not existing.get("pdf_path"):
                existing["pdf_path"] = cand["pdf_path"]
            return ("updated", existing)

        existing_keys = {e.get("citekey") for e in entries}
        hint = cand.get("citekey_hint") or ""
        citekey = hint if (hint and hint not in existing_keys) else make_citekey(cand, existing_keys)

        rec: Dict[str, Any] = {
            "citekey": citekey,
            "title": _clean_text(cand.get("title") or "Untitled"),
            "authors": cand.get("authors") or [],
            "year": _clean_text(cand.get("year") or ""),
            "journal": _clean_text(cand.get("journal") or ""),
            "journal_abbrev": _clean_text(cand.get("journal_abbrev") or cand.get("journal") or ""),
            "volume": _clean_text(cand.get("volume") or ""),
            "issue": _clean_text(cand.get("issue") or ""),
            "pages": _clean_text(cand.get("pages") or ""),
            "doi": _normalize_doi(cand.get("doi") or ""),
            "pmid": _clean_text(cand.get("pmid") or ""),
            "url": _clean_text(cand.get("url") or ""),
            "tags": tags,
            "projects": projects,
            "verified": bool(cand.get("verified", False)),
            "verification_source": _clean_text(cand.get("verification_source") or "manual"),
            "verified_at": cand.get("verified_at") or "",
            "notes": _clean_text(cand.get("notes") or ""),
            "pdf_path": _clean_text(cand.get("pdf_path") or ""),
            "added_by": added_by,
            "added_at": _now_iso(),
        }
        entries.append(rec)
        return ("added", rec)


def _read_draft_text(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        with zipfile.ZipFile(path, "r") as zf:
            xml_bytes = zf.read("word/document.xml")
        root = ET.fromstring(xml_bytes)
        return " ".join(t.text or "" for t in root.iter() if t.tag.endswith("}t"))
    return path.read_text(encoding="utf-8", errors="replace")


def cmd_init(lib: LabLibrary, _args: argparse.Namespace) -> int:
    lib.ensure_init()
    print(f"Initialised Brummie Lab Reference Library at {lib.lib_dir}")
    print(f"  Catalogue: {lib.json_path}")
    print(f"  BibTeX:    {lib.bib_path}")
    print(f"  PDFs dir:  {lib.pdfs_dir}")
    return 0


def cmd_add(lib: LabLibrary, args: argparse.Namespace) -> int:
    data = lib.load()
    cand: Optional[Dict[str, Any]] = None

    if args.doi:
        cand = fetch_crossref_doi(args.doi) or fetch_openalex_doi(args.doi)
        if not cand:
            print(f"Could not verify DOI online ({args.doi}). Provide --title/--authors/--year to store as unverified.", file=sys.stderr)
            if not args.title:
                return 2
            cand = {"doi": _normalize_doi(args.doi), "verified": False, "verification_source": "manual"}
    elif args.pmid:
        cand = fetch_pubmed_pmid(args.pmid)
        if not cand:
            print(f"Could not verify PMID online ({args.pmid}).", file=sys.stderr)
            if not args.title:
                return 2
            cand = {"pmid": args.pmid, "verified": False, "verification_source": "manual"}
    else:
        if not args.title:
            print("Provide --doi, --pmid, or --title.", file=sys.stderr)
            return 2
        cand = {"verified": False, "verification_source": "manual"}

    if args.title and not cand.get("title"):
        cand["title"] = args.title
    if args.authors and not cand.get("authors"):
        cand["authors"] = [a.strip() for a in args.authors.split(";") if a.strip()]
    if args.year and not cand.get("year"):
        cand["year"] = args.year
    if args.journal and not cand.get("journal"):
        cand["journal"] = args.journal
        cand["journal_abbrev"] = args.journal_abbrev or args.journal
    if args.journal_abbrev:
        cand["journal_abbrev"] = args.journal_abbrev
    if args.notes:
        cand["notes"] = args.notes
    if args.pdf:
        p = Path(args.pdf).expanduser().resolve()
        if p.is_file():
            cand["pdf_path"] = str(p)

    status, rec = lib.upsert_entry(
        data,
        cand,
        extra_tags=_parse_tags_arg(args.tags),
        extra_projects=_parse_tags_arg(args.project),
        added_by=args.added_by or "lab-administrator",
    )
    lib.save(data)
    badge = "VERIFIED" if rec["verified"] else "UNVERIFIED"
    print(f"[{status.upper()} | {badge}] {rec['citekey']}: {format_vancouver(rec)}")
    return 0


def cmd_import_mendeley(lib: LabLibrary, args: argparse.Namespace) -> int:
    src = Path(args.file).expanduser().resolve()
    if not src.is_file():
        print(f"File not found: {src}", file=sys.stderr)
        return 2

    raw = src.read_text(encoding="utf-8", errors="replace")
    ext = src.suffix.lower()
    if ext == ".ris":
        parsed = parse_ris(raw)
    elif ext in (".bib", ".bibtex"):
        parsed = parse_bibtex(raw)
    else:
        print("Supported Mendeley export formats are .ris and .bib", file=sys.stderr)
        return 2

    data = lib.load()
    extra_tags = _parse_tags_arg(args.tags)
    extra_projects = _parse_tags_arg(args.project)
    added = 0
    updated = 0
    verified_cnt = 0

    for cand in parsed:
        if args.verify and cand.get("doi"):
            live = fetch_crossref_doi(cand["doi"]) or fetch_openalex_doi(cand["doi"])
            if live:
                live["tags"] = cand.get("tags") or []
                live["notes"] = cand.get("notes") or ""
                live["pdf_path"] = cand.get("pdf_path") or ""
                live["citekey_hint"] = cand.get("citekey_hint") or ""
                cand = live
                verified_cnt += 1
            time.sleep(0.15)
        status, _rec = lib.upsert_entry(
            data,
            cand,
            extra_tags=extra_tags,
            extra_projects=extra_projects,
            added_by=args.added_by or "lab-administrator",
        )
        if status == "added":
            added += 1
        else:
            updated += 1

    lib.save(data)
    print(
        f"Imported {len(parsed)} Mendeley entries from {src.name}: "
        f"{added} added, {updated} merged/updated, {verified_cnt} verified via DOI."
    )
    return 0


def _score_entry_against_tokens(e: Dict[str, Any], tokens: List[str]) -> Tuple[int, float]:
    title_toks = re.findall(r"[a-z0-9]+", str(e.get("title") or "").lower())
    tag_toks = re.findall(
        r"[a-z0-9]+",
        " ".join((e.get("tags") or []) + (e.get("projects") or [])).lower(),
    )
    auth_toks = re.findall(
        r"[a-z0-9]+",
        f"{e.get('citekey') or ''} {' '.join(e.get('authors') or [])}".lower(),
    )
    note_toks = re.findall(r"[a-z0-9]+", str(e.get("notes") or "").lower())
    meta_toks = re.findall(
        r"[a-z0-9]+",
        f"{e.get('journal') or ''} {e.get('year') or ''} {e.get('doi') or ''} {e.get('pmid') or ''}".lower(),
    )

    def _has_prefix(field_toks: List[str], qt: str) -> bool:
        stem = qt[:5] if len(qt) >= 6 else qt
        return any(ft.startswith(stem) or qt in ft for ft in field_toks)

    matched_toks = 0
    score = 0.0
    for qt in tokens:
        hit_any = False
        if _has_prefix(title_toks, qt):
            score += 4.0
            hit_any = True
        if _has_prefix(tag_toks, qt):
            score += 3.5
            hit_any = True
        if _has_prefix(auth_toks, qt):
            score += 3.0
            hit_any = True
        if _has_prefix(note_toks, qt):
            score += 2.0
            hit_any = True
        if _has_prefix(meta_toks, qt):
            score += 1.5
            hit_any = True
        if hit_any:
            matched_toks += 1

    if matched_toks > 0:
        if e.get("verified"):
            score += 1.0
        if e.get("pdf_path"):
            score += 0.5
    return matched_toks, score


def _format_compact(e: Dict[str, Any]) -> str:
    badge = "VERIFIED" if e.get("verified") else "CHECK"
    authors = e.get("authors") or []
    first = _split_author_name(authors[0])[0] if authors else "Anon"
    et_al = " et al." if len(authors) > 1 else ""
    yr = e.get("year") or "n.d."
    doi = e.get("doi") or "-"
    title = _clean_text(e.get("title") or "")[:90]
    return f"{e.get('citekey', '')} | {badge} | {first}{et_al} ({yr}) | {doi} | {title}"


def cmd_search(lib: LabLibrary, args: argparse.Namespace) -> int:
    data = lib.load()
    entries = data.get("entries") or []
    tag_f = _normalize_tag(args.tag or "")
    proj_f = _normalize_tag(args.project or "")

    filtered_pool: List[Dict[str, Any]] = []
    for e in entries:
        if args.verified_only and not e.get("verified"):
            continue
        if tag_f and tag_f not in (e.get("tags") or []) and tag_f not in (e.get("projects") or []):
            continue
        if proj_f and proj_f not in (e.get("projects") or []) and proj_f not in (e.get("tags") or []):
            continue
        filtered_pool.append(e)

    # Batch multi-item lookup (--batch "citekey1,10.1186/...,Levell 2026")
    batch_raw = (getattr(args, "batch", "") or "").strip()
    if batch_raw:
        queries = [p.strip() for p in re.split(r"[,;\n]+", batch_raw) if p.strip()]
        by_key = {(e.get("citekey") or "").lower(): e for e in filtered_pool}
        by_doi = {_normalize_doi(e.get("doi") or "").lower(): e for e in filtered_pool if e.get("doi")}
        by_pmid = {_clean_text(e.get("pmid") or ""): e for e in filtered_pool if e.get("pmid")}

        batch_out: Dict[str, List[Dict[str, Any]]] = {}
        for item in queries:
            low = item.lower().lstrip("@")
            norm_d = _normalize_doi(item).lower()
            clean_p = re.sub(r"[^0-9]", "", item)
            if low in by_key:
                batch_out[item] = [by_key[low]]
                continue
            if norm_d and norm_d in by_doi:
                batch_out[item] = [by_doi[norm_d]]
                continue
            if len(clean_p) >= 6 and clean_p in by_pmid:
                batch_out[item] = [by_pmid[clean_p]]
                continue
            toks = [t for t in re.findall(r"[a-z0-9]+", low) if t not in STOPWORDS and len(t) >= 2]
            hits: List[Tuple[int, float, str, Dict[str, Any]]] = []
            for e in filtered_pool:
                mc, sc = _score_entry_against_tokens(e, toks)
                if mc > 0:
                    hits.append((mc, sc, str(e.get("year") or "0000"), e))
            if toks and any(h[0] == len(toks) for h in hits):
                hits = [h for h in hits if h[0] == len(toks)]
            hits.sort(key=lambda r: (r[0], r[1], r[2]), reverse=True)
            batch_out[item] = [h[3] for h in hits[:3]]

        if args.format == "json":
            print(json.dumps(batch_out, indent=2, ensure_ascii=False))
            return 0
        for q_item, q_hits in batch_out.items():
            if not q_hits:
                print(f"[MISS] {q_item}")
            else:
                for e in q_hits:
                    if args.format == "vancouver":
                        print(f"[HIT: {q_item}] {format_vancouver(e)}")
                    elif args.format == "compact":
                        print(f"[HIT: {q_item}] {_format_compact(e)}")
                    else:
                        print(f"[HIT: {q_item}] [{e['citekey']}] {format_vancouver(e)}")
        return 0

    any_raw = (getattr(args, "any_terms", "") or "").strip()
    q = (args.query or "").strip().lower()
    q_tokens = [
        tok for tok in re.findall(r"[a-z0-9]+", q)
        if tok not in STOPWORDS and len(tok) >= 2
    ]
    any_clauses: List[List[str]] = []
    if any_raw:
        for clause in re.split(r"[,|;]+", any_raw):
            ctoks = [t for t in re.findall(r"[a-z0-9]+", clause.lower()) if t not in STOPWORDS and len(t) >= 2]
            if ctoks:
                any_clauses.append(ctoks)

    scored: List[Tuple[int, float, str, Dict[str, Any]]] = []
    for e in filtered_pool:
        year_str = str(e.get("year") or "0000")
        if any_clauses:
            clause_hits = 0
            best_score = 0.0
            for ctoks in any_clauses:
                mc, sc = _score_entry_against_tokens(e, ctoks)
                if mc == len(ctoks):
                    clause_hits += 1
                    best_score += sc
            if clause_hits > 0:
                scored.append((clause_hits, best_score, year_str, e))
            continue

        if not q_tokens:
            bonus = (1.0 if e.get("verified") else 0.0) + (0.5 if e.get("pdf_path") else 0.0)
            scored.append((1, bonus, year_str, e))
            continue

        matched_toks, score = _score_entry_against_tokens(e, q_tokens)
        if matched_toks > 0:
            scored.append((matched_toks, score, year_str, e))

    # Prefer full query-token coverage for single AND queries (--query)
    if not any_clauses and q_tokens and any(cov == len(q_tokens) for cov, _, _, _ in scored):
        scored = [row for row in scored if row[0] == len(q_tokens)]

    scored.sort(key=lambda r: (r[0], r[1], r[2], str(r[3].get("citekey") or "")), reverse=True)
    matches = [r[3] for r in scored[: args.limit]]

    if args.format == "json":
        print(json.dumps(matches, indent=2, ensure_ascii=False))
        return 0
    if not matches:
        print("No matching references found in Brummie Lab Library.")
        return 0

    for idx, e in enumerate(matches, start=1):
        if args.format == "vancouver":
            print(f"{idx}. {format_vancouver(e)}")
        elif args.format == "apa":
            print(format_apa(e))
        elif args.format == "harvard":
            print(format_harvard(e))
        elif args.format == "compact":
            print(_format_compact(e))
        else:
            badge = "VERIFIED" if e.get("verified") else "CHECK"
            tags = ", ".join((e.get("projects") or []) + (e.get("tags") or []))
            print(f"[{e['citekey']}] ({badge}) {format_vancouver(e)}")
            if tags:
                print(f"    Tags/Projects: {tags}")
            if e.get("notes"):
                print(f"    Note: {e['notes']}")
    return 0


def cmd_cite(lib: LabLibrary, args: argparse.Namespace) -> int:
    data = lib.load()
    by_key = {e["citekey"]: e for e in (data.get("entries") or []) if e.get("citekey")}
    missing = [k for k in args.citekeys if k not in by_key]
    if missing:
        print(f"Missing citekeys in library: {', '.join(missing)}", file=sys.stderr)
        return 2

    style = args.style.lower()
    for idx, key in enumerate(args.citekeys, start=1):
        e = by_key[key]
        flag = "" if e.get("verified") else " [UNVERIFIED]"
        if style == "vancouver":
            print(f"{idx}. {format_vancouver(e)}{flag}")
        elif style == "apa":
            print(f"{format_apa(e)}{flag}")
        else:
            print(f"{format_harvard(e)}{flag}")
    return 0


def cmd_verify(lib: LabLibrary, args: argparse.Namespace) -> int:
    data = lib.load()
    upgraded = 0
    checked = 0
    for e in data.get("entries") or []:
        if e.get("verified") and not args.force:
            continue
        live = None
        if e.get("doi"):
            checked += 1
            live = fetch_crossref_doi(e["doi"]) or fetch_openalex_doi(e["doi"])
        elif e.get("pmid"):
            checked += 1
            live = fetch_pubmed_pmid(e["pmid"])
        if live:
            for k in (
                "title", "authors", "year", "journal", "journal_abbrev",
                "volume", "issue", "pages", "doi", "pmid", "url",
                "verified", "verification_source", "verified_at",
            ):
                if live.get(k):
                    e[k] = live[k]
            upgraded += 1
        if checked:
            time.sleep(0.15)
    lib.save(data)
    print(f"Verification complete: checked {checked} entries, verified {upgraded}.")
    return 0


def cmd_audit(lib: LabLibrary, args: argparse.Namespace) -> int:
    draft = Path(args.draft).expanduser().resolve()
    if not draft.is_file():
        print(f"Draft not found: {draft}", file=sys.stderr)
        return 2
    text = _read_draft_text(draft)
    data = lib.load()
    entries = data.get("entries") or []

    by_key = {e["citekey"].lower(): e for e in entries if e.get("citekey")}
    by_doi = {_normalize_doi(e.get("doi") or "").lower(): e for e in entries if e.get("doi")}
    surname_year: Dict[Tuple[str, str], Dict[str, Any]] = {}
    for e in entries:
        if e.get("authors") and e.get("year"):
            sn = _split_author_name(e["authors"][0])[0].lower()
            surname_year[(sn, str(e["year"]))] = e

    found_keys = sorted(set(re.findall(r"@([a-zA-Z0-9_\-]+)", text)))
    found_dois = sorted(set(d.rstrip(".,;)") for d in re.findall(r"\b10\.\d{4,9}/[^\s\"<>]+", text)))
    found_ay = sorted(
        set(
            re.findall(
                r"(?<![@A-Za-z])([A-Z][A-Za-z\-]+)(?:\s+et\s+al\.?)?(?:,\s*|\s+)\(?((?:19|20)\d{2})\)?",
                text,
            )
        )
    )

    matched = 0
    unmatched: List[str] = []
    unverified_hits: List[str] = []

    for k in found_keys:
        hit = by_key.get(k.lower())
        if hit:
            matched += 1
            if not hit.get("verified"):
                unverified_hits.append(f"@{k} (in library but unverified)")
        else:
            unmatched.append(f"@{k}")

    for d in found_dois:
        hit = by_doi.get(d.lower())
        if hit:
            matched += 1
            if not hit.get("verified"):
                unverified_hits.append(f"doi:{d} (in library but unverified)")
        else:
            unmatched.append(f"doi:{d}")

    for sn, yr in found_ay:
        if sn.lower() in ("january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december", "figure", "table", "section", "theme", "challenge", "spring", "autumn", "winter", "summer"):
            continue
        hit = surname_year.get((sn.lower(), yr))
        if hit:
            matched += 1
            if not hit.get("verified"):
                unverified_hits.append(f"{sn} ({yr}) (in library but unverified)")
        else:
            unmatched.append(f"{sn} ({yr})")

    # Also parse numbered Vancouver reference list entries and check year/vol/issue/pages against library.json
    ref_split = re.split(r"(?im)^#{1,3}\s+(?:references|bibliography)\b", text, maxsplit=1)
    vanc_entries: List[Tuple[int, str]] = []
    if len(ref_split) > 1:
        for line in ref_split[1].splitlines():
            rm = re.match(r"^\s*(\d{1,3})\.\s+(.+)$", line.strip())
            if rm:
                vanc_entries.append((int(rm.group(1)), rm.group(2).strip()))

    by_title_norm = {_normalize_title(e.get("title") or "")[:48]: e for e in entries if e.get("title") and len(_normalize_title(e.get("title") or "")) >= 20}
    vanc_matched = 0
    vanc_unmatched: List[str] = []
    vanc_mismatches: List[str] = []

    for rnum, rline in vanc_entries:
        hit: Optional[Dict[str, Any]] = None
        dm = re.search(r"\b(10\.\d{4,9}/[^\s\"<>]+)", rline)
        if dm:
            hit = by_doi.get(_normalize_doi(dm.group(1)).lower())
        if hit is None:
            norm_line = _normalize_title(rline)
            for tkey, cand in by_title_norm.items():
                if tkey and tkey in norm_line:
                    hit = cand
                    break
        if hit is None:
            # Fallback: first author surname + 4-digit year in Vancouver line
            ym = re.search(r"\b((?:19|20)\d{2})\b", rline)
            sm = re.match(r"^([A-Za-z\-]+)\s+[A-Z]{1,4}\b", rline)
            if ym and sm:
                hit = surname_year.get((sm.group(1).lower(), ym.group(1)))

        if hit is None:
            vanc_unmatched.append(f"Ref [{rnum}]: {rline[:75]}")
            continue

        vanc_matched += 1
        if not hit.get("verified"):
            unverified_hits.append(f"Ref [{rnum}] (@{hit['citekey']} unverified)")

        # Check year & vol(issue):pages metadata consistency against verified library record
        lib_year = str(hit.get("year") or "").strip()
        ym = re.search(r"\b((?:19|20)\d{2})\b", rline)
        if lib_year and ym and ym.group(1) != lib_year:
            vanc_mismatches.append(f"Ref [{rnum}] (@{hit['citekey']}): year '{ym.group(1)}' != library '{lib_year}'")
        vm = re.search(r";(\d+)(?:\(([^)]+)\))?(?::([A-Za-z0-9\-–]+))?", rline)
        if vm:
            d_vol, d_iss, d_pg = vm.group(1) or "", vm.group(2) or "", (vm.group(3) or "").replace("–", "-")
            l_vol = str(hit.get("volume") or "").strip()
            l_iss = str(hit.get("issue") or "").strip()
            l_pg = str(hit.get("pages") or "").strip().replace("–", "-")
            if l_vol and d_vol and d_vol != l_vol:
                vanc_mismatches.append(f"Ref [{rnum}] (@{hit['citekey']}): volume '{d_vol}' != library '{l_vol}'")
            if l_iss and d_iss and d_iss != l_iss:
                vanc_mismatches.append(f"Ref [{rnum}] (@{hit['citekey']}): issue '{d_iss}' != library '{l_iss}'")
            if l_pg and d_pg and d_pg != l_pg:
                vanc_mismatches.append(f"Ref [{rnum}] (@{hit['citekey']}): pages '{d_pg}' != library '{l_pg}'")

    print(f"Citation audit for {draft.name}:")
    print(f"  Matched in library:       {matched}")
    print(f"  Unverified library hits:  {len(unverified_hits)}")
    print(f"  Not yet in library:       {len(unmatched)}")
    if vanc_entries:
        print(
            f"  Vancouver refs parsed:    {len(vanc_entries)} "
            f"({vanc_matched} library-matched, {len(vanc_mismatches)} metadata mismatch(es))"
        )
    if vanc_mismatches:
        print("  Vancouver metadata mismatches against library.json:")
        for item in vanc_mismatches[:20]:
            print(f"    - {item}")
    if vanc_unmatched:
        print("  Vancouver refs not matched in library:")
        for item in vanc_unmatched[:20]:
            print(f"    - {item}")
    if unverified_hits:
        print("  Needs verification:")
        for item in unverified_hits[:20]:
            print(f"    - {item}")
    if unmatched:
        print("  Missing from library (ask Lab Administrator to verify & add):")
        for item in unmatched[:25]:
            print(f"    - {item}")
    return 2 if (args.strict and (vanc_mismatches or unverified_hits)) else 0


def cmd_ingest(lib: LabLibrary, args: argparse.Namespace) -> int:
    """Batch-ingest DOIs or PMIDs from a plain text file (one per line, optional '| note')."""
    src = Path(args.file).expanduser().resolve()
    if not src.is_file():
        print(f"File not found: {src}", file=sys.stderr)
        return 2

    data = lib.load()
    extra_tags = _parse_tags_arg(args.tags)
    extra_projects = _parse_tags_arg(args.project)
    added = 0
    updated = 0
    failed: List[str] = []

    for raw_line in src.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "|" in line:
            ident, note = [p.strip() for p in line.split("|", 1)]
        else:
            ident, note = line, ""

        cand: Optional[Dict[str, Any]] = None
        if re.match(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)?10\.\d{4,9}/", ident, re.IGNORECASE):
            clean_doi = _normalize_doi(ident)
            if args.offline:
                cand = {"doi": clean_doi, "title": note or clean_doi, "verified": False, "verification_source": "batch-offline"}
            else:
                cand = fetch_crossref_doi(clean_doi) or fetch_openalex_doi(clean_doi)
        elif re.match(r"^(?:pmid:\s*)?\d{6,9}$", ident, re.IGNORECASE):
            clean_pmid = re.sub(r"[^0-9]", "", ident)
            if args.offline:
                cand = {"pmid": clean_pmid, "title": note or f"PMID {clean_pmid}", "verified": False, "verification_source": "batch-offline"}
            else:
                cand = fetch_pubmed_pmid(clean_pmid)

        if not cand:
            failed.append(ident)
            continue
        if note and not cand.get("notes"):
            cand["notes"] = note
        status, _rec = lib.upsert_entry(
            data,
            cand,
            extra_tags=extra_tags,
            extra_projects=extra_projects,
            added_by=args.added_by or "lab-administrator",
        )
        if status == "added":
            added += 1
        else:
            updated += 1
        if not args.offline:
            time.sleep(0.12)

    lib.save(data)
    print(f"Batch ingest complete: {added} added, {updated} merged/updated, {len(failed)} unresolved.")
    if failed:
        print(f"  Unresolved: {', '.join(failed[:10])}")
    return 0


def cmd_update(lib: LabLibrary, args: argparse.Namespace) -> int:
    """Patch metadata fields or tags on an existing library entry by citekey."""
    data = lib.load()
    entries: List[Dict[str, Any]] = data.get("entries") or []
    target_key = args.citekey.strip().lower()
    hit = next((e for e in entries if (e.get("citekey") or "").lower() == target_key), None)
    if hit is None:
        print(f"Citekey not found in library: {args.citekey}", file=sys.stderr)
        return 2

    changed: List[str] = []
    scalar_fields = (
        ("year", args.year),
        ("title", args.title),
        ("journal", args.journal),
        ("journal_abbrev", args.journal_abbrev),
        ("volume", args.volume),
        ("issue", args.issue),
        ("pages", args.pages),
        ("pmid", args.pmid),
        ("url", args.url),
        ("notes", args.notes),
    )
    for field, val in scalar_fields:
        if val is not None:
            hit[field] = _clean_text(val)
            changed.append(f"{field}={hit[field]!r}")

    if args.doi is not None:
        hit["doi"] = _normalize_doi(args.doi)
        changed.append(f"doi={hit['doi']!r}")

    if args.add_tags:
        cur_tags = hit.setdefault("tags", [])
        for t in _parse_tags_arg(args.add_tags):
            if t not in cur_tags:
                cur_tags.append(t)
                changed.append(f"+tag:{t}")

    if args.remove_tags:
        rem = set(_parse_tags_arg(args.remove_tags))
        before = list(hit.get("tags") or [])
        hit["tags"] = [t for t in before if t not in rem]
        for t in sorted(rem & set(before)):
            changed.append(f"-tag:{t}")

    if args.add_projects:
        cur_proj = hit.setdefault("projects", [])
        for p in _parse_tags_arg(args.add_projects):
            if p not in cur_proj:
                cur_proj.append(p)
                changed.append(f"+project:{p}")

    if args.rename_key:
        new_key = re.sub(r"[^a-zA-Z0-9_\-]", "", args.rename_key.strip())
        if not new_key:
            print("Invalid --rename-key value.", file=sys.stderr)
            return 2
        if any(e is not hit and (e.get("citekey") or "").lower() == new_key.lower() for e in entries):
            print(f"Target citekey already exists: {new_key}", file=sys.stderr)
            return 2
        old_key = hit.get("citekey")
        hit["citekey"] = new_key
        changed.append(f"citekey:{old_key}->{new_key}")

    if not changed:
        print(f"No changes requested for {hit.get('citekey')}.")
        return 0

    lib.save(data)
    print(f"[UPDATED] {hit['citekey']} ({', '.join(changed)})")
    print(f"  {format_vancouver(hit)}")
    return 0


def cmd_stats(lib: LabLibrary, _args: argparse.Namespace) -> int:
    data = lib.load()
    entries = data.get("entries") or []
    verified = sum(1 for e in entries if e.get("verified"))
    pdfs = 0
    for e in entries:
        rp = e.get("pdf_path")
        if not rp:
            continue
        try:
            if Path(rp).is_file():
                pdfs += 1
        except OSError:
            pdfs += 1
    tags = sorted({t for e in entries for t in (e.get("tags") or [])})
    projects = sorted({p for e in entries for p in (e.get("projects") or [])})
    print(f"Library dir: {lib.lib_dir}")
    print(f"Total refs:  {len(entries)} ({verified} verified, {pdfs} linked PDFs)")
    print(f"Projects:    {', '.join(projects) if projects else '(none yet)'}")
    print(f"Tags:        {', '.join(tags[:20]) if tags else '(none yet)'}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Brummie Researcher Lab shared reference library CLI")
    p.add_argument("--library-dir", help="Override library directory (default: ~/.gemini/brummie-lab-library)")
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("init", help="Initialise the shared personal reference library")

    p_add = sub.add_parser("add", help="Add & verify a paper by DOI, PMID, or manual metadata")
    p_add.add_argument("--doi")
    p_add.add_argument("--pmid")
    p_add.add_argument("--title")
    p_add.add_argument("--authors", help="Semicolon-separated authors, e.g. 'Smith, John; Patel, Priya'")
    p_add.add_argument("--year")
    p_add.add_argument("--journal")
    p_add.add_argument("--journal-abbrev")
    p_add.add_argument("--tags", help="Comma-separated topic tags")
    p_add.add_argument("--project", help="Comma-separated project slugs")
    p_add.add_argument("--notes")
    p_add.add_argument("--pdf", help="Optional path to local PDF file")
    p_add.add_argument("--added-by", default="lab-administrator")

    p_imp = sub.add_parser("import-mendeley", help="Import a Mendeley .ris or .bib export")
    p_imp.add_argument("file", help="Path to Mendeley .ris or .bib file")
    p_imp.add_argument("--tags", help="Extra comma-separated tags for imported papers")
    p_imp.add_argument("--project", help="Project slug for imported papers")
    p_imp.add_argument("--verify", action="store_true", help="Verify imported DOIs online via CrossRef/OpenAlex")
    p_imp.add_argument("--added-by", default="lab-administrator")

    p_s = sub.add_parser("search", help="Search the shared reference library (supports AND --query, OR --any, and --batch lookup)")
    p_s.add_argument("--query", "-q", default="")
    p_s.add_argument("--any", dest="any_terms", default="", help="Comma- or pipe-separated OR terms (e.g. 'Redthread,Navigator,Glasgow,COVID')")
    p_s.add_argument("--batch", default="", help="Comma-separated batch lookup of citekeys, DOIs, PMIDs, or 'Author Year' queries")
    p_s.add_argument("--tag", default="")
    p_s.add_argument("--project", default="")
    p_s.add_argument("--verified-only", action="store_true")
    p_s.add_argument("--limit", type=int, default=20)
    p_s.add_argument("--format", choices=["summary", "compact", "json", "vancouver", "apa", "harvard"], default="summary")

    p_c = sub.add_parser("cite", help="Format specific citekeys in Vancouver, APA 7th, or Harvard style")
    p_c.add_argument("citekeys", nargs="+")
    p_c.add_argument("--style", choices=["vancouver", "apa", "harvard"], default="vancouver")

    p_v = sub.add_parser("verify", help="Verify unverified library entries against CrossRef/OpenAlex/PubMed")
    p_v.add_argument("--force", action="store_true")

    p_a = sub.add_parser("audit", help="Audit citations & Vancouver reference lists in a .md, .txt, or .docx draft against the library")
    p_a.add_argument("draft", help="Path to draft manuscript or brief")
    p_a.add_argument("--strict", action="store_true", help="Exit 2 if Vancouver metadata mismatches or unverified hits are found")

    p_ing = sub.add_parser("ingest", help="Batch-ingest verified DOIs/PMIDs from a text file (one per line, optional '| note')")
    p_ing.add_argument("file", help="Path to text file listing DOIs or PMIDs")
    p_ing.add_argument("--tags", help="Comma-separated topic tags")
    p_ing.add_argument("--project", help="Project slug")
    p_ing.add_argument("--added-by", default="lab-administrator")
    p_ing.add_argument("--offline", action="store_true", help="Store without live lookup (for testing/offline staging)")

    p_u = sub.add_parser("update", help="Patch metadata fields, tags, or citekey on an existing entry")
    p_u.add_argument("citekey", help="Existing citekey to update")
    p_u.add_argument("--year")
    p_u.add_argument("--title")
    p_u.add_argument("--journal")
    p_u.add_argument("--journal-abbrev")
    p_u.add_argument("--volume")
    p_u.add_argument("--issue")
    p_u.add_argument("--pages")
    p_u.add_argument("--doi")
    p_u.add_argument("--pmid")
    p_u.add_argument("--url")
    p_u.add_argument("--notes")
    p_u.add_argument("--add-tags", help="Comma-separated topic tags to add")
    p_u.add_argument("--remove-tags", help="Comma-separated topic tags to remove")
    p_u.add_argument("--add-projects", help="Comma-separated project slugs to add")
    p_u.add_argument("--rename-key", help="Optional new citekey")

    sub.add_parser("stats", help="Show reference library summary statistics")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    lib = LabLibrary(resolve_library_dir(args.library_dir))
    dispatch = {
        "init": cmd_init,
        "add": cmd_add,
        "update": cmd_update,
        "import-mendeley": cmd_import_mendeley,
        "ingest": cmd_ingest,
        "search": cmd_search,
        "cite": cmd_cite,
        "verify": cmd_verify,
        "audit": cmd_audit,
        "stats": cmd_stats,
    }
    return dispatch[args.command](lib, args)


if __name__ == "__main__":
    raise SystemExit(main())
