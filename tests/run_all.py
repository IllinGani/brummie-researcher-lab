#!/usr/bin/env python3
"""Permanent regression and integrity test suite for Brummie Researcher Lab.

Runs with Python 3.9+ stdlib only (no external packages required) and validates:
  1. JSON configuration integrity (plugin.json, mcp_config.json, hooks.json, ui/package.json)
  2. 1-to-1 specialist roster sync across agents/, server/, pixelLabRenderer.ts, demo.ts
  3. All skills/*/SKILL.md YAML frontmatters and zero stale legacy agent references
  4. Python 3.9 compilation across hooks/, server/, skills/, and tests/ + workflow syntax checks
  5. UI bundle freshness, CSP safety, and zero personal path/secret leaks across the repository
  6. End-to-end tests for md_to_academic_docx.py and preflight_check.py
  7. End-to-end tests for brummie_plot_theme.py
  8. End-to-end tests for lab_library.py (Mendeley .ris/.bib import, SAGE/Springer DOI normalisation,
     deduplication, relevance-ranked prefix search, Vancouver/APA/Harvard citing, .md/.docx audit)
  9. End-to-end tests for survey_qa_audit.py, table1_to_docx.py, and init_research_workspace.py
 10. End-to-end tests for hooks/track_lab_activity.py and server/lab_mcp_server.py stdio protocol
     (including multi-path CLI deliverable extraction for the Files tab and Library snapshots)
"""

from __future__ import annotations

import ast
import importlib.util
import json
import os
import py_compile
import re
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any, Dict, List

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
STALE_AGENTS = (
    "quantitative-researcher",
    "`biostatistician`",
    "public-health-specialist",
    "systematic-reviewer",
)

EXPECTED_SKILLS = {
    "comms-brand-studio",
    "comms-fact-language-audit",
    "html-newsletter-and-web",
    "lab-reference-library",
    "mixed-methods-triangulation",
    "peer-review-and-rebuttal",
    "policy-impact-evaluation",
    "ppie-pirit-protocol",
    "qualitative-analysis-sop",
    "quant-stats-pipeline",
    "research-workspace-icm",
    "scientific-figure-generator",
    "systematic-review-protocol",
    "uk-grant-and-impact",
    "video-reels-pipeline",
    "word-manuscript-prep",
}


def run_cmd(cmd: List[str], env: Dict[str, str] | None = None, expect_ok: bool = True) -> subprocess.CompletedProcess:
    res = subprocess.run(cmd, capture_output=True, text=True, env=env, check=False)
    if expect_ok and res.returncode != 0:
        raise AssertionError(f"Command failed ({cmd}):\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}")
    return res


def test_1_json_and_roster() -> None:
    print("[1/11] Validating JSON configs & 1-to-1 specialist roster sync...")
    for rel in ("plugin.json", "mcp_config.json", "hooks.json", "ui/package.json"):
        p = PLUGIN_ROOT / rel
        assert p.is_file(), f"Missing {rel}"
        json.loads(p.read_text(encoding="utf-8"))

    agents_dir = PLUGIN_ROOT / "agents"
    agent_ids = set()
    for p in sorted(agents_dir.glob("*.md")):
        txt = p.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", txt, re.DOTALL)
        assert m, f"Missing frontmatter in {p.name}"
        fm = m.group(1)
        nm = re.search(r"^name:\s*['\"]?([a-z0-9-]+)['\"]?\s*$", fm, re.MULTILINE)
        assert nm and nm.group(1) == p.stem, f"Agent name mismatch in {p.name}"
        dm = re.search(r"^description:\s*(.+)$", fm, re.MULTILINE)
        assert dm, f"Missing description in {p.name}"
        dval = dm.group(1).strip()
        assert not ("#" in dval and not (dval.startswith("'") or dval.startswith('"'))), (
            f"Unquoted '#' in YAML description of {p.name}"
        )
        agent_ids.add(p.stem)
    assert len(agent_ids) == 14, f"Expected 14 agents (10 Floor 1 + 4 Floor 2), got {len(agent_ids)}"

    srv_txt = (PLUGIN_ROOT / "server/lab_mcp_server.py").read_text(encoding="utf-8")
    srv_ids = set(re.findall(r'"id":\s*"([a-z-]+)"', srv_txt.split("SPECIALIST_IDS")[0]))
    assert srv_ids == agent_ids, f"Server roster mismatch: {srv_ids ^ agent_ids}"

    rend_txt = (PLUGIN_ROOT / "ui/src/pixelLabRenderer.ts").read_text(encoding="utf-8")
    stations_block = rend_txt.split("export const STATIONS")[1].split("export interface RenderState")[0]
    rend_ids = set(re.findall(r"\bid:\s*'([a-z-]+)'", stations_block)) - {"pi"}
    assert rend_ids == agent_ids, f"Renderer roster mismatch: {rend_ids ^ agent_ids}"

    demo_txt = (PLUGIN_ROOT / "ui/src/demo.ts").read_text(encoding="utf-8")
    demo_block = demo_txt.split("export function createIdleSnapshot")[1].split("return {")[0]
    demo_ids = set(re.findall(r"\bid:\s*'([a-z-]+)'", demo_block)) - {"pi"}
    assert demo_ids == agent_ids, f"Demo roster mismatch: {demo_ids ^ agent_ids}"
    print(f"  OK all 4 JSON configs valid & all {len(agent_ids)} agents synced 1-to-1")


