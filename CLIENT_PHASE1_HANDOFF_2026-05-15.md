# Phase 1 Analyzer Handoff

## Current Confidence

This is the current Phase 1 analyzer release state as of 2026-05-15.

- Canonical GitHub branch: `chore/alm-baseline`
- Canonical GitHub branch includes:
  - ALM baseline workflows and deployment scripts
  - additive PDF OCR routing
- Canonical branch head: `e162746`
- PDF OCR feature branch also exists separately: `feature/pdf-ocr-phase1`

## Personal Validation Runtime

Validated personal runtime:

- Host: `https://ca-wcag-1965.graybay-4e80eca5.eastus2.azurecontainerapps.io`
- Image: `acrwcag1965.azurecr.io/wcag-analyzer@sha256:85df0260236f22ed9d048110e1da85f4a699df57ed8b3decfe3c70a0ba28c111`
- Revision: `ca-wcag-1965--0000006`

Smoke results on that deployed image:

- DOCX: 3 confirmed, 0 possible
- HTML: 0 confirmed, 0 possible
- XLSX: 1 confirmed, 0 possible
- PDF with forced OCR: 3 confirmed, 5 possible

Interpretation:

- DOCX, HTML, and XLSX behavior remained stable.
- PDF OCR is additive. It increases PDF review depth without changing the confirmed baseline in the smoke sample.

## Best Client Handoff Option

Use the canonical GitHub branch plus the canonical image digest.

There are two valid delivery paths.

### Option A - Fastest if the client can pull from our ACR

Use this image digest directly:

`acrwcag1965.azurecr.io/wcag-analyzer@sha256:85df0260236f22ed9d048110e1da85f4a699df57ed8b3decfe3c70a0ba28c111`

Important:

- This only works if the client Container App can authenticate to `acrwcag1965`.
- If the client does not already have access to our ACR, use Option B instead.

### Option B - Recommended for clean ownership

Have the client build from GitHub into their own ACR, then update their own Container App.

GitHub source:

- Repo: `https://github.com/SammyAbdelaziz/wcag_accessibility_analyzer.git`
- Branch: `chore/alm-baseline`
- Branch head at handoff time: `e162746`

This avoids sharing ACR pull credentials and gives the client full ownership of the image in their tenant.

## Azure CLI Commands

### Option A - Update client Container App to our digest

If the client already has registry access to `acrwcag1965`:

```powershell
az login
az account set --subscription <client-subscription-id-or-name>

az containerapp update \
  --name <client-container-app-name> \
  --resource-group <client-resource-group> \
  --image acrwcag1965.azurecr.io/wcag-analyzer@sha256:85df0260236f22ed9d048110e1da85f4a699df57ed8b3decfe3c70a0ba28c111

az containerapp show \
  --name <client-container-app-name> \
  --resource-group <client-resource-group> \
  --query "{image: properties.template.containers[0].image, revision: properties.latestReadyRevisionName, fqdn: properties.configuration.ingress.fqdn}" \
  --output json
```

### Option B - Build into the client's own ACR, then deploy

```powershell
git clone -b chore/alm-baseline https://github.com/SammyAbdelaziz/wcag_accessibility_analyzer.git
cd wcag_accessibility_analyzer

az login
az account set --subscription <client-subscription-id-or-name>

az acr build \
  --registry <client-acr-name> \
  --image wcag-analyzer:phase1-20260515 \
  .

az containerapp update \
  --name <client-container-app-name> \
  --resource-group <client-resource-group> \
  --image <client-acr-name>.azurecr.io/wcag-analyzer:phase1-20260515

az containerapp show \
  --name <client-container-app-name> \
  --resource-group <client-resource-group> \
  --query "{image: properties.template.containers[0].image, revision: properties.latestReadyRevisionName, fqdn: properties.configuration.ingress.fqdn}" \
  --output json
```

## Post-Deploy Smoke Test

Use one born-digital file and one PDF.

```powershell
$docx = '<path-to-sample.docx>'
$pdf = '<path-to-sample.pdf>'
$host = 'https://<client-fqdn>'

$form = @{ file = Get-Item $docx }
Invoke-RestMethod -Method Post -Uri "$host/api/analyze?includeOCR=false" -Form $form -TimeoutSec 300 | ConvertTo-Json -Depth 8

$form = @{ file = Get-Item $pdf }
Invoke-RestMethod -Method Post -Uri "$host/api/analyze?includeOCR=true" -Form $form -TimeoutSec 300 | ConvertTo-Json -Depth 8
```

Expected Phase 1 behavior:

- born-digital DOCX/PPTX/HTML/XLSX review works normally
- PDF review works without OCR
- PDF OCR is optional and should be used intentionally for scanned or image-only PDFs

## Copilot Studio Alignment

Use these files together:

- `COPILOT_STUDIO_ANALYZER_PHASE1_INSTRUCTIONS.md`
- `CUSTOM_CONNECTOR_ANALYZE_SETUP.md`
- `custom-connectors/wcag-analyze-custom-connector.swagger.json`

Current connector guidance:

- Final connector host should point to the client Container App FQDN
- `includeOCR` should remain an advanced parameter
- Recommended default is `auto`
- Use `true` only for deeper image/scanned-text review

## Recommendation

For the cleanest client handoff today, use Option B.

Reason:

- the code is now in GitHub on the canonical release branch
- the personal runtime is already validated on the canonical image
- the client avoids dependency on our private ACR credentials
- the handoff stays reproducible and supportable
