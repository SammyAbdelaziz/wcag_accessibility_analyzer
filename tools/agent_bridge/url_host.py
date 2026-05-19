"""Local-only loopback HTTP server for hosting files when D2E refuses inline.

LOCAL DEV TOOL — DO NOT DEPLOY.

Spins up an aiohttp server bound to 127.0.0.1, serves a single file once,
and shuts down. The agent must be able to reach loopback — if it can't
(typical for cloud-hosted D2E), use a devtunnel or Azure Blob SAS instead;
this module only handles the loopback case to keep secrets off the network.
"""

from __future__ import annotations

import asyncio
import contextlib
import socket
from pathlib import Path
from typing import AsyncIterator

from aiohttp import web


@contextlib.asynccontextmanager
async def serve_file_loopback(file_path: Path) -> AsyncIterator[str]:
    """Serve ``file_path`` on http://127.0.0.1:<random>/<name> while in scope."""
    if not file_path.is_file():
        raise FileNotFoundError(file_path)

    async def handler(_request: web.Request) -> web.FileResponse:
        return web.FileResponse(file_path)

    app = web.Application()
    app.router.add_get(f"/{file_path.name}", handler)

    runner = web.AppRunner(app)
    await runner.setup()

    # Pick a free port
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()

    site = web.TCPSite(runner, "127.0.0.1", port)
    await site.start()
    try:
        yield f"http://127.0.0.1:{port}/{file_path.name}"
    finally:
        await runner.cleanup()


async def _self_test() -> None:  # pragma: no cover
    test_file = Path(__file__)
    async with serve_file_loopback(test_file) as url:
        print(f"Serving {test_file.name} at {url} (sleeping 2s)")
        await asyncio.sleep(2)


if __name__ == "__main__":  # pragma: no cover
    asyncio.run(_self_test())