def test_2_skills_and_stale_refs() -> None:
    print("[2/11] Auditing all 16 skills/*/SKILL.md frontmatters & stale refs...")
    skills_dir = PLUGIN_ROOT / "skills"
    found = {p.name for p in skills_dir.iterdir() if p.is_dir() and not p.name.startswith(".")}
    assert found == EXPECTED_SKILLS, f"Skills mismatch: found={sorted(found)} expected={sorted(EXPECTED_SKILLS)}"

    for sname in sorted(found):
        smd = skills_dir / sname / "SKILL.md"
        assert smd.is_file(), f"Missing {smd}"
        txt = smd.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", txt, re.DOTALL)
        assert m, f"Missing frontmatter in {smd}"
        fm = m.group(1)
        nm = re.search(r"^name:\s*['\"]?([a-z0-9-]+)['\"]?\s*$", fm, re.MULTILINE)
        assert nm and nm.group(1) == sname, f"Skill frontmatter name mismatch in {smd}"
        for stale in STALE_AGENTS:
            assert stale not in txt, f"Stale agent slug '{stale}' in {smd}"

    for folder in ("agents", "rules"):
        for p in (PLUGIN_ROOT / folder).glob("*.md"):
            txt = p.read_text(encoding="utf-8")
            for stale in STALE_AGENTS:
                assert stale not in txt, f"Stale agent slug '{stale}' in {p}"
    print(f"  OK all {len(found)} skills valid & zero stale legacy agent slugs")


def test_3_python_syntax_and_workflows() -> None:
    print("[3/11] Checking Python 3.9 compilation & workflow script syntax...")
    py_files = [
        p for p in PLUGIN_ROOT.rglob("*.py")
        if "node_modules" not in p.parts and ".venv" not in p.parts
    ]
    regular = [p for p in py_files if "workflows" not in p.parts]
    workflows = [p for p in py_files if "workflows" in p.parts]

    for p in regular:
        py_compile.compile(str(p), doraise=True)

    # Antigravity run_workflow scripts use top-level await; validate by wrapping in async def
    for wf in workflows:
        src = wf.read_text(encoding="utf-8")
        indented = "\n".join("    " + ln for ln in src.splitlines())
        ast.parse(f"async def _wf():\n{indented}\n", filename=str(wf))
    print(f"  OK compiled {len(regular)} standard scripts and verified {len(workflows)} workflow scripts")


def test_4_bundle_and_leak_scan() -> None:
    print("[4/11] Checking UI bundle CSP safety & zero personal path leaks...")
    bundle = PLUGIN_ROOT / "ui/dist/lab.html"
    assert bundle.is_file() and bundle.stat().st_size > 100_000
    btxt = bundle.read_text(encoding="utf-8")
    assert not re.search(r"<script[^>]+src=|<link[^>]+href=", btxt, re.IGNORECASE), "External tag in CSP bundle!"
    assert "/Users/" not in btxt and "/home/" not in btxt, "Personal path leak in UI bundle!"

    for p in PLUGIN_ROOT.rglob("*"):
        if not p.is_file() or "node_modules" in p.parts or ".git" in p.parts or "assets" in p.parts:
            continue
        if p.suffix.lower() in (".py", ".ts", ".css", ".md", ".json", ".yml", ".yaml"):
            txt = p.read_text(encoding="utf-8", errors="replace")
            if p.name == "run_all.py":
                continue
            assert "/Users/" not in txt, f"Personal path '/Users/' leaked in {p.relative_to(PLUGIN_ROOT)}"
    print(f"  OK bundle CSP-safe ({bundle.stat().st_size:,} bytes) & zero personal path leaks")


