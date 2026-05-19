# Phase 1 Analyzer Release Handoff

## Current Release State

- Canonical GitHub branch with release changes: `origin/chore/alm-baseline`
- Canonical branch head: `e162746` — adds additive PDF OCR routing on top of the ALM baseline
- Personal validation container app host: `https://ca-wcag-1965.graybay-4e80eca5.eastus2.azurecontainerapps.io`
- Personal validation container app image: `acrwcag1965.azurecr.io/wcag-analyzer@sha256:85df0260236f22ed9d048110e1da85f4a699df57ed8b3decfe3c70a0ba28c111`
- Personal validation latest ready revision: `ca-wcag-1965--0000006`

## What Is In This Release

- Existing Phase 1 analyzer coverage for DOCX, PPTX, HTML, PDF, and XLSX
- Earlier HTML, PDF, and XLSX analyzer expansions already included in the canonical codebase
- Additive PDF OCR routing
  - `includeOCR=false` keeps PDF analysis structural and fastest
  - `includeOCR=auto` enables OCR when the PDF appears scanned or image-only
  - `includeOCR=true` forces deeper PDF OCR review
- ALM baseline assets
  - CI workflow
  - release-candidate build workflow
  - digest-based deploy workflow
  - local build/deploy scripts

## Smoke Validation Summary

Validated against the personal Azure Container App using the canonical release image:

- DOCX: `3 confirmed`, `0 possible`
- HTML: `0 confirmed`, `0 possible`
- XLSX: `1 confirmed`, `0 possible`
- PDF with `includeOCR=true`: `3 confirmed`, `5 possible`

Interpretation:

- Existing non-PDF formats stayed stable in smoke
- PDF OCR increased depth without changing the confirmed PDF baseline for the tested file
- The PDF OCR change is additive, not a replacement for the structural analyzer

## Client Azure CLI Update Command

Use the immutable digest, not a mutable tag.

```powershell
az containerapp update `
  --name <client-container-app-name> `
  --resource-group <client-resource-group> `
  --image acrwcag1965.azurecr.io/wcag-analyzer@sha256:85df0260236f22ed9d048110e1da85f4a699df57ed8b3decfe3c70a0ba28c111
```

If the client app already points at the same registry and has valid pull credentials, that command is enough.

## If The Client Needs A New Container App

Use the same image digest in their create flow instead of a tag.

```powershell
az containerapp create `
  --name <client-container-app-name> `
  --resource-group <client-resource-group> `
  --environment <client-container-app-environment> `
  --image acrwcag1965.azurecr.io/wcag-analyzer@sha256:85df0260236f22ed9d048110e1da85f4a699df57ed8b3decfe3c70a0ba28c111 `
  --target-port 80 `
  --ingress external `
  --registry-server acrwcag1965.azurecr.io `
  --registry-username <acr-username> `
  --registry-password <acr-password>
```

## Copilot Studio Assets

- Copilot Studio instructions draft: `COPILOT_STUDIO_ANALYZER_PHASE1_INSTRUCTIONS.md`
- Custom connector setup guide: `CUSTOM_CONNECTOR_ANALYZE_SETUP.md`
- Custom connector OpenAPI file: `custom-connectors/wcag-analyze-custom-connector.swagger.json`

Important:

- The standalone upload tester is separate from Copilot Studio
- The Copilot Studio prompt is not automatically applied; it is paste-ready content for the agent instructions
- The final custom connector should target the client host, not the personal validation host

## Standalone Upload Tester

A separate tester exists at:

- `standalone_upload_tester.ps1`

Example usage:

```powershell
.\standalone_upload_tester.ps1 -FilePath .\repo-public\samples\sample.docx -IncludeOCR false
.\standalone_upload_tester.ps1 -FilePath .\AZURE_SME_ARCHITECTURE_BRIEF.pdf -IncludeOCR auto
.\standalone_upload_tester.ps1 -FilePath .\AZURE_SME_ARCHITECTURE_BRIEF.pdf -IncludeOCR true -Raw
```

This tester is intentionally outside Copilot Studio and is only for direct upload verification.

## Confidence Statement

Current confidence is strong for a Phase 1 analyzer release:

- Source of truth is now in GitHub on `origin/chore/alm-baseline`
- Personal Azure validation is running the canonical release digest
- Smoke coverage was re-run after the canonical release build
- PDF OCR is additive and optional, not a destructive replacement of existing analysis behavior

## Remaining Optional Work

- Merge `chore/alm-baseline` through a PR into `main`
- Paste the Copilot Studio instructions into the agent
- Update or import the custom connector against the client host
- If desired later, add a browser-based tester; that would require CORS planning, which is why the current standalone tester is PowerShell-based
