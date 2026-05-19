"""Compare agent-side analysis against local analyzer ground truth.

LOCAL DEV TOOL — DO NOT DEPLOY.

The local analyzer is treated as truth: if the agent disagrees, the agent
(or the flow shape, or the parser) is wrong. The comparison is tolerant —
the agent layer may summarize or drop optional fields, so we only require
the agent to be *consistent* with local truth on a small set of fields.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .response_parser import AgentAnalysis


@dataclass
class ComparisonResult:
    ok: bool
    mismatches: list[str] = field(default_factory=list)
    local_summary: dict[str, Any] = field(default_factory=dict)
    agent_summary: dict[str, Any] = field(default_factory=dict)

    def __str__(self) -> str:  # pragma: no cover - human aid
        lines = [f"ok={self.ok}"]
        if self.mismatches:
            lines.append("mismatches:")
            lines.extend(f"  - {m}" for m in self.mismatches)
        lines.append(f"local : {self.local_summary}")
        lines.append(f"agent : {self.agent_summary}")
        return "\n".join(lines)


def _local_summary_from_factsheet(fs: Any) -> dict[str, Any]:
    """Extract a comparable summary dict from a local FactSheet object.

    Supports both the FactSheet object (with ``confirmed_findings`` /
    ``possible_findings`` / ``summary``) and its ``to_dict()`` form.
    """
    if hasattr(fs, "to_dict") and callable(fs.to_dict):
        as_dict = fs.to_dict()
    elif isinstance(fs, dict):
        as_dict = fs
    else:
        as_dict = {
            "confirmed_findings": [
                f.to_dict() if hasattr(f, "to_dict") else f
                for f in (getattr(fs, "confirmed_findings", None) or [])
            ],
            "possible_findings": [
                f.to_dict() if hasattr(f, "to_dict") else f
                for f in (getattr(fs, "possible_findings", None) or [])
            ],
            "summary": getattr(fs, "summary", None),
        }

    summary = as_dict.get("summary") or {}
    if hasattr(summary, "to_dict"):
        summary = summary.to_dict()

    confirmed = as_dict.get("confirmed_findings") or []
    possible = as_dict.get("possible_findings") or []

    rule_ids: list[str] = []
    for src in (confirmed, possible):
        for f in src:
            if isinstance(f, dict):
                rid = f.get("criterion_id") or f.get("rule_id") or f.get("criterion")
            else:
                rid = (
                    getattr(f, "criterion_id", None)
                    or getattr(f, "rule_id", None)
                    or getattr(f, "criterion", None)
                )
            if rid:
                rule_ids.append(str(rid))

    verdict = None
    if isinstance(summary, dict):
        conf = summary.get("conformance") or {}
        if isinstance(conf, dict):
            verdict = conf.get("verdict")
        confirmed_count = summary.get("confirmed_count", len(confirmed))
        possible_count = summary.get("possible_count", len(possible))
    else:
        confirmed_count = len(confirmed)
        possible_count = len(possible)

    return {
        "confirmed_count": int(confirmed_count) if confirmed_count is not None else len(confirmed),
        "possible_count": int(possible_count) if possible_count is not None else len(possible),
        "verdict": verdict,
        "rule_ids": sorted(set(rule_ids)),
    }


def _maybe_int(v: Any) -> int | None:
    try:
        return int(v) if v is not None else None
    except (TypeError, ValueError):
        return None


def compare(
    local: Any,
    agent: AgentAnalysis,
    *,
    count_tolerance: int = 1,
    require_verdict_match: bool = False,
) -> ComparisonResult:
    """Compare a local analyzer result with the agent's reply.

    ``local`` may be either a FactSheet-shaped object (preferred) or a
    pre-summarized dict with the same keys as ``_local_summary_from_factsheet``.
    """
    if isinstance(local, dict):
        local_summary = local
    else:
        local_summary = _local_summary_from_factsheet(local)

    agent_summary = {
        "confirmed_count": _maybe_int(agent.confirmed_count),
        "possible_count": _maybe_int(agent.possible_count),
        "verdict": agent.verdict,
        "rule_ids": sorted(set(agent.rule_ids)),
    }

    mismatches: list[str] = []

    if not agent.has_data:
        mismatches.append("agent reply contained no parseable analysis data")

    a_conf = agent_summary["confirmed_count"]
    l_conf = local_summary.get("confirmed_count")
    if a_conf is not None and l_conf is not None and abs(a_conf - l_conf) > count_tolerance:
        mismatches.append(
            f"confirmed_count differs: local={l_conf} agent={a_conf} tolerance={count_tolerance}"
        )

    if require_verdict_match:
        if agent_summary["verdict"] and local_summary.get("verdict") and (
            agent_summary["verdict"].strip().lower() != str(local_summary["verdict"]).strip().lower()
        ):
            mismatches.append(
                f"verdict differs: local={local_summary['verdict']!r} agent={agent_summary['verdict']!r}"
            )

    # Top rule overlap: agent should mention at least one of the local rule IDs
    # if either side reports any findings.
    a_rules = set(agent_summary["rule_ids"])
    l_rules = set(local_summary.get("rule_ids") or [])
    if l_rules and a_rules and not (a_rules & l_rules):
        mismatches.append(
            f"no overlap in reported rule IDs (local sample={sorted(l_rules)[:5]}, agent sample={sorted(a_rules)[:5]})"
        )

    return ComparisonResult(
        ok=not mismatches,
        mismatches=mismatches,
        local_summary=local_summary,
        agent_summary=agent_summary,
    )