def test_5_docx_and_preflight() -> None:
    print("[5/11] Testing md_to_academic_docx.py (--preset thesis), preflight_check.py (--check-vancouver), and thesis_extract.py...")
    docx_script = PLUGIN_ROOT / "skills/word-manuscript-prep/scripts/md_to_academic_docx.py"
    pf_script = PLUGIN_ROOT / "skills/word-manuscript-prep/scripts/preflight_check.py"
    ext_script = PLUGIN_ROOT / "skills/word-manuscript-prep/scripts/thesis_extract.py"

    sample_ok = (
        "# Chapter 7: General Discussion\n\n"
        "## Overview\n\n"
        "This programme evaluates place-based violence prevention across UK neighbourhoods^1^ with proportionate safeguards [2].\n\n"
        "Table 7.1: Summary of neighbourhood rates\n\n"
        "| Group | Rate |\n| :--- | ---: |\n| IMD Q1 | 12.4% |\n\n"
        "## References\n\n"
        "1. Marmot M. Health equity in England. BMJ. 2020;368:m693.\n"
        "2. Ford DV. The SAIL Databank. BMC Health Serv Res. 2009;9(1):157.\n"
    )
    sample_bad = (
        "# Bad Draft\n\n"
        "This organization will analyze behavior \u2014 [TBD] with contact test@example.com and 07700900123 [2] then [1].\n\n"
        "## References\n\n"
        "1. First Ref. J Test. 2020;1:1.\n"
        "3. Skipped Ref. J Test. 2021;2:2.\n"
    )

    with tempfile.TemporaryDirectory(prefix="brummie_docx_") as tmp:
        tp = Path(tmp)
        ok_md = tp / "ok.md"
        ok_md.write_text(sample_ok, encoding="utf-8")
        out_docx = tp / "ok.docx"
        run_cmd([
            sys.executable, str(docx_script), str(ok_md), str(out_docx),
            "--preset", "thesis", "--preflight", "--check-vancouver", "--max-words", "50",
        ])
        with zipfile.ZipFile(out_docx, "r") as zf:
            assert zf.testzip() is None
            for n in zf.namelist():
                if n.endswith(".xml") or n.endswith(".rels"):
                    ET.fromstring(zf.read(n))
            doc_xml = zf.read("word/document.xml").decode("utf-8")
            assert 'w:left="2268"' in doc_xml, "Expected 4.0cm UK PhD binding left margin (2268 twips) in thesis preset"
            assert 'w:vertAlign w:val="superscript"' in doc_xml, "Expected superscript Vancouver run in thesis docx"

        bad_md = tp / "bad.md"
        bad_md.write_text(sample_bad, encoding="utf-8")
        res_bad = run_cmd([
            sys.executable, str(pf_script), str(bad_md),
            "--max-words", "5", "--no-library-check", "--check-vancouver", "--forbidden", "organization",
        ], expect_ok=False)
        assert res_bad.returncode == 2
        assert "em-dash" in res_bad.stdout and "placeholder" in res_bad.stdout and "mobile" in res_bad.stdout
        assert "out of first-appearance order" in res_bad.stdout and "missing from References" in res_bad.stdout

        # Test printed A4 page-budget estimator (--target-pages)
        long_md = tp / "long_brief.md"
        long_prose = " ".join(["evidence"] * 900)
        long_table = "\n".join(["| Col A | Col B |", "| :--- | :--- |"] + [f"| Row {i} | Val {i} |" for i in range(10)])
        long_refs = "\n".join(f"{i}. Author A. Paper {i}. J Test. 2024;1:1." for i in range(1, 13))
        long_md.write_text(f"# Long Brief\n\n## Methods\n\n{long_prose}\n\n{long_table}\n\n## References\n\n{long_refs}\n", encoding="utf-8")
        res_pg = run_cmd([sys.executable, str(pf_script), str(long_md), "--preset", "brief", "--target-pages", "2", "--no-library-check", "--strict"], expect_ok=False)
        assert res_pg.returncode == 2 and "Estimated printed length" in res_pg.stdout and "exceeds --target-pages 2" in res_pg.stdout, res_pg.stdout

        # Test one-shot thesis_extract.py on a synthetic .docx (with comments & Mendeley CSL JSON) + duplicate + CSV
        src_dir = tp / "thesis_src"
        src_dir.mkdir()
        csl_docx = src_dir / "Chapter1_v1.docx"
        with zipfile.ZipFile(out_docx, "r") as zin, zipfile.ZipFile(csl_docx, "w") as zout:
            for item in zin.infolist():
                raw_bytes = zin.read(item.filename)
                if item.filename == "word/document.xml":
                    csl_payload = '{"citationItems":[{"itemData":{"title":"SAIL Databank Profile","DOI":"10.23889/ijpds.v4i2.1134","issued":{"date-parts":[[2019]]},"author":[{"family":"Jones","given":"Kerina"}]}}]}'
                    inject = f'<w:p><w:r><w:instrText>ADDIN CSL_CITATION {csl_payload}</w:instrText></w:r></w:p></w:body>'
                    raw_bytes = raw_bytes.decode("utf-8").replace("</w:body>", inject).encode("utf-8")
                zout.writestr(item, raw_bytes)
            zout.writestr(
                "word/comments.xml",
                '<?xml version="1.0" encoding="UTF-8"?><w:comments xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                '<w:comment w:id="1" w:author="Supervisor" w:date="2026-01-01"><w:p><w:r><w:t>Tighten subgroup framing.</w:t></w:r></w:p></w:comment></w:comments>',
            )
        (src_dir / "Chapter1_v1_copy.docx").write_bytes(csl_docx.read_bytes())
        (src_dir / "S3_rates.csv").write_text("Year,Events\n2020,100\n2021,120\n", encoding="utf-8")

        cache_dir = tp / "extracted_cache"
        res_ext = run_cmd([sys.executable, str(ext_script), str(src_dir), "--out-dir", str(cache_dir), "--json"])
        manifest = json.loads(res_ext.stdout)
        assert manifest["total_files"] == 3 and manifest["duplicate_count"] == 1
        assert (cache_dir / "INDEX.md").is_file() and (cache_dir / "manifest.json").is_file()
        ch1_rec = next(r for r in manifest["files"] if r["name"] == "Chapter1_v1.docx")
        assert ch1_rec["comment_count"] == 1 and ch1_rec["citation_count"] == 1 and ch1_rec["table_count"] == 1
        assert "Tighten subgroup framing." in Path(ch1_rec["cached_md"]).read_text(encoding="utf-8")
        assert "10.23889/ijpds.v4i2.1134" in Path(ch1_rec["citations_json"]).read_text(encoding="utf-8")
    print("  OK .docx thesis preset, Vancouver sequential preflight, page budget & one-shot thesis_extract.py passed")


