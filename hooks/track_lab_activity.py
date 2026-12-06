#!/usr/bin/env python3
"""Lightweight Antigravity lifecycle hook for Brummie Researcher Lab.

Appends subagent delegations, messages, and tool activity to PLUGIN_DATA/events.jsonl
so the Brummie Researcher Lab MCP App can animate live collaboration in real time.
Uses Python stdlib only so it runs quickly with zero dependencies.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List


MAX_LOG_BYTES = 2 * 1024 * 1024  # 2 MiB rotation cap
KEEP_TAIL_LINES = 600

_ABS_FILE_RE = re.compile(
    r"(?:/[A-Za-z0-9._@+\-/]+\.(?:docx|pdf|md|txt|csv|tsv|xlsx|xls|png|svg|jpg|jpeg|webp|html|css|srt|mp4|mov|py|R|r|do|bib))(?=$|[^A-Za-z0-9_])"
)
_QUOTED_FILE_RE = re.compile(
    r"[\"'`](/[^\"'`\n]+\.(?:docx|pdf|md|txt|csv|tsv|xlsx|xls|png|svg|jpg|jpeg|webp|html|css|srt|mp4|mov|py|R|r|do|bib))[\"'`]"
)
_LIB_OP_RE = re.compile(
    r"lab_library\.py\S*\s+(?:--library-dir\s+\S+\s+)?(add|import-mendeley|ingest|search|cite|verify|audit|init|stats)"
)


def _extract_cmd_paths(cmd: str) -> List[str]:
    found: List[str] = []
    for pat in (_QUOTED_FILE_RE, _ABS_FILE_RE):
        for p in pat.findall(cmd):
            if "/.gemini/config/plugins/" in p or "/.system_generated/" in p:
                continue
            if p not in found:
                found.append(p)
    return found[:6]


def _truncate(text: Any, limit: int = 240) -> str:
    if text is None:
        return ""
    s = str(text).strip()
    if len(s) <= limit:
        return s
    return s[: limit - 1].rstrip() + "…"


def _extract_args_summary(tool_name: str, args: Dict[str, Any]) -> Dict[str, Any]:
    if not isinstance(args, dict):
        return {}

    name = tool_name.lower()
    if name == "invoke_subagent":
        return {
            "type_name": str(args.get("TypeName") or args.get("type_name") or ""),
            "role": _truncate(args.get("Role") or args.get("role") or "", 80),
            "prompt": _truncate(args.get("Prompt") or args.get("prompt") or "", 2400),
            "model": str(args.get("Model") or "inherit"),
        }
    if name == "send_message":
        return {
            "recipient": str(args.get("Recipient") or args.get("recipient") or ""),
            "message": _truncate(args.get("Message") or args.get("message") or "", 2400),
        }
    if name == "manage_subagents":
        return {
            "action": str(args.get("Action") or ""),
            "conversation_ids": args.get("ConversationIds") or [],
        }
    if name == "run_command":
        cmd_line = str(args.get("CommandLine") or "")
        summary = args.get("toolSummary") or cmd_line
        out: Dict[str, Any] = {"summary": _truncate(summary, 120)}
        paths = _extract_cmd_paths(cmd_line)
        if paths:
            out["paths"] = paths
        if "lab_library.py" in cmd_line:
            m = _LIB_OP_RE.search(cmd_line)
            out["library_op"] = m.group(1) if m else "search"
        return out
    if name in ("read_file", "write_file", "edit_file"):
        path_val = str(args.get("Path") or args.get("path") or "")
        return {
            "file": os.path.basename(path_val) if path_val else "",
            "path": _truncate(path_val, 512) if path_val else "",
        }
    if name == "search_web":
        return {"query": _truncate(args.get("query") or "", 120)}
    if name == "run_workflow":
        return {"description": _truncate(args.get("Description") or "", 160)}
    if "open_lab" in name:
        return {
            "session_title": _truncate(args.get("session_title") or "", 100),
            "active_focus": _truncate(args.get("active_focus") or "", 140),
        }
    return {}


def _resolve_data_dir() -> Path:
    env_dir = os.environ.get("PLUGIN_DATA")
    if env_dir:
        return Path(env_dir)
    plugin_root = os.environ.get("PLUGIN_ROOT")
    if plugin_root:
        return Path(plugin_root) / ".lab_data"
    return Path(__file__).resolve().parent.parent / ".lab_data"


def _rotate_if_needed(events_path: Path) -> None:
    try:
        if events_path.exists() and events_path.stat().st_size > MAX_LOG_BYTES:
            lines = events_path.read_text(encoding="utf-8", errors="replace").splitlines()
            tail = lines[-KEEP_TAIL_LINES:]
            tmp = events_path.with_suffix(".jsonl.tmp")
            tmp.write_text("\n".join(tail) + "\n", encoding="utf-8")
            tmp.replace(events_path)
    except Exception:
        pass


def _record_event(payload: Dict[str, Any]) -> None:
    data_dir = _resolve_data_dir()
    data_dir.mkdir(parents=True, exist_ok=True)

    hook_event = str(payload.get("hookEventName") or "")
    conv_id = str(payload.get("conversationId") or "")
    transcript_path = str(payload.get("transcriptPath") or "")
    now = time.time()

    entry: Dict[str, Any] = {
        "ts": round(now, 3),
        "event": hook_event,
        "conversation_id": conv_id,
        "transcript_path": transcript_path,
    }

    if payload.get("stepIdx") is not None:
        entry["step_idx"] = payload.get("stepIdx")

    if payload.get("lastUserInput"):
        entry["last_user_input"] = _truncate(payload.get("lastUserInput"), 180)

    if hook_event in ("PreToolUse", "PostToolUse"):
        tc = payload.get("toolCall") or {}
        if isinstance(tc, dict):
            tool_name = str(tc.get("name") or "")
            entry["tool_id"] = str(tc.get("id") or "")
            entry["tool_name"] = tool_name
            entry["args"] = _extract_args_summary(tool_name, tc.get("args") or {})
        if payload.get("error"):
            entry["error"] = _truncate(payload.get("error"), 160)
    elif hook_event == "Stop":
        entry["termination_reason"] = str(payload.get("terminationReason") or "")
        entry["fully_idle"] = bool(payload.get("fullyIdle", True))

    events_path = data_dir / "events.jsonl"
    _rotate_if_needed(events_path)
    with events_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, separators=(",", ":")) + "\n")

    # Keep a lightweight session index for fast lookup by the MCP server
    if conv_id:
        index_path = data_dir / "sessions.json"
        sessions: Dict[str, Any] = {}
        if index_path.exists():
            try:
                sessions = json.loads(index_path.read_text(encoding="utf-8"))
                if not isinstance(sessions, dict):
                    sessions = {}
            except Exception:
                sessions = {}

        rec = sessions.get(conv_id) or {}
        rec["conversation_id"] = conv_id
        rec["last_seen"] = round(now, 3)
        if transcript_path:
            rec["transcript_path"] = transcript_path
        if entry.get("last_user_input"):
            rec["last_user_input"] = entry["last_user_input"]
        sessions[conv_id] = rec

        # Trim to most recent 40 tracked conversations
        if len(sessions) > 40:
            sorted_ids = sorted(
                sessions.keys(),
                key=lambda k: float(sessions[k].get("last_seen", 0)),
                reverse=True,
            )[:40]
            sessions = {k: sessions[k] for k in sorted_ids}

        tmp_idx = data_dir / f"sessions.{os.getpid()}.tmp"
        try:
            tmp_idx.write_text(json.dumps(sessions, separators=(",", ":")), encoding="utf-8")
            tmp_idx.replace(index_path)
        except Exception:
            try:
                tmp_idx.unlink(missing_ok=True)
            except Exception:
                pass


def main() -> None:
    hook_event = ""
    try:
        raw = sys.stdin.read()
        if raw.strip():
            payload = json.loads(raw)
            if isinstance(payload, dict):
                hook_event = str(payload.get("hookEventName") or "")
                _record_event(payload)
    except Exception:
        # Never block or crash the agent execution loop on telemetry issues
        pass

    if hook_event == "Stop":
        sys.stdout.write('{"decision":"allow"}\n')
    else:
        sys.stdout.write("{}\n")
    sys.stdout.flush()


if __name__ == "__main__":
    main()
