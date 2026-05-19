"""Copilot Studio Direct-to-Engine bridge for local regression testing.

LOCAL DEV TOOL — DO NOT DEPLOY.

Reuses the auth + SDK pattern from the workshop Python PoC. Adds a file
upload path (inline base64 attachment first; hosted-URL fallback is provided
by ``url_host.py`` and wired in by the test harness only when needed).

Typical usage from a test::

    from tools.agent_bridge.bridge import CopilotStudioBridge

    bridge = CopilotStudioBridge()
    activities = await bridge.send_text("ping")
    activities = await bridge.send_file(Path("sample.docx"), prompt="Please analyze")

Every call returns the full list of streamed ``Activity`` objects so the
parser layer can inspect text, attachments, and Adaptive Cards.
"""

from __future__ import annotations

import base64
import logging
import mimetypes
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

from dotenv import load_dotenv
from msal import PublicClientApplication

from microsoft_agents.activity import (
    Activity,
    ActivityTypes,
    Attachment,
)
from microsoft_agents.copilotstudio.client import ConnectionSettings, CopilotClient

from .token_cache import LocalTokenCache

logger = logging.getLogger(__name__)

_REQUIRED_ENV_VARS = (
    "COPILOTSTUDIOAGENT__ENVIRONMENTID",
    "COPILOTSTUDIOAGENT__SCHEMANAME",
    "COPILOTSTUDIOAGENT__TENANTID",
    "COPILOTSTUDIOAGENT__AGENTAPPID",
)

_DEFAULT_SCOPES = ["https://api.powerplatform.com/.default"]

_BRIDGE_DIR = Path(__file__).resolve().parent
_DEFAULT_CACHE_PATH = _BRIDGE_DIR / ".local_token_cache.json"
_DEFAULT_ENV_PATH = _BRIDGE_DIR / ".env"


@dataclass
class BridgeConfig:
    environment_id: str
    schema_name: str
    tenant_id: str
    agent_app_id: str
    token_cache_path: Path = _DEFAULT_CACHE_PATH
    scopes: list[str] = field(default_factory=lambda: list(_DEFAULT_SCOPES))

    @classmethod
    def from_env(cls, env_path: Path | None = None) -> "BridgeConfig":
        load_dotenv(env_path or _DEFAULT_ENV_PATH, override=False)
        missing = [k for k in _REQUIRED_ENV_VARS if not os.environ.get(k)]
        if missing:
            raise RuntimeError(
                "Missing required env vars for the agent bridge: "
                + ", ".join(missing)
                + ". Copy tools/agent_bridge/.env.example to .env and fill it in."
            )
        return cls(
            environment_id=os.environ["COPILOTSTUDIOAGENT__ENVIRONMENTID"],
            schema_name=os.environ["COPILOTSTUDIOAGENT__SCHEMANAME"],
            tenant_id=os.environ["COPILOTSTUDIOAGENT__TENANTID"],
            agent_app_id=os.environ["COPILOTSTUDIOAGENT__AGENTAPPID"],
        )