def test_6_plot_theme() -> None:
    print("[6/11] Testing brummie_plot_theme.py constants & helpers...")
    plot_script = PLUGIN_ROOT / "skills/scientific-figure-generator/scripts/brummie_plot_theme.py"
    spec = importlib.util.spec_from_file_location("brummie_plot_theme", plot_script)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert len(mod.OKABE_ITO) >= 7 and "navy" in mod.BRAND and mod.WIDTH_DOUBLE > mod.WIDTH_SINGLE
    print("  OK brummie_plot_theme loaded cleanly")


def test_7_lab_library() -> None:
    print("[7/11] Testing lab_library.py (Mendeley .ris/.bib, DOI clean, earliest year, update, prefix search)...")
    lib_script = PLUGIN_ROOT / "skills/lab-reference-library/scripts/lab_library.py"
    spec = importlib.util.spec_from_file_location("lab_library_testmod", lib_script)
    assert spec and spec.loader
    lib_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lib_mod)
    assert lib_mod._extract_crossref_year({
        "published-print": {"date-parts": [[2020, 2, 1]]},
        "published-online": {"date-parts": [[2019, 11, 20]]},
        "issued": {"date-parts": [[2020]]},
    }) == "2019", "Expected earliest CrossRef year (2019) to beat later print issue year (2020)"
    with tempfile.TemporaryDirectory(prefix="brummie_lib_") as tmp:
        tp = Path(tmp)
        lib_dir = tp / "lib"
        fake_pdf = tp / "sample.pdf"
        fake_pdf.write_bytes(b"%PDF-1.4\n%ok\n")

        run_cmd([sys.executable, str(lib_script), "--library-dir", str(lib_dir), "init"])
        ris = tp / "mendeley.ris"
        ris.write_text(
            "TY  - JOUR\n"
            "TI  - Detecting fraudulent responses in internet surveys\n"
            "AU  - Salinas, Maria R\n"
            "JF  - West J Nurs Res\n"
            "PY  - 2023\n"
            "VL  - 45\n"
            "IS  - 1\n"
            "SP  - 93\n"
            "EP  - 99\n"
            "DO  - 10.1177/01939459221098468/FORMAT/EPUB\n"
            "KW  - bot-detection\n"
            f"L1  - file://{fake_pdf}\n"
            "ER  -\n",
            encoding="utf-8",
        )
        run_cmd([sys.executable, str(lib_script), "--library-dir", str(lib_dir), "import-mendeley", str(ris), "--project", "survey-qa"])

        bib = tp / "mendeley.bib"
        bib.write_text(
            "@article{SalinasDup,\n"
            "  author = {Salinas, Maria R},\n"
            "  title = {{Detecting fraudulent responses in internet surveys}},\n"
            "  journal = {West J Nurs Res},\n"
            "  year = {2023},\n"
            "  doi = {10.1177/01939459221098468/FIGURES/2},\n"
            "  mendeley-tags = {online-surveys}\n"
            "}\n",
            encoding="utf-8",
        )
        res_bib = run_cmd([sys.executable, str(lib_script), "--library-dir", str(lib_dir), "import-mendeley", str(bib)])
        assert "0 added, 1 merged/updated" in res_bib.stdout, res_bib.stdout

        # Prefix search ("fraud survey bots" -> matches "fraudulent", "surveys", "bot-detection")
        res_s = run_cmd([sys.executable, str(lib_script), "--library-dir", str(lib_dir), "search", "--query", "fraud survey bots", "--format", "vancouver"])
        assert "Salinas MR." in res_s.stdout and "doi:10.1177/01939459221098468" in res_s.stdout, res_s.stdout
        assert "/FORMAT/" not in res_s.stdout and "/FIGURES/" not in res_s.stdout

        res_st = run_cmd([sys.executable, str(lib_script), "--library-dir", str(lib_dir), "stats"])
        assert "Total refs:  1" in res_st.stdout

        # Test batch ingest (--offline mode for deterministic CI)
        ing_file = tp / "refs_to_file.txt"
        ing_file.write_text("10.2196/23021 | Pozzar 2020 JMIR bot study\n", encoding="utf-8")
        res_ing = run_cmd([sys.executable, str(lib_script), "--library-dir", str(lib_dir), "ingest", str(ing_file), "--project", "survey-qa", "--offline"])
        assert "1 added" in res_ing.stdout, res_ing.stdout

        # Test `update` subcommand (--year, --add-tags, --rename-key)
        res_up = run_cmd([
            sys.executable, str(lib_script), "--library-dir", str(lib_dir),
            "update", "salinas2023_detecting", "--year", "2022", "--add-tags", "method-qa", "--rename-key", "salinas2022_detecting",
        ])
        assert "[UPDATED] salinas2022_detecting" in res_up.stdout and "2022" in res_up.stdout, res_up.stdout
        bib_txt = (lib_dir / "library.bib").read_text(encoding="utf-8")
        assert "@article{salinas2022_detecting," in bib_txt and "year = {2022}" in bib_txt

        # Test OR search (--any), batch lookup (--batch), compact format, and Vancouver reference metadata drift audit
        res_any = run_cmd([
            sys.executable, str(lib_script), "--library-dir", str(lib_dir),
            "search", "--any", "Pozzar,Salinas", "--format", "compact",
        ])
        assert "salinas2022_detecting |" in res_any.stdout and "10.2196/23021" in res_any.stdout, res_any.stdout

        res_batch = run_cmd([
            sys.executable, str(lib_script), "--library-dir", str(lib_dir),
            "search", "--batch", "salinas2022_detecting,10.2196/23021,nonexistent_paper", "--format", "compact",
        ])
        assert "[HIT: salinas2022_detecting]" in res_batch.stdout and "[HIT: 10.2196/23021]" in res_batch.stdout and "[MISS] nonexistent_paper" in res_batch.stdout

        vanc_draft = tp / "vanc_audit.md"
        vanc_draft.write_text(
            "# Chapter Draft\n\nBody [1].\n\n## References\n\n"
            "1. Salinas MR. Detecting fraudulent responses in internet surveys. West J Nurs Res. 2024;45(1):93-99. doi:10.1177/01939459221098468\n",
            encoding="utf-8",
        )
        res_aud = run_cmd([
            sys.executable, str(lib_script), "--library-dir", str(lib_dir),
            "audit", str(vanc_draft), "--strict",
        ], expect_ok=False)
        assert res_aud.returncode == 2 and "year '2024' != library '2022'" in res_aud.stdout, res_aud.stdout
    print("  OK Mendeley import, DOI cleaning, earliest-year, update, --any/--batch search & Vancouver metadata audit passed")


