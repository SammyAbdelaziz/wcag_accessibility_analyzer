"""Devtunnel integration for the agent bridge.

LOCAL DEV TOOL — DO NOT DEPLOY.

Creates an ephemeral anonymous devtunnel that exposes a local port to the
internet so Power Platform's connector runtime can download the test file as
a proper binary stream, which it then forwards to the WCAG analyzer endpoint
as ``multipart/form-data``.

Why this is needed
------------------
Copilot Studio's D2E channel delivers inline base64 attachments to the
orchestrator, but when the orchestrator calls a custom connector action with
``type: file`` parameter, Power Platform needs a downloadable URL — it won't
materialize binary from inline base64 content. Providing a ``contentUrl`` on
the attachment fixes this: the connector runtime GETs the file from the URL
and streams it as the multipart ``file`` field.

Usage::

    from tools.agent_bridge.url_host import serve_file_loopback
    from tools.agent_bridge.devtunnel_host import expose_port_via_devtunnel

    async with serve_file_loopback(file_path) as loopback_url:
        port = int(loopback_url.split(":")[2].split("/")[0])
        async with expose_port_via_devtunnel(port) as tunnel_base:
            content_url = f"{tunnel_base}/{file_path.name}"
            # pass content_url to bridge.send_file(...)
"""

from __future__ import annotations

import asyncio
import contextlib
import re
from typing import AsyncIterator

# Matches URLs like https://abc123-8080.use.devtunnels.ms (all PP regions)
_TUNNEL_URL_RE = re.compile(
    r"https://[\w-]+-\d+\."        # tunnel-id-PORT.
    r"(?:use|euw|eas|sea|aue|cac|weu|usw|eus|eus2)"  # region slug
    r"[\w.-]*"                      # optional extra segments
    r"\.devtunnels\.ms"
)

_CONNECT_TIMEOUT = 45.0  # seconds to wait for devtunnel to emit its URL


async def _read_tunnel_url(stream: asyncio.StreamReader, timeout: float) -> str:
    """Read lines from the devtunnel process until the public URL appears."""
    loop = asyncio.get_running_loop()
    deadline = loop.time() + timeout
    lines_seen: list[str] = []

    while True:
        remaining = deadline - loop.time()
        if remaining <= 0:
            break
        try:
            raw = await asyncio.wait_for(stream.readline(), timeout=remaining)
        except asyncio.TimeoutError:
            break
        if not raw:
            break
        line = raw.decode(errors="replace")
        lines_seen.append(line.rstrip())
        m = _TUNNEL_URL_RE.search(line)
        if m:
            return m.group(0).rstrip("/")

    recent = "\n".join(lines_seen[-10:]) if lines_seen else "(no output)"
    raise RuntimeError(
        f"devtunnel did not emit a public URL within {timeout}s.\n"
        "Prerequisites:\n"
        "  1. devtunnel is on PATH (run `devtunnel --version` to verify)\n"
        "  2. You are signed in (`devtunnel user login`)\n"
        f"Last devtunnel output:\n{recent}"
    )


@contextlib.asynccontextmanager
async def expose_port_via_devtunnel(
    local_port: int,
    connect_timeout: float = _CONNECT_TIMEOUT,
) -> AsyncIterator[str]:
    """Start ``devtunnel host`` for *local_port* and yield the public HTTPS base URL.

    The tunnel uses ``--allow-anonymous`` so no extra auth header is needed.
    The yielded URL has no trailing slash, e.g.::

        https://abc123-8080.use.devtunnels.ms

    Add ``/<filename>`` to build the full ``contentUrl``.
    """
    proc = await asyncio.create_subprocess_exec(
        "devtunnel", "host",
        "--port-numbers", str(local_port),
        "--allow-anonymous",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )
    assert proc.stdout is not None  # always set when PIPE

    try:
        tunnel_base = await _read_tunnel_url(proc.stdout, timeout=connect_timeout)
    except Exception:
        proc.kill()
        with contextlib.suppress(asyncio.TimeoutError):
            await asyncio.wait_for(proc.wait(), timeout=5)
        raise

    try:
        yield tunnel_base
    finally:
        proc.kill()
        with contextlib.suppress(asyncio.TimeoutError, ProcessLookupError):
            await asyncio.wait_for(proc.wait(), timeout=5)
