"""Live-agent regression tests via the local Copilot Studio bridge.

LOCAL DEV TOOL — DO NOT DEPLOY.

Marked ``live_agent`` so the default ``pytest`` run skips them. To execute::

    # Install bridge deps into a venv first
    pip install -r tools/agent_bridge/requirements.txt

    # Populate tools/agent_bridge/.env from .env.example, then:
    pytest -m live_agent tests/test_agent_bridge.py -s

Each fixture is sent to the live WCAG agent. The agent's reply is parsed
and compared against the local analyzer's output for the same bytes. The
local analyzer is the source of truth — mismatches usually mean the flow,
parser, or schema config drifted.
"""

from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
from typing import Any

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
FIXTURES_MANIFEST = REPO_ROOT / "tests" / "agent_bridge_fixtures.json"


def _load_manifest() -> list[dict[str, Any]]:
    if not FIXTURES_MANIFEST.is_file():
        return []
    data = json.loads(FIXTURES_MANIFEST.read_text(encoding="utf-8"))
    return list(data.get("fixtures", []))


def _resolve_fixture_path(rel: str) -> Path:
    p = REPO_ROOT / rel
    if not p.is_file():
        pytest.skip(f"fixture not present on this machine: {rel}")
    return p


def _local_analyze(path: Path, analyzer_kind: str) -> Any:
    data = path.read_bytes()
    if analyzer_kind == "docx":
        from wcag.analyzers.docx_analyzer import DocxAnalyzer
        return DocxAnalyzer(data, path.name).analyze()
    if analyzer_kind == "pptx":
        from wcag.analyzers.pptx_analyzer import PptxAnalyzer
        return PptxAnalyzer(data, path.name).analyze()
    if analyzer_kind == "pdf":
        from wcag.analyzers.pdf_analyzer import PdfAnalyzer
        return PdfAnalyzer(data, path.name).analyze()
    if analyzer_kind == "html":
        from wcag.analyzers.html_analyzer import HtmlAnalyzer
        return HtmlAnalyzer(data, path.name).analyze()
    if analyzer_kind == "xlsx":
        from wcag.analyzers.xlsx_analyzer import XlsxAnalyzer
        return XlsxAnalyzer(data, path.name).analyze()
    raise ValueError(f"unknown analyzer kind: {analyzer_kind}")


def _require_bridge_env() -> None:
    required = (
        "COPILOTSTUDIOAGENT__ENVIRONMENTID",
        "COPILOTSTUDIOAGENT__SCHEMANAME",
        "COPILOTSTUDIOAGENT__TENANTID",
        "COPILOTSTUDIOAGENT__AGENTAPPID",
    )
    env_file = REPO_ROOT / "tools" / "agent_bridge" / ".env"
    if not env_file.is_file() and not all(os.environ.get(k) for k in required):
        pytest.skip(
            "tools/agent_bridge/.env missing and required env vars not set; "
            "see tools/agent_bridge/README.md"
        )


@pytest.mark.live_agent
@pytest.mark.parametrize("fixture", _load_manifest(), ids=lambda f: f.get("id", "unnamed"))
def test_agent_matches_local_analyzer(fixture: dict[str, Any]) -> None:
    _require_bridge_env()

    # Imported lazily so unit-test runs without the bridge venv are unaffected.
    from tools.agent_bridge.bridge import CopilotStudioBridge, activities_to_jsonable
    from tools.agent_bridge.response_parser import extract_analysis
    from tools.agent_bridge.comparator import compare

    fixture_path = _resolve_fixture_path(fixture["path"])
    local_result = _local_analyze(fixture_path, fixture["analyzer"])

    bridge = CopilotStudioBridge()
    prompt = fixture.get("prompt") or "Please analyze the attached file."

    activities = asyncio.run(bridge.send_file(fixture_path, prompt=prompt))

    # Dump replies for post-mortem.
    log_dir = REPO_ROOT / "tools" / "agent_bridge" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / f"test_{fixture['id']}.jsonl"
    with log_path.open("w", encoding="utf-8") as fh:
        for entry in activities_to_jsonable(activities):
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")

    agent_result = extract_analysis(activities)
    cmp_result = compare(
        local_result,
        agent_result,
        count_tolerance=int(fixture.get("count_tolerance", 1)),
        require_verdict_match=bool(fixture.get("require_verdict_match", False)),
    )

    assert cmp_result.ok, f"\n{cmp_result}\n\nFull activity log: {log_path}"