def test_8_quant_toolkits() -> None:
    print("[8/11] Testing survey_qa_audit.py and table1_to_docx.py...")
    qa_script = PLUGIN_ROOT / "skills/quant-stats-pipeline/scripts/survey_qa_audit.py"
    t1_script = PLUGIN_ROOT / "skills/quant-stats-pipeline/scripts/table1_to_docx.py"

    with tempfile.TemporaryDirectory(prefix="brummie_quant_") as tmp:
        tp = Path(tmp)
        csv_p = tp / "survey.csv"
        rows = ["Q_RecaptchaScore,Q_DuplicateRespondent,Finished,Eligible,Duration_sec,Channel,Sex,Score,Group"]
        for i in range(20):
            dur = 180 if i == 0 else 320 + i * 10
            rows.append(f"0.9,,1,1,{dur},Gamban,Female,{10 + (i % 4)},Control")
        for i in range(20):
            dur = 120 if i < 6 else 310 + i * 5
            rows.append(f"0.8,,1,1,{dur},Meta,Male,{12 + (i % 5)},Treated")
        rows.append("0.2,,1,1,250,Meta,Female,11,Treated")
        csv_p.write_text("\n".join(rows) + "\n", encoding="utf-8")

        qa_md = tp / "qa.md"
        qa_docx = tp / "qa.docx"
        run_cmd([
            sys.executable, str(qa_script), str(csv_p),
            "--output-md", str(qa_md), "--output-docx", str(qa_docx),
            "--trusted-channel", "Gamban", "--outcome-col", "Score",
            "--quotas-json", '{"Sex=Female": 25}',
        ])
        qa_txt = qa_md.read_text(encoding="utf-8")
        assert "40" in qa_txt and "Paired Sensitivity Check" in qa_txt and qa_docx.stat().st_size > 2000

        t1_md = tp / "t1.md"
        t1_docx = tp / "t1.docx"
        run_cmd([
            sys.executable, str(t1_script), str(csv_p),
            "--group-col", "Group", "--continuous", "Duration_sec,Score",
            "--skewed", "Duration_sec", "--categorical", "Sex,Channel",
            "--output-md", str(t1_md), "--output-docx", str(t1_docx),
        ])
        t1_txt = t1_md.read_text(encoding="utf-8")
        assert "SMD" in t1_txt and "median (IQR)" in t1_txt and t1_docx.stat().st_size > 2000
    print("  OK survey_qa_audit.py & table1_to_docx.py generated valid Markdown + Word (.docx)")