class CopilotStudioBridge:
    """Thin wrapper around CopilotClient for local regression tests."""

    def __init__(self, config: BridgeConfig | None = None):
        self.config = config or BridgeConfig.from_env()
        self._token_cache = LocalTokenCache(str(self.config.token_cache_path))
        self._msal_app = PublicClientApplication(
            client_id=self.config.agent_app_id,
            authority=f"https://login.microsoftonline.com/{self.config.tenant_id}",
            token_cache=self._token_cache,
        )
        self._client: CopilotClient | None = None
        self._conversation_id: str = ""

    # ------------------------------------------------------------------ auth

    def _acquire_token(self) -> str:
        accounts = self._msal_app.get_accounts()
        if accounts:
            silent = self._msal_app.acquire_token_silent(
                self.config.scopes, account=accounts[0]
            )
            if silent and silent.get("access_token"):
                return silent["access_token"]

        interactive = self._msal_app.acquire_token_interactive(scopes=self.config.scopes)
        token = (interactive or {}).get("access_token")
        if not token:
            raise RuntimeError(
                "Failed to acquire Power Platform token. Check that the Entra app "
                f"reg ({self.config.agent_app_id}) has CopilotStudio.Copilots.Invoke "
                f"consent for env {self.config.environment_id}."
            )
        self._token_cache.serialize()
        return token

    def _ensure_client(self) -> CopilotClient:
        if self._client is None:
            settings = ConnectionSettings(
                environment_id=self.config.environment_id,
                agent_identifier=self.config.schema_name,
                cloud=None,
                copilot_agent_type=None,
                custom_power_platform_cloud=None,
            )
            self._client = CopilotClient(settings, self._acquire_token())
        return self._client

    async def _ensure_conversation(self) -> str:
        if self._conversation_id:
            return self._conversation_id
        client = self._ensure_client()
        stream = client.start_conversation(True)
        async for activity in stream:
            conv = getattr(activity, "conversation", None)
            conv_id = getattr(conv, "id", "") if conv else ""
            if conv_id:
                self._conversation_id = conv_id
        if not self._conversation_id:
            raise RuntimeError("start_conversation did not yield a conversation id")
        return self._conversation_id

    def reset_conversation(self) -> None:
        """Force the next call to start a fresh conversation."""
        self._conversation_id = ""

    # ------------------------------------------------------------------ send

    async def send_text(self, prompt: str) -> list[Activity]:
        """Send a plain text prompt; return the full streamed activity list."""
        client = self._ensure_client()
        conv_id = await self._ensure_conversation()
        activities: list[Activity] = []
        async for activity in client.ask_question(prompt, conv_id):
            activities.append(activity)
            if getattr(activity, "type", None) == ActivityTypes.end_of_conversation:
                break
        return activities

    async def send_file(
        self,
        file_path: str | Path,
        prompt: str = "Please analyze the attached file for WCAG issues.",
        content_url: str | None = None,
    ) -> list[Activity]:
        """Send a file to the agent and return streamed activities.

        Without *content_url* (default): sends inline base64 only.  The D2E
        orchestrator recognises the file and calls the connector action, but
        Power Platform cannot materialise binary from the base64 string →
        ``ConnectorActionBadRequest``.

        With *content_url* (devtunnel mode): sends a
        ``application/vnd.microsoft.teams.file.download.info`` attachment whose
        ``content.downloadUrl`` points to the devtunnel URL.  This is the Teams
        channel format that Copilot Studio's orchestrator natively recognises as
        a downloadable file; Power Platform then GETs the URL and forwards the
        binary as ``multipart/form-data`` to the connector.
        """
        path = Path(file_path)
        if not path.is_file():
            raise FileNotFoundError(path)

        mime, _ = mimetypes.guess_type(path.name)
        if not mime:
            mime = "application/octet-stream"

        if content_url:
            # Teams file download info format — the orchestrator treats this as
            # a proper file upload and the connector gets a real binary download.
            file_ext = path.suffix.lstrip(".").lower() or "bin"
            attachment = Attachment(
                content_type="application/vnd.microsoft.teams.file.download.info",
                name=path.name,
                content={
                    "downloadUrl": content_url,
                    "fileType": file_ext,
                    "uniqueId": path.name,
                    "etag": "",
                },
            )
        else:
            # Inline base64 — orchestrator detects the file but connector will
            # get ConnectorActionBadRequest (no devtunnel to serve binary).
            # Use --devtunnel flag for the full working path.
            data = path.read_bytes()
            attachment = Attachment(
                content_type=mime,
                name=path.name,
                content=base64.b64encode(data).decode("ascii"),
            )

        client = self._ensure_client()
        conv_id = await self._ensure_conversation()

        message = Activity(
            type=ActivityTypes.message,
            text=prompt,
            attachments=[attachment],
        )

        activities: list[Activity] = []
        # execute(conversation_id, activity) is the correct SDK call —
        # it sets activity.conversation.id internally before forwarding.
        execute = getattr(client, "execute", None)
        if callable(execute):
            stream = execute(conv_id, message)
        else:
            # Fallback for older SDK versions.
            from microsoft_agents.activity import ConversationAccount
            message.conversation = ConversationAccount(id=conv_id)
            stream = client.ask_question_with_activity(message)

        async for activity in stream:
            activities.append(activity)
            if getattr(activity, "type", None) == ActivityTypes.end_of_conversation:
                break
        return activities


def activities_to_jsonable(activities: Iterable[Activity]) -> list[dict[str, Any]]:
    """Serialize activities to plain dicts for logging."""
    out: list[dict[str, Any]] = []
    for act in activities:
        as_dict = getattr(act, "model_dump", None)
        if callable(as_dict):
            out.append(as_dict(mode="json", exclude_none=True))
            continue
        as_dict = getattr(act, "dict", None)
        if callable(as_dict):
            out.append(as_dict(exclude_none=True))
            continue
        out.append({"_repr": repr(act)})
    return out
