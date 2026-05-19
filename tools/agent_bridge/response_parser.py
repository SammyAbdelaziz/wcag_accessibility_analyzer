"""Parse Copilot Studio agent replies into a comparable analysis result.

LOCAL DEV TOOL — DO NOT DEPLOY.

The WCAG agent's analyze action (``WCAGPythonReview``) returns an
``analysisjson_`` field. Depending on how the agent renders it, this
may appear in:

* an Adaptive Card's body (``TextBlock`` text or ``FactSet`` facts)
* a plain Message activity's ``text`` (with embedded JSON in a code fence)
* a generative response that summarizes the JSON but does not include it

The parser is deliberately defensive: try every shape, return ``None`` if
nothing usable is found.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any, Iterable


_FENCE_RE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL)
_BARE_JSON_RE = re.compile(r"(\{[^{}]*\"(?:findings|summary|analysis)[^{}]*\})", re.DOTALL)


@dataclass
class AgentAnalysis:
    confirmed_count: int | None = None
    possible_count: int | None = None
    verdict: str | None = None
    headline: str | None = None
    rule_ids: list[str] = field(default_factory=list)
    filename: str | None = None
    raw_text: str = ""

    @property
    def has_data(self) -> bool:
        return any(
            v is not None
            for v in (self.confirmed_count, self.possible_count, self.verdict, self.headline)
        ) or bool(self.rule_ids)


def _collect_text(activities: Iterable[Any]) -> str:
    chunks: list[str] = []
    for act in activities:
        text = getattr(act, "text", None)
        if text:
            chunks.append(str(text))
        for att in (getattr(act, "attachments", None) or []):
            content = getattr(att, "content", None)
            if isinstance(content, dict):
                chunks.extend(_walk_dict_for_text(content))
            elif isinstance(content, str):
                chunks.append(content)
    return "\n".join(chunks)


def _walk_dict_for_text(obj: Any) -> list[str]:
    out: list[str] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("text", "value", "title") and isinstance(v, str):
                out.append(v)
            else:
                out.extend(_walk_dict_for_text(v))
    elif isinstance(obj, list):
        for v in obj:
            out.extend(_walk_dict_for_text(v))
    return out


def _find_analysis_json(text: str) -> dict[str, Any] | None:
    for match in _FENCE_RE.finditer(text):
        candidate = match.group(1)
        try:
            parsed = json.loads(candidate)
            if isinstance(parsed, dict) and ("summary" in parsed or "findings" in parsed or "structure" in parsed):
                return parsed
        except json.JSONDecodeError:
            continue
    for match in _BARE_JSON_RE.finditer(text):
        try:
            parsed = json.loads(match.group(1))
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            continue
    return None


def extract_analysis(activities: Iterable[Any]) -> AgentAnalysis:
    """Best-effort parse of a streamed agent reply into an AgentAnalysis."""
    text = _collect_text(activities)
    result = AgentAnalysis(raw_text=text)

    parsed = _find_analysis_json(text)
    if parsed:
        summary = parsed.get("summary") if isinstance(parsed, dict) else None
        if isinstance(summary, dict):
            result.confirmed_count = summary.get("confirmed_count")
            result.possible_count = summary.get("possible_count")
            conf = summary.get("conformance") or {}
            if isinstance(conf, dict):
                result.verdict = conf.get("verdict")
                result.headline = conf.get("headline")
        result.filename = parsed.get("filename") or parsed.get("originalfilename_")
        findings = parsed.get("findings") or parsed.get("confirmed_findings") or []
        if isinstance(parsed.get("possible_findings"), list):
            findings = list(findings) + parsed["possible_findings"]
        if isinstance(findings, list):
            for f in findings:
                if isinstance(f, dict):
                    rid = (
                        f.get("criterion_id")
                        or f.get("rule_id")
                        or f.get("criterion")
                    )
                    if rid:
                        result.rule_ids.append(str(rid))

    # Fallback: scrape verdict-like phrases from prose if no JSON was found.
    if result.verdict is None:
        m = re.search(r"verdict[:\s]+([A-Za-z\- ]+)", text, re.IGNORECASE)
        if m:
            result.verdict = m.group(1).strip().rstrip(".")
    if result.confirmed_count is None:
        m = re.search(r"(\d+)\s+confirmed", text, re.IGNORECASE)
        if m:
            result.confirmed_count = int(m.group(1))

    return result
