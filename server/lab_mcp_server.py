#!/usr/bin/env python3
"""Zero-dependency Python 3 MCP App server for Brummie Researcher Lab.

Serves:
  - Resource: ui://brummie-lab/app.html (single-file pixel-art animated lab UI)
  - Tool: open_lab (aux_pane + global entrypoints, callable by PI or user)
  - Tool: get_lab_state (app-only polling tool returning live agent & comms state)
  - Tool: clear_lab_log (app-only helper to clear local activity history)

Reads live telemetry from PLUGIN_DATA/events.jsonl and enriches it by recursively
walking Antigravity conversation trees (supporting both direct 1-level Brummie Lab
delegations and deep multi-level /teamwork runs) to map every subagent onto its
matching lab desk and capture all inter-agent messages and replies.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple


PLUGIN_ROOT = Path(__file__).resolve().parent.parent
APP_URI = "ui://brummie-lab/app.html"
SERVER_NAME = "brummie-researcher-lab"
SERVER_VERSION = "2.0.0"

_LIB_SCRIPTS_DIR = str(PLUGIN_ROOT / "skills" / "lab-reference-library" / "scripts")
if _LIB_SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _LIB_SCRIPTS_DIR)

try:
    import lab_library as _lab_lib  # type: ignore[import-not-found]
except Exception:
    _lab_lib = None

SPECIALISTS: List[Dict[str, Any]] = [
    {
        "id": "peer-reviewer",
        "name": "Peer Reviewer #2",
        "short": "Peer Reviewer #2",
        "accent": "#F43F5E",
        "wing": "Publishing & Governance Wing",
        "skills": ["peer-review-and-rebuttal"],
        "specialty": "Reviewer #2 critique, bias audits & rebuttal tables",
    },
    {
        "id": "academic-editor",
        "name": "Academic Editor",
        "short": "Academic Editor",
        "accent": "#3B82F6",
        "wing": "Publishing & Governance Wing",
        "skills": ["word-manuscript-prep", "lab-reference-library", "uk-grant-and-impact"],
        "specialty": "Prose polish, Word .docx & Vancouver refs",
    },
    {
        "id": "lab-administrator",
        "name": "Lab Administrator",
        "short": "Lab Administrator",
        "accent": "#F59E0B",
        "wing": "Publishing & Governance Wing",
        "skills": ["lab-reference-library", "research-workspace-icm", "uk-grant-and-impact", "ppie-pirit-protocol"],
        "specialty": "Timelines, ethics, GDPR, reference library & packs",
    },
    {
        "id": "qualitative-researcher",
        "name": "Qualitative Researcher",
        "short": "Qualitative Researcher",
        "accent": "#A78BFA",
        "wing": "Community & Triangulation Wing",
        "skills": ["qualitative-analysis-sop"],
        "specialty": "Thematic & framework analysis, COREQ/SRQR",
    },
    {
        "id": "scientific-figure-designer",
        "name": "Scientific Figure Designer",
        "short": "Scientific Figure Designer",
        "accent": "#FB923C",
        "wing": "Visualisation Hub",
        "skills": ["scientific-figure-generator"],
        "specialty": "Publication plots, PRISMA/DAGs & joint displays",
    },
    {
        "id": "ppie-officer",
        "name": "PPIE Officer",
        "short": "PPIE Officer",
        "accent": "#EC4899",
        "wing": "Community & Triangulation Wing",
        "skills": ["ppie-pirit-protocol", "uk-grant-and-impact"],
        "specialty": "Patient & public involvement, real-world impact & GRIPP2",
    },
    {
        "id": "public-health-reviewer",
        "name": "Public Health & Systematic Reviewer",
        "short": "Public Health & Systematic Reviewer",
        "accent": "#14B8A6",
        "wing": "Empirical & Policy Wing",
        "skills": ["systematic-review-protocol", "lab-reference-library", "uk-grant-and-impact"],
        "specialty": "Epidemiology, inequalities, PRISMA 2020, RoB & GRADE",
    },
    {
        "id": "economist",
        "name": "Economist",
        "short": "Economist",
        "accent": "#FBBF24",
        "wing": "Empirical & Policy Wing",
        "skills": ["policy-impact-evaluation", "uk-grant-and-impact"],
        "specialty": "DiD, PSM, IV/RDD & HM Treasury Green Book CBA",
    },
    {
        "id": "quantitative-statistician",
        "name": "Quantitative & Statistician",
        "short": "Quantitative & Statistician",
        "accent": "#10B981",
        "wing": "Empirical & Policy Wing",
        "skills": ["quant-stats-pipeline"],
        "specialty": "Data pipelines, Table 1, SAPs, DAGs, models & MICE",
    },
    {
        "id": "mixed-methods-researcher",
        "name": "Mixed Methods Researcher",
        "short": "Mixed Methods Researcher",
        "accent": "#06B6D4",
        "wing": "Community & Triangulation Wing",
        "skills": ["mixed-methods-triangulation"],
        "specialty": "Quant + qual triangulation, joint displays & GRAMMS",
    },
    # --- Floor 2: Comms Studio ---
    {
        "id": "comms-manager",
        "name": "Comms Manager",
        "short": "Comms Manager",
        "accent": "#F97316",
        "floor": 2,
        "department": "comms",
        "wing": "Comms Studio Hub",
        "skills": ["comms-brand-studio"],
        "specialty": "Campaign strategy, Brand Kits, carousels & branded posts",
    },
    {
        "id": "web-newsletter-designer",
        "name": "Web & Newsletter Designer",
        "short": "Web & Newsletter",
        "accent": "#38BDF8",
        "floor": 2,
        "department": "comms",
        "wing": "Digital & Web Desk",
        "skills": ["html-newsletter-and-web", "comms-brand-studio"],
        "specialty": "Brevo inline-CSS newsletters, web apps & dark-mode previews",
    },
    {
        "id": "video-reels-producer",
        "name": "Video & Reels Producer",
        "short": "Video & Reels",
        "accent": "#E879F9",
        "floor": 2,
        "department": "comms",
        "wing": "Production Set",
        "skills": ["video-reels-pipeline", "comms-brand-studio"],
        "specialty": "Hooks/scripts, 4-stage reel-machine edits, Remotion & FFmpeg",
    },
    {
        "id": "fact-language-checker",
        "name": "Fact & Language Checker",
        "short": "Fact & Language",
        "accent": "#22C55E",
        "floor": 2,
        "department": "comms",
        "wing": "Editorial QA Desk",
        "skills": ["comms-fact-language-audit", "lab-reference-library"],
        "specialty": "T1-T4 claim verification, Words Matter audit & safeguarding QA",
    },
]

SPECIALIST_IDS = {s["id"] for s in SPECIALISTS}

UUID_RE = re.compile(
    r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"
)
SENDER_RE = re.compile(r"sender=([0-9a-fA-F-]{36})")
CONTENT_RE = re.compile(r"content=(.+)$", re.DOTALL)

DELIVERABLE_EXTS = {
    ".docx", ".pdf", ".md", ".txt", ".csv", ".tsv", ".xlsx", ".xls",
    ".png", ".svg", ".jpg", ".jpeg", ".webp", ".html", ".css", ".srt",
    ".mp4", ".mov", ".py", ".r", ".do", ".bib",
}
INTERNAL_FILE_NAMES = {
    "PEERS.md", "ORIGINAL_REQUEST.md", "SPEC.md", "BRIEFING.md",
    "progress.md", "prompt_draft.md", "GATE_RESULT.md", "handoff.md", "SKILL.md",
}
ABS_FILE_RE = re.compile(
    r"(?:/[A-Za-z0-9._@+\-/]+\.(?:docx|pdf|md|txt|csv|tsv|xlsx|xls|png|svg|jpg|jpeg|webp|html|css|srt|mp4|mov|py|R|r|do|bib))(?=$|[^A-Za-z0-9_])"
)
QUOTED_ABS_FILE_RE = re.compile(
    r"[\"'`](/[^\"'`\n]+\.(?:docx|pdf|md|txt|csv|tsv|xlsx|xls|png|svg|jpg|jpeg|webp|html|css|srt|mp4|mov|py|R|r|do|bib))[\"'`]"
)


def _extract_file_paths(text: str) -> List[str]:
    """Extract individual deliverable file paths from commands or prose without merging space-separated args."""
    if not text:
        return []
    found: List[str] = []
    seen: Set[str] = set()
    for pat in (QUOTED_ABS_FILE_RE, ABS_FILE_RE):
        for m in pat.findall(text):
            if m not in seen:
                seen.add(m)
                found.append(m)
    return found


GENERIC_SUBFOLDERS = {
    "ideas", "review", "drafts", "analysis", "figures", "tables", "outputs",
    "scripts", "bid", "data", "docs", "reports", "deliverables",
    "00_admin", "01_protocol", "02_data_raw", "03_code", "04_outputs",
    "05_manuscript_docx", "06_submission",
    "01_briefs", "02_drafts", "03_review", "04_approved_renders",
}


def _normalize_model_tier(raw: Any) -> str:
    m = str(raw or "").strip().lower()
    if not m:
        return ""
    if m == "flash_lite" or "lite" in m:
        return "lite"
    if "flash" in m:
        return "flash"
    if m == "pro":
        return "pro"
    if m == "inherit":
        return "full"
    return m


def _extract_project_and_subfolder(resolved: Path) -> Tuple[str, str]:
    """Derive a human-readable project folder name and optional subfolder."""
    parts = resolved.parts
    # Group Antigravity brain scratch files cleanly under a neutral bucket
    if "brain" in parts and "scratch" in parts:
        return "session-scratch", ""
    parent = resolved.parent
    pname = parent.name
    if pname.lower() in GENERIC_SUBFOLDERS and parent.parent.name not in ("", "/", "scratch", "tmp"):
        return parent.parent.name, pname
    if pname in ("scratch", "tmp", "Desktop", "Documents"):
        return pname, ""
    return pname or "workspace", ""


def _classify_file_kind(ext: str) -> str:
    e = ext.lower()
    if e in (".docx", ".pdf", ".html"):
        return "report"
    if e in (".png", ".svg", ".jpg", ".jpeg", ".webp", ".mp4", ".mov"):
        return "figure"
    if e in (".csv", ".tsv", ".xlsx", ".xls"):
        return "data"
    if e in (".py", ".r", ".do", ".css"):
        return "code"
    return "draft"


def _is_user_deliverable_path(raw_path: str) -> Optional[Path]:
    if not raw_path:
        return None
    cleaned = raw_path.strip().strip("`'\"()[]<>,.;:")
    if not cleaned.startswith("/"):
        return None
    if "/.system_generated/" in cleaned or "/.agents/teamwork/" in cleaned or "/node_modules/" in cleaned:
        return None
    if "/.gemini/config/plugins/" in cleaned or "/.gemini/antigravity/builtin/" in cleaned:
        return None
    p = Path(cleaned)
    if p.name in INTERNAL_FILE_NAMES or p.name.startswith("teamwork_prompt_"):
        return None
    if p.suffix.lower() not in DELIVERABLE_EXTS:
        return None
    try:
        resolved = p.resolve()
        if resolved.is_file():
            return resolved
    except Exception:
        return None
    return None


def _truncate(text: Any, limit: int = 240) -> str:
    if text is None:
        return ""
    s = str(text).strip()
    if len(s) <= limit:
        return s
    return s[: limit - 1].rstrip() + "…"


def _unwrap_arg(val: Any) -> Any:
    """Compact transcript.jsonl sometimes JSON-encodes individual arg values as strings."""
    if isinstance(val, str):
        s = val.strip()
        if (s.startswith('"') and s.endswith('"')) or (s.startswith("{") and s.endswith("}")) or (
            s.startswith("[") and s.endswith("]")
        ):
            try:
                return json.loads(s)
            except Exception:
                return val
    return val


def _parse_iso_ts(ts_str: Optional[str]) -> float:
    if not ts_str:
        return 0.0
    try:
        s = ts_str.replace("Z", "+00:00")
        return datetime.fromisoformat(s).timestamp()
    except Exception:
        return 0.0


def _resolve_desk(type_name: str, role: str = "", prompt: str = "") -> str:
    """Map a direct lab specialist OR nested /teamwork / helper subagent to a lab desk."""
    t = (type_name or "").strip().lower()
    if t in SPECIALIST_IDS:
        return t
    # Backwards-compatible aliases for legacy specialist IDs in older transcripts
    if t in ("statistician", "quantitative-researcher", "quant-statistician"):
        return "quantitative-statistician"
    if t in ("systematic-reviewer", "public-health-specialist"):
        return "public-health-reviewer"
    if t in ("ppie", "ppi", "ppie-officer"):
        return "ppie-officer"
    if t in ("mixed-methods", "mixed-methods-researcher"):
        return "mixed-methods-researcher"

    if t in ("pi", "teamwork", "teamwork_orchestrator", "coordinator"):
        return "pi"
    if t in ("research",):
        return "public-health-reviewer"

    # Smart role/prompt routing BEFORE generic teamwork_* defaults so academic Teamwork roles
    # (e.g. Fact & Grounding Challenger, Thesis Spec & Evidence Miner, Discussion Writer, Word QA Verifier)
    # illuminate their true specialist desks instead of colliding onto a single fallback desk.
    role_low = (role or "").lower()
    haystack = f"{role or ''} {(prompt or '')[:220]}".lower()
    if any(k in haystack for k in ("fact-language", "fact & language", "fact & grounding", "fact check", "grounding challenger", "language check", "words matter", "language_audit", "safeguarding gate")):
        return "fact-language-checker"
    if any(k in haystack for k in ("reel", "remotion", "reel-machine", "storyboard", "video edit", "hookscore", "srt")):
        return "video-reels-producer"
    if any(k in haystack for k in ("brevo", "newsletter", "web app", "landing page", "microsite", "html email")):
        return "web-newsletter-designer"
    if any(k in haystack for k in ("comms manager", "brand kit", "carousel", "social post", "campaign brief")):
        return "comms-manager"
    if any(k in haystack for k in ("ppie", "public involvement", "patient involvement", "co-production", "lay summary", "engagement")):
        return "ppie-officer"
    if any(k in haystack for k in ("mixed method", "triangulat", "joint display", "gramms", "mmat", "meta-inference")):
        return "mixed-methods-researcher"
    if any(k in haystack for k in ("figure", "plot", "chart", "svg", "diagram", "visual")):
        return "scientific-figure-designer"
    if any(k in role_low for k in ("peer reviewer", "reviewer #2", "spec auditor")):
        return "peer-reviewer"
    if any(k in role_low for k in ("evidence miner", "literature miner", "thesis spec")):
        return "public-health-reviewer"
    if any(k in role_low for k in ("word qa", "citation", "verifier")) and t == "teamwork_test_writer":
        return "lab-administrator"
    if any(
        k in haystack
        for k in ("discussion writer", "synthesis writer", "chapter writer", "docx", "word", "ooxml", "report", "manuscript", "prose", "editor", "vancouver", "citation")
    ):
        return "academic-editor"
    if any(
        k in haystack
        for k in ("did", "difference-in-differences", "psm", "green book", "cba", "econom", "policy impact")
    ):
        return "economist"
    if any(k in haystack for k in ("qualitative", "thematic", "interview", "framework analysis")):
        return "qualitative-researcher"
    if any(k in haystack for k in ("prisma", "systematic review", "pubmed", "screening", "meta-analysis", "public health", "epidemiol", "imd", "inequalit", "violence")):
        return "public-health-reviewer"

    # Generic teamwork_* defaults when no domain role keywords matched
    if t in ("teamwork_interviewer", "teamwork_spec_miner"):
        return "lab-administrator"
    if t in ("teamwork_spec_reviewer", "teamwork_reviewer", "teamwork_challenger"):
        return "peer-reviewer"
    if t in ("teamwork_test_writer",):
        return "quantitative-statistician"
    if any(k in haystack for k in ("review", "audit", "challenge", "critique")):
        return "peer-reviewer"
    if any(k in haystack for k in ("spec", "admin", "schedule", "ethics", "gdpr")):
        return "lab-administrator"
    return "quantitative-statistician"


def _tool_activity_label(tool_name: str, args: Dict[str, Any]) -> str:
    name = (tool_name or "").lower()
    if name == "invoke_subagent":
        target = args.get("role") or args.get("type_name") or "specialist"
        return f"Delegating to {_truncate(target, 28)}"
    if name == "send_message":
        return "Sending message"
    if name == "run_command":
        summary = args.get("summary") or "Running analysis"
        return _truncate(summary, 42)
    if name == "read_file":
        fn = args.get("file") or "file"
        return f"Reading {fn}"
    if name in ("write_file", "edit_file"):
        fn = args.get("file") or "file"
        return f"Editing {fn}"
    if name == "search_web":
        q = args.get("query") or "literature"
        return f"Searching: {_truncate(q, 30)}"
    if name == "run_workflow":
        return "Running workflow"
    if "open_lab" in name:
        return "Updating lab view"
    return f"Using {tool_name}" if tool_name else "Working"


class LabStateEngine:
    """Combines hook event logs with recursive Antigravity transcript inspection."""

    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.events_path = self.data_dir / "events.jsonl"
        self.sessions_path = self.data_dir / "sessions.json"
        self.meta_path = self.data_dir / "lab_meta.json"
        self._transcript_cache: Dict[str, Tuple[float, int, Dict[str, Any]]] = {}
        self._library_cache: Optional[Tuple[str, float, int, Dict[str, Any]]] = None
        self._allowed_files: Set[str] = set()
        self._allowed_urls: Set[str] = set()

    def _load_brands_snapshot(self) -> List[Dict[str, Any]]:
        """Dynamically load local Brand Kits from ~/.gemini/brummie-lab-comms/brands/ (zero hardcoded handles)."""
        env_dir = os.environ.get("BRUMMIE_COMMS_DIR", "").strip()
        comms_dir = Path(env_dir).expanduser() if env_dir else (Path.home() / ".gemini" / "brummie-lab-comms")
        brands_dir = comms_dir / "brands"
        files: List[Path] = []
        if brands_dir.is_dir():
            try:
                files = sorted(p for p in brands_dir.glob("*.json") if p.is_file())
            except OSError:
                files = []
        template_path = PLUGIN_ROOT / "skills" / "comms-brand-studio" / "templates" / "example-brand.json"
        if not files and template_path.is_file():
            files = [template_path]

        out: List[Dict[str, Any]] = []
        for f in files[:24]:
            try:
                d = json.loads(f.read_text(encoding="utf-8"))
                pal = d.get("palette") or {}
                out.append(
                    {
                        "slug": str(d.get("slug") or f.stem),
                        "display_name": str(d.get("display_name") or f.stem),
                        "handle": str(d.get("handle") or ""),
                        "strictness": str(d.get("evidence_strictness") or "brand-accurate"),
                        "primary": str(pal.get("primary") or "#0F3D5E"),
                        "secondary": str(pal.get("secondary") or "#14B8A6"),
                        "accent": str(pal.get("accent") or "#F59E0B"),
                        "platform": str((d.get("brevo_compliance") or {}).get("platform") or "brevo"),
                        "rulepacks": list(d.get("domain_rulepacks") or []),
                        "remotion_licensed": bool((d.get("tool_workspaces") or {}).get("remotion_licensed", False)),
                        "source": "template" if f == template_path else "local",
                    }
                )
            except Exception:
                continue
        return out

    def _load_library_snapshot(self) -> Dict[str, Any]:
        """Read ~/.gemini/brummie-lab-library/library.json (cached by mtime & size)."""
        env_dir = os.environ.get("BRUMMIE_LAB_LIBRARY_DIR")
        lib_dir = Path(env_dir).expanduser().resolve() if env_dir else (Path.home() / ".gemini" / "brummie-lab-library")
        json_path = lib_dir / "library.json"
        empty = {
            "dir": str(lib_dir),
            "total": 0,
            "verified": 0,
            "projects": [],
            "tags": [],
            "entries": [],
        }
        if not json_path.is_file():
            return empty
        try:
            st = json_path.stat()
            if (
                self._library_cache
                and self._library_cache[0] == str(json_path)
                and self._library_cache[1] == st.st_mtime
                and self._library_cache[2] == st.st_size
            ):
                cached = self._library_cache[3]
                for e in cached.get("entries", []):
                    if e.get("pdf_path"):
                        self._allowed_files.add(e["pdf_path"])
                    if e.get("web_url"):
                        self._allowed_urls.add(e["web_url"])
                return cached
            raw = json.loads(json_path.read_text(encoding="utf-8"))
            raw_entries = raw.get("entries") if isinstance(raw, dict) else []
            if not isinstance(raw_entries, list):
                return empty
        except Exception:
            return empty

        projects_set: Set[str] = set()
        tag_counts: Dict[str, int] = {}
        verified_count = 0
        out_entries: List[Dict[str, Any]] = []

        for e in raw_entries:
            if not isinstance(e, dict):
                continue
            is_ver = bool(e.get("verified", False))
            if is_ver:
                verified_count += 1
            e_projs = [str(p) for p in (e.get("projects") or []) if p]
            e_tags = [str(t) for t in (e.get("tags") or []) if t]
            projects_set.update(e_projs)
            for t in e_tags:
                tag_counts[t] = tag_counts.get(t, 0) + 1

            pdf_valid = ""
            raw_pdf = str(e.get("pdf_path") or "").strip()
            if raw_pdf:
                try:
                    rp = Path(raw_pdf).expanduser().resolve()
                    if rp.is_file():
                        pdf_valid = str(rp)
                        self._allowed_files.add(pdf_valid)
                except Exception:
                    pass

            if _lab_lib is not None:
                vanc = _lab_lib.format_vancouver(e)
                apa = _lab_lib.format_apa(e)
            else:
                vanc = f"{e.get('title', 'Untitled')} ({e.get('year', '')})"
                apa = vanc

            doi_val = str(e.get("doi") or "").strip()
            pmid_val = str(e.get("pmid") or "").strip()
            raw_url = str(e.get("url") or "").strip()
            if doi_val:
                web_url = f"https://doi.org/{doi_val}"
            elif pmid_val:
                web_url = f"https://pubmed.ncbi.nlm.nih.gov/{pmid_val}/"
            elif raw_url.lower().startswith(("http://", "https://")):
                web_url = raw_url
            else:
                web_url = ""
            if web_url:
                self._allowed_urls.add(web_url)

            out_entries.append(
                {
                    "citekey": str(e.get("citekey") or ""),
                    "title": str(e.get("title") or "Untitled"),
                    "authors": list(e.get("authors") or [])[:8],
                    "year": str(e.get("year") or ""),
                    "journal": str(e.get("journal_abbrev") or e.get("journal") or ""),
                    "doi": doi_val,
                    "pmid": pmid_val,
                    "url": raw_url,
                    "web_url": web_url,
                    "tags": e_tags,
                    "projects": e_projs,
                    "verified": is_ver,
                    "notes": _truncate(e.get("notes") or "", 220),
                    "pdf_path": pdf_valid,
                    "added_by": str(e.get("added_by") or "lab-administrator"),
                    "vancouver": vanc,
                    "apa": apa,
                }
            )

        out_entries.sort(key=lambda x: (x["year"] or "0000", x["citekey"]), reverse=True)
        top_tags = [t for t, _cnt in sorted(tag_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:40]]
        snap = {
            "dir": str(lib_dir),
            "total": len(out_entries),
            "verified": verified_count,
            "projects": sorted(projects_set),
            "tags": top_tags,
            "entries": out_entries[:1500],
        }
        try:
            st = json_path.stat()
            self._library_cache = (str(json_path), st.st_mtime, st.st_size, snap)
        except Exception:
            pass
        return snap

    def load_meta(self) -> Dict[str, Any]:
        if self.meta_path.exists():
            try:
                data = json.loads(self.meta_path.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    return data
            except Exception:
                pass
        return {}

    def save_meta(self, patch: Dict[str, Any]) -> Dict[str, Any]:
        meta = self.load_meta()
        meta.update({k: v for k, v in patch.items() if v is not None})
        meta["updated_at"] = round(time.time(), 3)
        tmp = self.meta_path.with_suffix(".tmp")
        try:
            tmp.write_text(json.dumps(meta, separators=(",", ":")), encoding="utf-8")
            tmp.replace(self.meta_path)
        except Exception:
            pass
        return meta

    def clear_log(self) -> None:
        for p in (self.events_path, self.sessions_path):
            try:
                if p.exists():
                    p.unlink()
            except Exception:
                pass
        self._transcript_cache.clear()

    def _read_events(self) -> List[Dict[str, Any]]:
        if not self.events_path.exists():
            return []
        events: List[Dict[str, Any]] = []
        try:
            with self.events_path.open("r", encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        obj = json.loads(line)
                        if isinstance(obj, dict):
                            events.append(obj)
                    except Exception:
                        continue
        except Exception:
            return []
        return events[-1200:]

    def _read_sessions_index(self) -> Dict[str, Dict[str, Any]]:
        if not self.sessions_path.exists():
            return {}
        try:
            data = json.loads(self.sessions_path.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}

    def _parse_transcript(self, transcript_path: str) -> Dict[str, Any]:
        """Parse a transcript.jsonl or transcript_full.jsonl for direct child links & replies."""
        if not transcript_path:
            return {"subagents": {}, "replies": [], "title": ""}
        p = Path(transcript_path)
        try:
            if not p.exists() or not p.is_file():
                return {"subagents": {}, "replies": [], "title": ""}
            st = p.stat()
            cached = self._transcript_cache.get(transcript_path)
            if cached and cached[0] == st.st_mtime and cached[1] == st.st_size:
                return cached[2]
        except OSError:
            return {"subagents": {}, "replies": [], "title": ""}

        subagents: Dict[str, Dict[str, Any]] = {}
        replies: List[Dict[str, Any]] = []
        written_files: List[str] = []
        library_ops: List[Dict[str, Any]] = []
        pending_invokes: List[Dict[str, Any]] = []
        title = ""

        try:
            with p.open("r", encoding="utf-8", errors="replace") as fh:
                for idx, raw_line in enumerate(fh):
                    raw_line = raw_line.strip()
                    if not raw_line:
                        continue
                    try:
                        row = json.loads(raw_line)
                    except Exception:
                        continue
                    if not isinstance(row, dict):
                        continue

                    ts = _parse_iso_ts(row.get("created_at"))
                    rtype = row.get("type") or ""
                    source = row.get("source") or ""

                    if rtype == "USER_INPUT" and not title:
                        content = str(row.get("content") or "")
                        m = re.search(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", content, re.DOTALL)
                        if m:
                            title = _truncate(m.group(1).replace("\n", " "), 72)

                    if rtype == "PLANNER_RESPONSE":
                        for tc in row.get("tool_calls") or []:
                            if not isinstance(tc, dict):
                                continue
                            tc_name = str(tc.get("name") or "")
                            targs = tc.get("args") or {}
                            if tc_name == "invoke_subagent":
                                type_name = str(_unwrap_arg(targs.get("TypeName")) or "")
                                role = str(_unwrap_arg(targs.get("Role")) or type_name)
                                prompt = str(_unwrap_arg(targs.get("Prompt")) or "")
                                model_tier = _normalize_model_tier(_unwrap_arg(targs.get("Model")) or "inherit")
                                pending_invokes.append(
                                    {
                                        "type_name": type_name,
                                        "role": role,
                                        "prompt": _truncate(prompt, 3200),
                                        "model_tier": model_tier,
                                        "ts": ts,
                                    }
                                )
                            elif tc_name in ("write_file", "edit_file"):
                                fpath = str(_unwrap_arg(targs.get("Path") or targs.get("path")) or "")
                                if fpath:
                                    written_files.append(fpath)
                            elif tc_name == "run_command":
                                cmd = str(_unwrap_arg(targs.get("CommandLine") or "") or "")
                                for fm in _extract_file_paths(cmd):
                                    written_files.append(fm)
                                if "lab_library.py" in cmd:
                                    op_m = re.search(
                                        r"lab_library\.py\S*\s+(?:--library-dir\s+\S+\s+)?(add|import-mendeley|ingest|search|cite|verify|audit|init|stats)",
                                        cmd,
                                    )
                                    op = op_m.group(1) if op_m else "search"
                                    library_ops.append({"id": f"tr-lib-{idx}-{len(library_ops)}", "ts": ts, "op": op})
                            elif tc_name == "send_message":
                                mtxt = str(_unwrap_arg(targs.get("Message") or targs.get("message")) or "")
                                for fm in _extract_file_paths(mtxt):
                                    written_files.append(fm)

                    elif rtype == "GENERIC" and pending_invokes:
                        content = str(row.get("content") or "")
                        if "conversationid" in content.lower() or "created the following subagent" in content.lower():
                            uuids = UUID_RE.findall(content)
                            if uuids:
                                child_id = uuids[0]
                                inv = pending_invokes.pop(0)
                                subagents[child_id] = {
                                    "conversation_id": child_id,
                                    "type_name": inv["type_name"],
                                    "role": inv["role"],
                                    "prompt": inv["prompt"],
                                    "model_tier": inv.get("model_tier") or "full",
                                    "started_at": inv["ts"] or ts,
                                }

                    elif rtype == "SYSTEM_MESSAGE" or source == "SYSTEM":
                        content = str(row.get("content") or "")
                        sm = SENDER_RE.search(content)
                        if sm:
                            sender_id = sm.group(1)
                            cm = CONTENT_RE.search(content)
                            body = cm.group(1) if cm else content
                            body = re.sub(r"</SYSTEM_MESSAGE>.*", "", body, flags=re.DOTALL).strip()
                            if body:
                                replies.append(
                                    {
                                        "id": f"tr-rep-{idx}-{len(replies)}",
                                        "ts": ts,
                                        "sender_cid": sender_id,
                                        "text": _truncate(body, 3200),
                                    }
                                )
        except Exception:
            pass

        result = {
            "subagents": subagents,
            "replies": replies[-120:],
            "written_files": written_files[-400:],
            "library_ops": library_ops[-40:],
            "title": title,
        }
        try:
            st = p.stat()
            self._transcript_cache[transcript_path] = (st.st_mtime, st.st_size, result)
        except Exception:
            pass
        return result

    def build_snapshot(self, requested_session_id: Optional[str] = None) -> Dict[str, Any]:
        now = time.time()
        events = self._read_events()
        sessions_idx = self._read_sessions_index()
        meta = self.load_meta()

        # 1. Build complete multi-level parent -> child graph from BOTH transcripts and live events.jsonl
        child_to_parent: Dict[str, str] = {}
        node_info: Dict[str, Dict[str, Any]] = {}
        parsed_by_conv: Dict[str, Dict[str, Any]] = {}

        # Pass A: parse transcripts for every tracked conversation
        for cid, srec in sessions_idx.items():
            tpath = srec.get("transcript_path") or ""
            if tpath:
                parsed = self._parse_transcript(tpath)
                parsed_by_conv[cid] = parsed
                for child_id, cinfo in parsed["subagents"].items():
                    child_to_parent[child_id] = cid
                    desk = _resolve_desk(
                        cinfo.get("type_name", ""),
                        cinfo.get("role", ""),
                        cinfo.get("prompt", ""),
                    )
                    node_info[child_id] = {
                        **cinfo,
                        "parent_id": cid,
                        "desk_id": desk,
                    }

        # Pass B: pair invoke_subagent PostToolUse with SessionStart in events.jsonl
        # (catches live subagents within milliseconds before transcripts flush)
        pending_event_invokes: List[Dict[str, Any]] = []
        for ev in events:
            ev_type = ev.get("event") or ""
            cid = ev.get("conversation_id") or ""
            ts = float(ev.get("ts") or 0)
            if ev_type == "PostToolUse" and ev.get("tool_name") == "invoke_subagent":
                targs = ev.get("args") or {}
                pending_event_invokes.append(
                    {
                        "parent_id": cid,
                        "ts": ts,
                        "type_name": str(targs.get("type_name") or ""),
                        "role": str(targs.get("role") or targs.get("type_name") or ""),
                        "prompt": str(targs.get("prompt") or ""),
                        "model_tier": _normalize_model_tier(targs.get("model") or "inherit"),
                    }
                )
            elif ev_type == "SessionStart" and cid:
                # Match earliest pending invoke within [-0.5s, +3.0s]
                matched_idx = None
                for i, inv in enumerate(pending_event_invokes):
                    if inv["parent_id"] != cid and -0.5 <= (ts - inv["ts"]) <= 3.0:
                        matched_idx = i
                        break
                if matched_idx is not None:
                    inv = pending_event_invokes.pop(matched_idx)
                    if cid not in child_to_parent:
                        child_to_parent[cid] = inv["parent_id"]
                    if cid not in node_info:
                        desk = _resolve_desk(inv["type_name"], inv["role"], inv["prompt"])
                        node_info[cid] = {
                            "conversation_id": cid,
                            "parent_id": inv["parent_id"],
                            "type_name": inv["type_name"],
                            "role": inv["role"],
                            "prompt": inv["prompt"],
                            "model_tier": inv.get("model_tier") or "full",
                            "started_at": inv["ts"],
                            "desk_id": desk,
                        }

        def find_root(cid: str) -> str:
            seen: Set[str] = set()
            cur = cid
            while cur in child_to_parent and cur not in seen:
                seen.add(cur)
                cur = child_to_parent[cur]
            return cur

        # Group all descendants under their top-level root conversation
        root_descendants: Dict[str, Set[str]] = {}
        all_cids: Set[str] = set(sessions_idx.keys()) | set(child_to_parent.keys()) | set(child_to_parent.values())
        for cid in all_cids:
            root_id = find_root(cid)
            root_descendants.setdefault(root_id, set())
            if cid != root_id:
                root_descendants[root_id].add(cid)

        # Build top-level parent session list (subagents never clutter the picker!)
        parent_sessions: List[Dict[str, Any]] = []
        for root_id, descs in root_descendants.items():
            srec = sessions_idx.get(root_id) or {}
            parsed = parsed_by_conv.get(root_id, {})
            # Latest activity across root + all descendants
            latest_ts = float(srec.get("last_seen", 0))
            for dcid in descs:
                latest_ts = max(latest_ts, float((sessions_idx.get(dcid) or {}).get("last_seen", 0)))

            title = (
                (meta.get("session_title") if meta.get("conversation_id") == root_id else "")
                or parsed.get("title")
                or srec.get("last_user_input")
                or f"Session {root_id[:8]}"
            )
            parent_sessions.append(
                {
                    "id": root_id,
                    "title": _truncate(title, 64),
                    "last_seen": latest_ts,
                    "subagent_count": len(descs),
                }
            )

        parent_sessions.sort(key=lambda s: s["last_seen"], reverse=True)

        active_session_id = requested_session_id or ""
        if active_session_id and active_session_id in child_to_parent:
            active_session_id = find_root(active_session_id)
        if not active_session_id or active_session_id not in {s["id"] for s in parent_sessions}:
            active_session_id = parent_sessions[0]["id"] if parent_sessions else ""

        # Prepare fresh agent state map (PI + 14 specialists across Floor 1 & Floor 2)
        agents_state: Dict[str, Dict[str, Any]] = {
            "pi": {
                "id": "pi",
                "name": "Principal Investigator",
                "short": "PI",
                "accent": "#38BDF8",
                "floor": 1,
                "department": "research",
                "wing": "Central Hub",
                "skills": ["uk-grant-and-impact"],
                "specialty": "Lab Coordinator & Synthesis (illingani.co.uk)",
                "status": "idle",
                "activity": "Ready to coordinate",
                "role": "Principal Investigator",
                "model_tier": "full",
                "current_task": meta.get("active_focus") or "",
                "last_ts": 0.0,
                "message_count": 0,
                "tools_used": [],
            }
        }
        for spec in SPECIALISTS:
            agents_state[spec["id"]] = {
                "id": spec["id"],
                "name": spec["name"],
                "short": spec["short"],
                "accent": spec["accent"],
                "floor": int(spec.get("floor", 1)),
                "department": str(spec.get("department", "research")),
                "wing": spec["wing"],
                "skills": list(spec["skills"]),
                "specialty": spec["specialty"],
                "status": "idle",
                "activity": "At station",
                "role": spec["name"],
                "model_tier": "",
                "current_task": "",
                "last_ts": 0.0,
                "message_count": 0,
                "tools_used": [],
            }

        comms: List[Dict[str, Any]] = []
        files_by_path: Dict[str, Dict[str, Any]] = {}

        def register_file(raw_path: str, agent_id: str) -> None:
            resolved = _is_user_deliverable_path(raw_path)
            if not resolved:
                return
            key = str(resolved)
            self._allowed_files.add(key)
            if key in files_by_path:
                # Prefer specialist attribution over generic PI attribution
                if files_by_path[key]["agent_id"] == "pi" and agent_id != "pi":
                    ag = agents_state.get(agent_id)
                    files_by_path[key]["agent_id"] = agent_id
                    files_by_path[key]["agent_name"] = ag["name"] if ag else agent_id
                return
            try:
                st_f = resolved.stat()
                size = st_f.st_size
                mtime = round(st_f.st_mtime, 2)
            except Exception:
                size = 0
                mtime = 0.0
            ag = agents_state.get(agent_id) or agents_state["pi"]
            ext = resolved.suffix.lower()
            project, subfolder = _extract_project_and_subfolder(resolved)
            low_path = key.lower()
            comms_subfolders = {"01_briefs", "02_drafts", "03_review", "04_approved_renders"}
            is_comms = (
                ag.get("department") == "comms"
                or subfolder.lower() in comms_subfolders
                or any(k in low_path for k in ("carousel", "brevo", "newsletter", "_slide_", "reel_script", "campaign"))
            )
            files_by_path[key] = {
                "path": key,
                "name": resolved.name,
                "ext": ext,
                "kind": _classify_file_kind(ext),
                "department": "comms" if is_comms else "research",
                "size": size,
                "mtime": mtime,
                "project": project,
                "subfolder": subfolder,
                "agent_id": ag["id"],
                "agent_name": ag["name"],
                "accent": ag["accent"],
            }

        if active_session_id:
            tree_cids: Set[str] = {active_session_id} | root_descendants.get(active_session_id, set())

            def desk_for_cid(cid: str) -> str:
                if cid == active_session_id:
                    return "pi"
                info = node_info.get(cid)
                if info and info.get("desk_id") in agents_state:
                    return str(info["desk_id"])
                return "pi"

            def label_for_cid(cid: str) -> str:
                if cid == active_session_id:
                    return "PI"
                info = node_info.get(cid)
                if info:
                    return str(info.get("role") or info.get("type_name") or info.get("desk_id") or "Agent")
                return "PI"

            # Seed specialist tasks & roles from discovered tree nodes
            for cid in tree_cids:
                if cid == active_session_id:
                    continue
                info = node_info.get(cid)
                if not info:
                    continue
                desk = desk_for_cid(cid)
                st = agents_state[desk]
                if info.get("role"):
                    st["role"] = info["role"]
                if info.get("prompt"):
                    st["current_task"] = info["prompt"]
                if info.get("model_tier"):
                    st["model_tier"] = info["model_tier"]
                started = float(info.get("started_at") or 0)
                if started:
                    st["last_ts"] = max(st["last_ts"], started)

            seen_msg_keys: Set[Tuple[str, str, str]] = set()

            def record_comm(
                msg_id: str,
                ts: float,
                from_desk: str,
                from_label: str,
                to_desk: str,
                to_label: str,
                kind: str,
                text: str,
                model_tier: str = "",
            ) -> None:
                # Skip noisy internal PI -> PI status relays so specialist handoffs stay front and centre
                if from_desk == "pi" and to_desk == "pi":
                    return
                key = (from_desk, to_desk, (text or "")[:48])
                if key in seen_msg_keys:
                    return
                seen_msg_keys.add(key)
                comms.append(
                    {
                        "id": msg_id,
                        "ts": ts,
                        "from": from_desk,
                        "from_label": from_label,
                        "to": to_desk,
                        "to_label": to_label,
                        "kind": kind,
                        "model_tier": model_tier,
                        "text": _truncate(text, 220),
                        "full_text": _truncate(text, 3200),
                    }
                )
                if from_desk in agents_state:
                    agents_state[from_desk]["message_count"] += 1
                    agents_state[from_desk]["last_ts"] = max(agents_state[from_desk]["last_ts"], ts)
                if to_desk in agents_state:
                    agents_state[to_desk]["message_count"] += 1
                    agents_state[to_desk]["last_ts"] = max(agents_state[to_desk]["last_ts"], ts)

            # Layer live hook events across the ENTIRE recursive tree in chronological order
            for idx, ev in enumerate(events):
                cid = ev.get("conversation_id") or ""
                if cid not in tree_cids:
                    continue
                ts = float(ev.get("ts") or 0)
                ev_type = ev.get("event") or ""
                actor_desk = desk_for_cid(cid)
                actor_label = label_for_cid(cid)
                st = agents_state[actor_desk]
                st["last_ts"] = max(st["last_ts"], ts)

                if ev_type == "PreInvocation":
                    if now - ts < 120:
                        st["status"] = "working"
                        st["activity"] = "Coordinating…" if actor_desk == "pi" else f"{actor_label}: thinking…"
                elif ev_type == "Stop":
                    fully_idle = bool(ev.get("fully_idle", True))
                    age = now - ts
                    if actor_desk == "pi":
                        st["status"] = "idle" if fully_idle else "working"
                        st["activity"] = "Awaiting team" if not fully_idle else "Turn complete"
                    else:
                        if fully_idle:
                            st["status"] = "done" if age < 90 else "idle"
                            st["activity"] = f"{actor_label}: done"
                elif ev_type == "PostToolUse":
                    tname = ev.get("tool_name") or ""
                    targs = ev.get("args") or {}
                    label = _tool_activity_label(tname, targs)
                    if label not in st["tools_used"]:
                        st["tools_used"] = (st["tools_used"] + [label])[-6:]

                    if now - ts < 120:
                        st["status"] = "working"
                        st["activity"] = label

                    if tname in ("write_file", "edit_file") and targs.get("path"):
                        register_file(str(targs["path"]), actor_desk)
                    elif tname == "run_command":
                        for cp in targs.get("paths") or []:
                            register_file(str(cp), actor_desk)
                        lop_name = str(targs.get("library_op") or "")
                        if lop_name:
                            is_write = lop_name in ("add", "import-mendeley", "ingest", "verify", "init")
                            record_comm(
                                f"hk-lib-{idx}",
                                ts,
                                actor_desk if is_write else "library",
                                actor_label if is_write else "Lab Library",
                                "library" if is_write else actor_desk,
                                "Lab Library" if is_write else actor_label,
                                "library",
                                f"Filed/verified references ({lop_name})"
                                if is_write
                                else f"Queried verified references ({lop_name})",
                                st.get("model_tier") or "",
                            )

                    if tname == "invoke_subagent":
                        target_type = str(targs.get("type_name") or "")
                        role_txt = str(targs.get("role") or target_type)
                        prompt_txt = str(targs.get("prompt") or "")
                        model_tier = _normalize_model_tier(targs.get("model") or "inherit")
                        target_desk = _resolve_desk(target_type, role_txt, prompt_txt)

                        if target_desk in agents_state and target_desk != "pi":
                            tst = agents_state[target_desk]
                            tst["role"] = role_txt or tst["name"]
                            tst["current_task"] = prompt_txt
                            if model_tier:
                                tst["model_tier"] = model_tier
                            if now - ts < 180 and tst["status"] != "done":
                                tst["status"] = "working"
                                tst["activity"] = f"{role_txt}: starting…"
                            tst["last_ts"] = max(tst["last_ts"], ts)

                        for fm in _extract_file_paths(prompt_txt):
                            register_file(fm, target_desk if target_desk in agents_state else actor_desk)

                        record_comm(
                            f"hk-inv-{idx}",
                            ts,
                            actor_desk,
                            actor_label,
                            target_desk,
                            role_txt or target_desk,
                            "delegate",
                            prompt_txt,
                            model_tier,
                        )

                    elif tname == "send_message":
                        recip_cid = str(targs.get("recipient") or "")
                        msg_txt = str(targs.get("message") or "")
                        target_desk = desk_for_cid(recip_cid)
                        target_label = label_for_cid(recip_cid)
                        kind = "reply" if target_desk == "pi" and actor_desk != "pi" else "message"

                        if kind == "reply" and actor_desk != "pi":
                            st["status"] = "done" if (now - ts < 120) else "idle"
                            st["activity"] = f"{actor_label}: reported back"

                        for fm in _extract_file_paths(msg_txt):
                            register_file(fm, actor_desk)

                        record_comm(
                            f"hk-msg-{idx}",
                            ts,
                            actor_desk,
                            actor_label,
                            target_desk,
                            target_label,
                            kind,
                            msg_txt,
                            st.get("model_tier") or "",
                        )

            # Supplement with any transcript-only replies & written files
            for cid in tree_cids:
                parsed = parsed_by_conv.get(cid)
                if not parsed:
                    continue
                recip_desk = desk_for_cid(cid)
                recip_label = label_for_cid(cid)
                for wf in parsed.get("written_files", []):
                    register_file(wf, recip_desk)
                for lop in parsed.get("library_ops", []):
                    op = lop.get("op") or "search"
                    is_write = op in ("add", "import-mendeley", "ingest", "verify", "init")
                    record_comm(
                        f"{cid[:6]}-{lop['id']}",
                        float(lop.get("ts") or 0),
                        recip_desk if is_write else "library",
                        recip_label if is_write else "Lab Library",
                        "library" if is_write else recip_desk,
                        "Lab Library" if is_write else recip_label,
                        "library",
                        f"Filed/verified references ({op})" if is_write else f"Queried verified references ({op})",
                        agents_state.get(recip_desk, {}).get("model_tier") or "",
                    )
                for rep in parsed.get("replies", []):
                    scid = rep.get("sender_cid", "")
                    if scid not in tree_cids:
                        continue
                    src_desk = desk_for_cid(scid)
                    src_label = label_for_cid(scid)
                    rep_txt = rep.get("text", "")
                    for fm in _extract_file_paths(rep_txt):
                        register_file(fm, src_desk)
                    record_comm(
                        f"{cid[:6]}-{rep['id']}",
                        float(rep.get("ts") or 0),
                        src_desk,
                        src_label,
                        recip_desk,
                        recip_label,
                        "reply" if recip_desk == "pi" else "message",
                        rep_txt,
                        agents_state.get(src_desk, {}).get("model_tier") or "",
                    )

        # Age out stale "working" indicators if no activity for > 3 minutes
        for aid, st in agents_state.items():
            if st["status"] == "working" and st["last_ts"] and (now - st["last_ts"] > 180):
                st["status"] = "idle"
                st["activity"] = "At station" if aid != "pi" else "Ready to coordinate"

        comms.sort(key=lambda m: float(m.get("ts") or 0))
        comms = comms[-100:]

        active_count = sum(
            1 for aid, st in agents_state.items() if aid != "pi" and st["status"] == "working"
        )
        floor1_active = sum(
            1 for aid, st in agents_state.items()
            if aid != "pi" and st.get("floor", 1) == 1 and st["status"] == "working"
        )
        floor2_active = sum(
            1 for aid, st in agents_state.items()
            if st.get("floor", 1) == 2 and st["status"] == "working"
        )
        done_count = sum(
            1 for aid, st in agents_state.items() if aid != "pi" and st["status"] == "done"
        )

        # Auto-discover programmatically rendered sibling outputs inside touched project folders
        # (e.g. 1080x1350 carousel PNGs, Brevo preview HTMLs, figures, or Word exports created by scripts)
        auto_subfolders = {
            "04_approved_renders": "comms-manager",
            "03_review": "fact-language-checker",
            "02_drafts": "comms-manager",
            "01_briefs": "comms-manager",
            "figures": "scientific-figure-designer",
            "05_manuscript_docx": "academic-editor",
            "outputs": "quantitative-statistician",
        }
        touched_roots: Set[Path] = set()
        for fpath_str in list(files_by_path.keys()):
            try:
                fp = Path(fpath_str)
                par = fp.parent
                if par.name.lower() in GENERIC_SUBFOLDERS and par.parent.name not in ("", "/", "scratch", "tmp"):
                    touched_roots.add(par.parent)
                elif par.name not in ("", "/", "scratch", "tmp", "Desktop", "Documents"):
                    touched_roots.add(par)
            except Exception:
                continue

        for root_dir in list(touched_roots)[:8]:
            for sub_name, default_ag in auto_subfolders.items():
                sub_dir = root_dir / sub_name
                try:
                    if not sub_dir.is_dir():
                        continue
                    children = sorted(
                        (p for p in sub_dir.iterdir() if p.is_file()),
                        key=lambda p: p.stat().st_mtime,
                        reverse=True,
                    )
                except OSError:
                    continue
                for child in children[:24]:
                    if child.name.startswith(".") or child.suffix.lower() not in DELIVERABLE_EXTS:
                        continue
                    # Skip helper scripts inside drafts when already rendering deliverables
                    if sub_name == "02_drafts" and child.suffix.lower() in (".py", ".swift"):
                        continue
                    ag_pick = default_ag
                    if sub_name == "04_approved_renders" and child.suffix.lower() == ".html":
                        ag_pick = "web-newsletter-designer"
                    elif sub_name == "04_approved_renders" and child.suffix.lower() in (".mp4", ".mov", ".srt"):
                        ag_pick = "video-reels-producer"
                    register_file(str(child), ag_pick)

        kind_rank = {"report": 0, "figure": 1, "draft": 2, "data": 3, "code": 4}
        files_list = sorted(
            files_by_path.values(),
            key=lambda f: (kind_rank.get(f["kind"], 5), -float(f.get("mtime", 0))),
        )[:120]

        library_snap = self._load_library_snapshot()
        brands_snap = self._load_brands_snapshot()

        return {
            "server_time": round(now, 3),
            "active_session_id": active_session_id,
            "session_title": meta.get("session_title") or (
                next((s["title"] for s in parent_sessions if s["id"] == active_session_id), "Brummie Researcher Lab")
            ),
            "active_focus": meta.get("active_focus") or "",
            "sessions": parent_sessions[:12],
            "stats": {
                "active_specialists": active_count,
                "floor1_active": floor1_active,
                "floor2_active": floor2_active,
                "completed_specialists": done_count,
                "total_specialists": len(SPECIALISTS),
                "total_messages": len(comms),
            },
            "agents": list(agents_state.values()),
            "messages": comms,
            "files": files_list,
            "library": library_snap,
            "brands": brands_snap,
        }

    def open_allowed_file(self, raw_path: str, reveal: bool = False) -> Dict[str, Any]:
        if not raw_path:
            return {"ok": False, "error": "Missing file path."}
        if not self._allowed_files:
            self.build_snapshot()
        try:
            resolved = Path(raw_path).resolve()
        except Exception:
            return {"ok": False, "error": "Invalid file path."}
        key = str(resolved)
        if key not in self._allowed_files:
            # Refresh once in case file was just created
            self.build_snapshot()
        if key not in self._allowed_files:
            return {"ok": False, "error": "File is not in the active lab session deliverables."}
        if not resolved.is_file():
            return {"ok": False, "error": "File no longer exists on disk."}

        try:
            if sys.platform == "darwin":
                cmd = ["open", "-R", key] if reveal else ["open", key]
                subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            elif sys.platform.startswith("win"):
                if reveal:
                    subprocess.Popen(["explorer", f"/select,{key}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                else:
                    os.startfile(key)  # type: ignore[attr-defined]
            else:
                target = str(resolved.parent) if reveal else key
                subprocess.Popen(["xdg-open", target], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return {"ok": True, "path": key, "mode": "reveal" if reveal else "open"}
        except Exception as exc:
            return {"ok": False, "error": f"Could not open file: {exc}"}

    def open_allowed_url(self, raw_url: str) -> Dict[str, Any]:
        url = str(raw_url or "").strip()
        if not url or not url.lower().startswith(("http://", "https://")):
            return {"ok": False, "error": "Invalid HTTP(S) URL."}
        if not self._allowed_urls:
            self._load_library_snapshot()
        if url not in self._allowed_urls:
            self._library_cache = None
            self._load_library_snapshot()
        if url not in self._allowed_urls:
            return {"ok": False, "error": "URL is not in the shared Lab Reference Library."}
        try:
            if sys.platform == "darwin":
                subprocess.Popen(["open", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            elif sys.platform.startswith("win"):
                os.startfile(url)  # type: ignore[attr-defined]
            else:
                subprocess.Popen(["xdg-open", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return {"ok": True, "url": url}
        except Exception as exc:
            return {"ok": False, "error": f"Could not open URL: {exc}"}


def _read_app_html() -> str:
    override = os.environ.get("BRUMMIE_LAB_HTML")
    candidates = []
    if override:
        candidates.append(Path(override))
    candidates.append(PLUGIN_ROOT / "ui" / "dist" / "lab.html")
    for path in candidates:
        if path.exists() and path.is_file():
            return path.read_text(encoding="utf-8")
    return (
        "<!doctype html><html><body style='font-family:monospace;padding:24px;background:#0f172a;color:#e2e8f0'>"
        "<h2>Brummie Researcher Lab UI not built yet</h2>"
        "<p>Run <code>npm run build</code> inside <code>ui/</code> to compile <code>ui/dist/lab.html</code>.</p>"
        "</body></html>"
    )


class McpStdioServer:
    def __init__(self, engine: LabStateEngine) -> None:
        self.engine = engine

    def _send(self, msg: Dict[str, Any]) -> None:
        sys.stdout.write(json.dumps(msg, separators=(",", ":")) + "\n")
        sys.stdout.flush()

    def _result(self, req_id: Any, result: Dict[str, Any]) -> None:
        self._send({"jsonrpc": "2.0", "id": req_id, "result": result})

    def _error(self, req_id: Any, code: int, message: str) -> None:
        self._send({"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}})

    def _tools_list(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": "open_lab",
                "title": "Brummie Lab",
                "description": (
                    "Open or update the Brummie Researcher Lab live pixel-art visualiser in the side pane. "
                    "Call at the start of a multi-agent research session so the user can watch the PI and "
                    "specialist agents communicate in real time."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "session_title": {
                            "type": "string",
                            "description": "Optional short title for the current research session.",
                        },
                        "active_focus": {
                            "type": "string",
                            "description": "Optional brief description of what the lab is working on.",
                        },
                        "conversation_id": {
                            "type": "string",
                            "description": "Optional conversation ID to pin in the visualiser.",
                        },
                    },
                    "additionalProperties": False,
                },
                "_meta": {
                    "ui": {"resourceUri": APP_URI},
                    "com.google.antigravity/ui": {
                        "entrypoints": [
                            {"type": "aux_pane", "title": "Brummie Lab"},
                            {"type": "global", "title": "Brummie Lab"},
                        ]
                    },
                },
            },
            {
                "name": "get_lab_state",
                "title": "Get Lab State",
                "description": "App-only polling tool returning live Brummie Researcher Lab agent states and communications.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "session_id": {
                            "type": "string",
                            "description": "Optional conversation ID to inspect.",
                        }
                    },
                    "additionalProperties": False,
                },
                "_meta": {
                    "ui": {"visibility": ["app"]},
                },
            },
            {
                "name": "clear_lab_log",
                "title": "Clear Lab Log",
                "description": "App-only tool to clear locally recorded lab hook events.",
                "inputSchema": {
                    "type": "object",
                    "properties": {},
                    "additionalProperties": False,
                },
                "_meta": {
                    "ui": {"visibility": ["app"]},
                },
            },
            {
                "name": "open_lab_file",
                "title": "Open Lab File",
                "description": "App-only tool to open a recorded session report or reveal it in Finder/Explorer.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "Absolute path of a file generated in the active lab session.",
                        },
                        "reveal": {
                            "type": "boolean",
                            "description": "If true, reveal the file in Finder/Explorer instead of opening it.",
                        },
                    },
                    "required": ["path"],
                    "additionalProperties": False,
                },
                "_meta": {
                    "ui": {"visibility": ["app"]},
                },
            },
            {
                "name": "open_library_url",
                "title": "Open Library URL",
                "description": "App-only tool to open a verified DOI, PubMed, or publisher URL from the shared Lab Reference Library in the default browser.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "url": {
                            "type": "string",
                            "description": "HTTP(S) URL belonging to a reference in the shared Lab Library.",
                        }
                    },
                    "required": ["url"],
                    "additionalProperties": False,
                },
                "_meta": {
                    "ui": {"visibility": ["app"]},
                },
            },
        ]

    def handle_request(self, req: Dict[str, Any]) -> None:
        method = req.get("method")
        req_id = req.get("id")
        params = req.get("params") or {}

        if req_id is None:
            return

        if method == "initialize":
            client_version = params.get("protocolVersion") or "2025-03-26"
            self._result(
                req_id,
                {
                    "protocolVersion": client_version,
                    "capabilities": {
                        "tools": {"listChanged": False},
                        "resources": {"listChanged": False},
                    },
                    "serverInfo": {
                        "name": SERVER_NAME,
                        "version": SERVER_VERSION,
                    },
                },
            )
            return

        if method == "ping":
            self._result(req_id, {})
            return

        if method == "tools/list":
            self._result(req_id, {"tools": self._tools_list()})
            return

        if method == "tools/call":
            name = params.get("name")
            args = params.get("arguments") or {}
            if not isinstance(args, dict):
                args = {}

            if name == "open_lab":
                patch: Dict[str, Any] = {}
                if args.get("session_title"):
                    patch["session_title"] = _truncate(args["session_title"], 80)
                if args.get("active_focus"):
                    patch["active_focus"] = _truncate(args["active_focus"], 140)
                if args.get("conversation_id"):
                    patch["conversation_id"] = str(args["conversation_id"])
                if patch:
                    self.engine.save_meta(patch)

                snap = self.engine.build_snapshot(args.get("conversation_id"))
                stats = snap["stats"]
                summary = (
                    f"Brummie Researcher Lab live visualiser is open "
                    f"({stats['active_specialists']} active / {stats['total_specialists']} specialists, "
                    f"{stats['total_messages']} logged communications)."
                )
                self._result(
                    req_id,
                    {
                        "content": [{"type": "text", "text": summary}],
                        "structuredContent": snap,
                        "isError": False,
                    },
                )
                return

            if name == "get_lab_state":
                snap = self.engine.build_snapshot(args.get("session_id"))
                self._result(
                    req_id,
                    {
                        "content": [{"type": "text", "text": "ok"}],
                        "structuredContent": snap,
                        "isError": False,
                    },
                )
                return

            if name == "clear_lab_log":
                self.engine.clear_log()
                snap = self.engine.build_snapshot()
                self._result(
                    req_id,
                    {
                        "content": [{"type": "text", "text": "Cleared local lab log."}],
                        "structuredContent": snap,
                        "isError": False,
                    },
                )
                return

            if name == "open_lab_file":
                res = self.engine.open_allowed_file(
                    str(args.get("path") or ""),
                    bool(args.get("reveal", False)),
                )
                self._result(
                    req_id,
                    {
                        "content": [
                            {
                                "type": "text",
                                "text": "Opened file." if res.get("ok") else str(res.get("error") or "Error"),
                            }
                        ],
                        "structuredContent": res,
                        "isError": not bool(res.get("ok")),
                    },
                )
                return

            if name == "open_library_url":
                res = self.engine.open_allowed_url(str(args.get("url") or ""))
                self._result(
                    req_id,
                    {
                        "content": [
                            {
                                "type": "text",
                                "text": "Opened in browser." if res.get("ok") else str(res.get("error") or "Error"),
                            }
                        ],
                        "structuredContent": res,
                        "isError": not bool(res.get("ok")),
                    },
                )
                return

            self._error(req_id, -32602, f"Unknown tool: {name}")
            return

        if method == "resources/list":
            self._result(
                req_id,
                {
                    "resources": [
                        {
                            "uri": APP_URI,
                            "name": "Brummie Researcher Lab Visualiser",
                            "description": "Animated 2D pixel-art research lab showing real-time subagent collaboration.",
                            "mimeType": "text/html;profile=mcp-app",
                            "_meta": {"ui": {"prefersBorder": False}},
                        }
                    ]
                },
            )
            return

        if method == "resources/templates/list":
            self._result(req_id, {"resourceTemplates": []})
            return

        if method == "resources/read":
            uri = params.get("uri")
            if uri == APP_URI:
                html = _read_app_html()
                self._result(
                    req_id,
                    {
                        "contents": [
                            {
                                "uri": APP_URI,
                                "mimeType": "text/html;profile=mcp-app",
                                "text": html,
                                "_meta": {"ui": {"prefersBorder": False}},
                            }
                        ]
                    },
                )
                return
            self._error(req_id, -32602, f"Unknown resource URI: {uri}")
            return

        self._error(req_id, -32601, f"Method not found: {method}")

    def run(self) -> None:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                req = json.loads(line)
            except Exception:
                continue
            if isinstance(req, dict):
                try:
                    self.handle_request(req)
                except Exception as exc:
                    if req.get("id") is not None:
                        self._error(req.get("id"), -32603, f"Internal error: {exc}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Brummie Researcher Lab MCP App Server")
    parser.add_argument(
        "--data-dir",
        default=os.environ.get("PLUGIN_DATA") or str(PLUGIN_ROOT / ".lab_data"),
        help="Directory for persistent lab event logs.",
    )
    args = parser.parse_args()
    engine = LabStateEngine(Path(args.data_dir))
    McpStdioServer(engine).run()


if __name__ == "__main__":
    main()