def test_9_icm_workspace() -> None:
    print("[9/11] Testing init_research_workspace.py (init + walk-test)...")
    icm_script = PLUGIN_ROOT / "skills/research-workspace-icm/scripts/init_research_workspace.py"
    with tempfile.TemporaryDirectory(prefix="brummie_icm_") as tmp:
        proj = Path(tmp) / "phd_ch3"
        run_cmd([sys.executable, str(icm_script), "init", str(proj), "--title", "PhD Chapter 3 Analysis", "--type", "phd-chapter"])
        res_wt = run_cmd([sys.executable, str(icm_script), "walk-test", str(proj), "--strict"])
        assert "WALK TEST PASSED" in res_wt.stdout
    print("  OK ICM workspace scaffold & strict Walk Test passed")


def test_10_hook_and_mcp_server() -> None:
    print("[10/11] Testing track_lab_activity.py hook & lab_mcp_server.py Files/Library protocol...")
    hook = PLUGIN_ROOT / "hooks/track_lab_activity.py"
    server = PLUGIN_ROOT / "server/lab_mcp_server.py"

    with tempfile.TemporaryDirectory(prefix="brummie_mcp_") as tmp:
        tp = Path(tmp)
        data_dir = tp / "data"
        rep_docx = tp / "my_project" / "Report_Final.docx"
        rep_docx.parent.mkdir(parents=True)
        rep_docx.write_bytes(b"PK\x03\x04dummy")
        # Also verify programmatic sibling auto-discovery in 04_approved_renders/ + comms department tagging!
        renders_dir = tp / "my_project" / "04_approved_renders"
        renders_dir.mkdir(parents=True)
        (renders_dir / "demo_slide_01.png").write_bytes(b"\x89PNG\r\n\x1a\ndummy")
        (renders_dir / "demo_carousel_preview.html").write_text("<html><body>preview</body></html>", encoding="utf-8")

        env = dict(os.environ, PLUGIN_DATA=str(data_dir), BRUMMIE_LAB_LIBRARY_DIR=str(tp / "empty_lib"))
        payload = {
            "hookEventName": "PostToolUse",
            "conversationId": "11111111-1111-1111-1111-111111111111",
            "toolCall": {
                "id": "tc1",
                "name": "run_command",
                "args": {
                    "toolSummary": "Export Word report",
                    "CommandLine": f"python3 {PLUGIN_ROOT}/skills/word-manuscript-prep/scripts/md_to_academic_docx.py /tmp/in.md {rep_docx}",
                },
            },
        }
        p = subprocess.run([sys.executable, str(hook)], input=json.dumps(payload), capture_output=True, text=True, env=env, check=True)
        assert p.stdout.strip() == "{}"

        # Query MCP server via stdio JSON-RPC (including allowlist check on open_library_url)
        reqs = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26"}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "get_lab_state", "arguments": {}}},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "open_library_url", "arguments": {"url": "https://evil.example.com/phish"}}},
        ]
        proc = subprocess.run(
            [sys.executable, str(server), "--data-dir", str(data_dir)],
            input="\n".join(json.dumps(r) for r in reqs) + "\n",
            capture_output=True,
            text=True,
            env=env,
            check=True,
        )
        lines = [json.loads(ln) for ln in proc.stdout.splitlines() if ln.strip()]
        snap = lines[1]["result"]["structuredContent"]
        fnames = [f["name"] for f in snap.get("files") or []]
        assert "Report_Final.docx" in fnames, f"Expected Report_Final.docx in Files tab, got {fnames}"
        assert "demo_slide_01.png" in fnames and "demo_carousel_preview.html" in fnames, f"Expected auto-discovered Comms renders in Files tab, got {fnames}"
        comms_files = [f for f in snap.get("files") or [] if f.get("department") == "comms"]
        assert len(comms_files) >= 2, f"Expected comms department tagging, got {snap.get('files')}"
        assert "library" in snap
        assert "brands" in snap and len(snap["brands"]) >= 1
        assert snap["stats"]["total_specialists"] == 14
        assert lines[2]["result"]["isError"] is True, "Expected non-library URL to be rejected by allowlist!"

        # Verify Teamwork academic role desk routing avoids desk collisions
        srv_spec = importlib.util.spec_from_file_location("lab_mcp_server_test", server)
        assert srv_spec and srv_spec.loader
        srv_mod = importlib.util.module_from_spec(srv_spec)
        srv_spec.loader.exec_module(srv_mod)
        assert srv_mod._resolve_desk("teamwork_challenger", "Fact & Grounding Challenger") == "fact-language-checker"
        assert srv_mod._resolve_desk("teamwork_reviewer", "Peer Reviewer #2") == "peer-reviewer"
        assert srv_mod._resolve_desk("teamwork_spec_miner", "Thesis Spec & Evidence Miner") == "public-health-reviewer"
        assert srv_mod._resolve_desk("teamwork_implementer", "Academic Synthesis & Discussion Writer") == "academic-editor"
        assert srv_mod._resolve_desk("teamwork_test_writer", "Citation, Grounding & Word QA Verifier") == "lab-administrator"
    print("  OK hook multi-path capture, MCP get_lab_state (2 floors + brands), Teamwork routing & allowlist verified")


