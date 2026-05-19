# WCAG Analyzer — Nick Update Runbook (v1.0.1-phase1)

**Release date:** 2026-05-18  
**GitHub repo:** https://github.com/SammyAbdelaziz/wcag_accessibility_analyzer.git  
**Your existing Container App:** `wcag-analyzer-app`  
**Your live endpoint:** https://wcag-analyzer-app.jollyflower-83892956.eastus2.azurecontainerapps.io

---

## What You Need Before Starting

Replace these two values in every command below:

```
<YOUR_ACR_NAME>        → your Azure Container Registry name only (no .azurecr.io)
<YOUR_RESOURCE_GROUP>  → your resource group name
```

Everything else — the Container App name, the repo URL, the image tag — is already filled in for you.

---

## Steps — Open Azure Portal → Cloud Shell (Bash) → Paste and Run

```bash
# If the repo is not already in Cloud Shell, clone it
if [ ! -d wcag_accessibility_analyzer ]; then
  git clone https://github.com/SammyAbdelaziz/wcag_accessibility_analyzer.git
fi

# Move into the repo
cd wcag_accessibility_analyzer

# Pull the latest approved code from main
git fetch origin
git checkout main
git pull origin main

# Make sure the Container Apps CLI extension is available
az extension add --name containerapp --upgrade

# Build the updated image into your ACR with a new tag
az acr build \
  --registry <YOUR_ACR_NAME> \
  --image wcag-analyzer:phase1-2026-05-18 \
  --file Dockerfile .

# Point the existing Container App at the new image
az containerapp update \
  --name wcag-analyzer-app \
  --resource-group <YOUR_RESOURCE_GROUP> \
  --image <YOUR_ACR_NAME>.azurecr.io/wcag-analyzer:phase1-2026-05-18

# Confirm the app is now running the new image
az containerapp show \
  --name wcag-analyzer-app \
  --resource-group <YOUR_RESOURCE_GROUP> \
  --query "{fqdn:properties.configuration.ingress.fqdn,image:properties.template.containers[0].image,revision:properties.latestReadyRevisionName}" \
  -o json

# Smoke test the live endpoint from the repo sample
FQDN=$(az containerapp show \
  --name wcag-analyzer-app \
  --resource-group <YOUR_RESOURCE_GROUP> \
  --query properties.configuration.ingress.fqdn \
  -o tsv)

curl -sS -X POST \
  -F "file=@samples/sample.docx" \
  "https://$FQDN/api/analyze" \
  | head -c 1500
```

---

## Expected Results

- **Build step** — Completes with no errors. Last line shows image pushed to your ACR.
- **Update step** — Returns updated app JSON with a new revision name.
- **Show step** — JSON shows:
  - `fqdn`: `wcag-analyzer-app.jollyflower-83892956.eastus2.azurecontainerapps.io`
  - `image`: `<YOUR_ACR_NAME>.azurecr.io/wcag-analyzer:phase1-2026-05-18`
  - `revision`: a new revision name (e.g. `wcag-analyzer-app--xxxxxxx`)
- **Smoke test** — Returns JSON starting with `{"filename": "sample.docx", "file_type": "docx", ...}`

---

## Please Send Back to Sam

Once the smoke test passes, send:

1. The JSON output from the `az containerapp show` command
2. The first part of the JSON from the curl response
3. This confirmation message:

```
Update applied.
Image: <YOUR_ACR_NAME>.azurecr.io/wcag-analyzer:phase1-2026-05-18
Revision: <revision from show output>
Smoke test: PASS
Endpoint: https://wcag-analyzer-app.jollyflower-83892956.eastus2.azurecontainerapps.io/api/analyze
```

---

## Rollback (If Needed)

If the smoke test fails, list revisions and reactivate the last healthy one:

```bash
az containerapp revision list \
  --name wcag-analyzer-app \
  --resource-group <YOUR_RESOURCE_GROUP> \
  --query "[].{name:name,active:active,health:healthState,created:createdTime}" \
  -o table

az containerapp revision activate \
  --name wcag-analyzer-app \
  --resource-group <YOUR_RESOURCE_GROUP> \
  --revision <previous-healthy-revision-name>
```

Then send Sam the error output.

---

## What Changed in This Release (v1.0.1-phase1)

- **Playwright Chromium 148 pre-baked** — no cold-start delay on HTML analysis requests
- **8 hardening controls** — XXE, Zip bomb, SSRF, OOM, format validation, macro stripping, LibreOffice safe-mode, OS package updates
- **523 tests passing** — verified against the published image
- **62 WCAG 2.2 criteria** — 100% Level A, 84% Level AA, 92.9% A+AA combined
