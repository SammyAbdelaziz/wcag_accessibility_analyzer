"""Pytest hooks for the test suite.

Registers project-specific markers so they don't trigger PytestUnknownMarkWarning.

LOCAL DEV TOOL hooks live here too — see the ``live_agent`` marker for the
Copilot Studio bridge integration tests.
"""

from __future__ import annotations


def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "live_agent: hits the live Copilot Studio WCAG agent via the local bridge. "
        "Opt-in only — run with `pytest -m live_agent`. Requires "
        "tools/agent_bridge/.env to be populated.",
    )