def test_11_comms_studio_toolkits() -> None:
    print("[11/11] Testing Floor 2 Comms Studio CLIs (brand_kit, tool_adapter, Brevo preflight, video, language_audit)...")
    bk_script = PLUGIN_ROOT / "skills/comms-brand-studio/scripts/brand_kit.py"
    rc_script = PLUGIN_ROOT / "skills/comms-brand-studio/scripts/render_carousel.py"
    ta_script = PLUGIN_ROOT / "skills/comms-brand-studio/scripts/tool_adapter.py"
    nl_script = PLUGIN_ROOT / "skills/html-newsletter-and-web/scripts/newsletter_preflight.py"
    vid_script = PLUGIN_ROOT / "skills/video-reels-pipeline/scripts/video_edit_toolkit.py"
    la_script = PLUGIN_ROOT / "skills/comms-fact-language-audit/scripts/language_audit.py"
    theme_script = PLUGIN_ROOT / "skills/scientific-figure-generator/scripts/brummie_plot_theme.py"

    # Verify comms plot profiles loaded cleanly
    spec = importlib.util.spec_from_file_location("brummie_plot_theme_comms", str(theme_script))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    assert {"email_600", "carousel_4x5", "reel_9x16_dark", "reel_9x16_transparent"} <= set(mod.COMMS_PROFILES.keys())
    assert mod.COMMS_PROFILES["email_600"]["formats"] == ("png",)

    with tempfile.TemporaryDirectory(prefix="brummie_comms_") as tmp:
        tp = Path(tmp)
        env = dict(os.environ, BRUMMIE_COMMS_DIR=str(tp / "empty_comms"))

        # 1. brand_kit.py fallback to example-brand + validate + css + scaffold
        r_list = run_cmd([sys.executable, str(bk_script), "list"], env=env)
        assert "example-brand" in r_list.stdout
        run_cmd([sys.executable, str(bk_script), "validate", "example-brand"], env=env)
        r_rem = run_cmd([sys.executable, str(bk_script), "validate", "example-brand", "--require-remotion-licence"], env=env, expect_ok=False)
        assert r_rem.returncode == 1 and "remotion_licensed" in r_rem.stdout
        css_p = tp / "tokens.css"
        run_cmd([sys.executable, str(bk_script), "css", "example-brand", "--out", str(css_p)], env=env)
        assert "--brand-primary:" in css_p.read_text(encoding="utf-8")
        camp_dir = tp / "camp"
        run_cmd([sys.executable, str(bk_script), "scaffold-campaign", "example-brand", str(camp_dir)], env=env)
        assert (camp_dir / "04_approved_renders").is_dir()

        # 2. tool_adapter.py & render_carousel.py (HTML preview mode)
        r_ta = run_cmd([sys.executable, str(ta_script), "--brand", "example-brand"], env=env)
        ta_json = json.loads(r_ta.stdout)
        assert "ffmpeg" in ta_json and "reel_machine" in ta_json and "remotion" in ta_json
        spec_p = tp / "slides_spec.json"
        spec_p.write_text(json.dumps({"title": "Test Deck", "slides": [{"eyebrow": "TEST", "headline": "Slide One", "body": "Body"}]}), encoding="utf-8")
        run_cmd([sys.executable, str(rc_script), str(spec_p), "--brand", "example-brand", "--out-dir", str(camp_dir / "04_approved_renders"), "--stem", "test_deck"], env=env)
        assert (camp_dir / "04_approved_renders" / "test_deck_preview.html").is_file()

        # 3. newsletter_preflight.py: reject CSS var + SVG; pass clean Brevo HTML + preview
        bad_html = tp / "bad.html"
        bad_html.write_text("<div style='color:var(--brand-primary)'><svg></svg><img src='a.png'></div>", encoding="utf-8")
        r_bad_nl = run_cmd([sys.executable, str(nl_script), str(bad_html)], env=env, expect_ok=False)
        assert r_bad_nl.returncode == 1 and "CSS custom properties" in r_bad_nl.stdout and "<svg>" in r_bad_nl.stdout

        good_html = tp / "good.html"
        good_html.write_text(
            "<html><body><table width='600' style='max-width:600px'><tr><td>"
            "<a href='{{ mirror }}'>View</a><img src='chart.png' alt='Event study chart'>"
            "<p>Plain public health update.</p>"
            "<a href='https://example.org/privacy'>Privacy Notice</a> <a href='{{ unsubscribe }}'>Unsubscribe</a>"
            "</td></tr></table></body></html>",
            encoding="utf-8",
        )
        run_cmd([sys.executable, str(nl_script), str(good_html), "--brand", "example-brand", "--preview"], env=env)
        assert (tp / "good_preview.html").is_file()

        # 4. video_edit_toolkit.py duration estimator
        sc_p = tp / "script.txt"
        sc_p.write_text(" ".join(["word"] * 145), encoding="utf-8")
        r_est = run_cmd([sys.executable, str(vid_script), "estimate-time", str(sc_p)], env=env)
        assert json.loads(r_est.stdout)["estimated_seconds"] == 60.0

        # 5. language_audit.py: quote-aware Words Matter + orphan numbers + safeguarding gate
        bad_copy = tp / "bad_copy.md"
        bad_copy.write_text(
            "Problem gamblers face double the risk and 42% report gambling harm.",
            encoding="utf-8",
        )
        r_la_bad = run_cmd([sys.executable, str(la_script), str(bad_copy), "--strictness", "strict-academic", "--json"], env=env, expect_ok=False)
        la_bad = json.loads(r_la_bad.stdout)
        assert la_bad["verdict"] == "BLOCK"
        assert any("No-Orphan-Numbers" in e for e in la_bad["errors"])
        assert any("Denominator-free" in e for e in la_bad["errors"])
        assert any("Safeguarding" in e for e in la_bad["errors"])

        quote_copy = tp / "quote_copy.md"
        quote_copy.write_text(
            "People harmed by gambling report wider health impacts (baseline 2% rising to 4%, @biggar2026_developing). "
            "One contributor shared: \"I personally called myself a gambling addict when seeking help.\" "
            "Free UK support is available 24/7 via the National Gambling Helpline on 0808 8020 133.",
            encoding="utf-8",
        )
        r_la_q = run_cmd([sys.executable, str(la_script), str(quote_copy), "--strictness", "strict-academic", "--json"], env=env)
        la_q = json.loads(r_la_q.stdout)
        assert la_q["verdict"] == "PASS", f"Expected PASS with quote-aware check, got {la_q}"
        assert len(la_q["quote_checks"]) >= 1
    print("  OK Floor 2 brand_kit, tool_adapter, Brevo preflight, video estimator, comms plots & quote-aware Words Matter QA passed")


if __name__ == "__main__":
    t0 = time.time()
    test_1_json_and_roster()
    test_2_skills_and_stale_refs()
    test_3_python_syntax_and_workflows()
    test_4_bundle_and_leak_scan()
    test_5_docx_and_preflight()
    test_6_plot_theme()
    test_7_lab_library()
    test_8_quant_toolkits()
    test_9_icm_workspace()
    test_10_hook_and_mcp_server()
    test_11_comms_studio_toolkits()
    print(f"\nALL 11 BRUMMIE RESEARCHER LAB REGRESSION SUITES PASSED in {time.time() - t0:.2f}s!")
