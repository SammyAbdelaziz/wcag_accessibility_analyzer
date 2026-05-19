"""Smoke-test CLI for the agent bridge.

LOCAL DEV TOOL — DO NOT DEPLOY.

Examples::

    # Text ping
    python -m tools.agent_bridge.smoke --prompt "are you the WCAG agent?"

    # File upload (inline base64 — may hit ConnectorActionBadRequest)
    python -m tools.agent_bridge.smoke --file tests/fixtures/html/sample.html

    # File upload via devtunnel (recommended — lets Power Platform download the
    # file as binary, which the connector needs to build multipart/form-data)
    python -m tools.agent_bridge.smoke --file tests/fixtures/html/sample.html --devtunnel

    # Explicit prompt
    python -m tools.agent_bridge.smoke --file C:/path/to/doc.docx --devtunnel \\
        --prompt "Review this document for WCAG issues."

The full streamed activity list is written to
``tools/agent_bridge/logs/<timestamp>.jsonl`` for inspection.

--devtunnel prerequisites
-------------------------
1. ``devtunnel`` is on PATH  (run ``devtunnel --version`` to verify)
2. You are signed in         (run ``devtunnel user login``)
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

from .bridge import CopilotStudioBridge, activities_to_jsonable

LOG_DIR = Path(__file__).resolve().parent / "logs"


def _write_log(activities) -> Path:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = LOG_DIR / f"smoke_{stamp}.jsonl"
    with out.open("w", encoding="utf-8") as f:
        for entry in activities_to_jsonable(activities):
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return out


def _print_text_replies(activities) -> None:
    for act in activities:
        text = getattr(act, "text", None)
        if text:
            print(f"[agent] {text}")


async def _main_async(args: argparse.Namespace) -> int:
    bridge = CopilotStudioBridge()
    if args.file:
        file_path = Path(args.file)
        if args.devtunnel:
            from .url_host import serve_file_loopback
            from .devtunnel_host import expose_port_via_devtunnel

            async with serve_file_loopback(file_path) as loopback_url:
                # loopback_url = "http://127.0.0.1:{port}/{filename}"
                port = int(loopback_url.split(":")[2].split("/")[0])
                print(f"[bridge] Local file server: {loopback_url}")
                print(f"[bridge] Starting devtunnel on port {port} ...")
                async with expose_port_via_devtunnel(port) as tunnel_base:
                    content_url = f"{tunnel_base}/{file_path.name}"
                    print(f"[bridge] Public contentUrl: {content_url}")
                    activities = await bridge.send_file(
                        file_path,
                        prompt=args.prompt or "Please analyze.",
                        content_url=content_url,
                    )
        else:
            activities = await bridge.send_file(
                file_path, prompt=args.prompt or "Please analyze."
            )
    else:
        activities = await bridge.send_text(args.prompt or "ping")

    log_path = _write_log(activities)
    print(f"\n[bridge] {len(activities)} activities logged to {log_path}\n")
    _print_text_replies(activities)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Smoke-test the Copilot Studio bridge.")
    parser.add_argument("--prompt", help="Text prompt to send.")
    parser.add_argument("--file", help="Optional file path to attach.")
    parser.add_argument(
        "--devtunnel",
        action="store_true",
        help=(
            "Expose the file via devtunnel so Power Platform can download it "
            "as binary (fixes ConnectorActionBadRequest). Requires devtunnel "
            "on PATH and `devtunnel user login`."
        ),
    )
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    if args.verbose:
        logging.basicConfig(level=logging.INFO)
    return asyncio.run(_main_async(args))


if __name__ == "__main__":
    sys.exit(main())
