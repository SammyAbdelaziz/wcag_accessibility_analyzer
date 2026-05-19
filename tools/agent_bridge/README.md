# Copilot Studio Test Bridge

> **LOCAL DEV TOOL — DO NOT DEPLOY.**
>
> This bridge is a personal regression harness for pinging the live
> Copilot Studio WCAG agent (`crbee_WCAGReview`) from your workstation. It
> is **not** part of the shipped analyzer, is excluded from the Docker
> build (`tools/` is listed in `.dockerignore`), and is never wired into
> CI.

## What it does

Sends text prompts and file uploads to the live agent via the Direct-to-Engine
API (the same channel the workshop Python PoC uses), captures the streamed
reply activities, and (optionally) compares the agent's analysis against the
local analyzer for the same bytes.

```
fixture file → CopilotStudioBridge.send_file(...)
            → Message Activity with base64 attachment
            → Copilot Studio agent → WCAGPythonReview action
            → Power Automate flow → /api/analyze
            → Python analyzer → agent reply → response_parser → comparator
```

## Prerequisites

1. Python 3.10+ in a local venv (do not pollute the project requirements).
2. `pip install -r tools/agent_bridge/requirements.txt`
3. `cp tools/agent_bridge/.env.example tools/agent_bridge/.env` and fill in
   real values. The defaults point at the workshop env already used by the
   workshop Python PoC, where the Entra app reg
   (`c99f356f-9b9d-4917-aac3-4033fe585282`) already has
   `CopilotStudio.Copilots.Invoke` consent.
4. Confirm the agent's **"Accept files in chat"** toggle is **on** in
   Copilot Studio. Without it, the agent silently drops file activities.

## Run a smoke test

Text-only ping (proves auth + schema name resolution):

```powershell
python -m tools.agent_bridge.smoke --prompt "are you the WCAG agent?"
```

File upload:

```powershell
python -m tools.agent_bridge.smoke --file tests\fixtures\html\sample.html --prompt "Please review."
```

The full streamed activity list is written to
`tools/agent_bridge/logs/smoke_<timestamp>.jsonl`. **Inspect this file** —
it tells you exactly what the agent sent back (text, Adaptive Card,
flow-action result, or error).

## Run the live-agent pytest suite

Marker is opt-in. Default `pytest` runs do **not** execute these tests.

```powershell
pytest -m live_agent tests\test_agent_bridge.py -s
```

Fixture manifest: `tests/agent_bridge_fixtures.json`. Each entry hits the
live agent once and is billed. Keep the list small.

## File layout

```
tools/agent_bridge/
  __init__.py           # package marker + DO-NOT-DEPLOY banner
  bridge.py             # CopilotStudioBridge: text + file send
  token_cache.py        # local MSAL TokenCache (gitignored .json)
  response_parser.py    # extracts analysisjson_ from agent reply
  comparator.py         # tolerant diff vs local analyzer
  url_host.py           # 127.0.0.1 file host (fallback only)
  smoke.py              # CLI: python -m tools.agent_bridge.smoke
  requirements.txt      # bridge-only deps (NOT in project requirements)
  .env.example          # template for env vars
  .env                  # YOUR secrets (gitignored)
  .local_token_cache.json  # MSAL cache (gitignored)
  logs/                 # streamed activity dumps (gitignored)
```

## Known limitations and gotchas

- **Inline base64 attachments may not survive D2E.** If `send_file` returns
  a "I don't see a file" reply, the SDK didn't forward the attachment to
  the orchestrator. Use the hosted-URL path: call
  `url_host.serve_file_loopback(path)` to get a `http://127.0.0.1:<port>/...`
  URL, then pass `content_url=` to `send_file`. If D2E can't reach loopback
  from the cloud, switch to a devtunnel or Azure Blob SAS — the bridge
  accepts any HTTPS URL.
- **D2E is billed.** Don't loop the smoke script.
- **Token cache is local.** Delete `.local_token_cache.json` to force
  re-consent if you change envs or app regs.
- **Schema-name typos fail silently.** A wrong `SCHEMANAME` gives a vague
  "no such agent" 404. Double-check it in Copilot Studio → Settings →
  Advanced → Metadata.
- **This bridge is read-only.** It only calls `start_conversation` and
  message-send operations. No Dataverse writes, no agent edits, no flow
  modifications.

## Why this exists

So we can regression-test the **full chain** — agent routing + skills flow
+ HTTP call + analyzer — without clicking through the Copilot Studio test
pane or Teams. The local pytest suite already covers analyzer correctness;
this bridge covers everything between the user and the analyzer.
