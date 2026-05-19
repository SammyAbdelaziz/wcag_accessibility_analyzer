# Nick Update Runbook - 2026-05-15

This runbook is for updating an existing WCAG analyzer deployment that was originally created from the public GitHub repo in Azure Cloud Shell.

Use this update path only if the analyzer is already deployed in Nick's Azure environment and the existing process was:

- clone the repo in Cloud Shell
- build into Nick's ACR
- point the existing Container App at that image

## What this update includes

- latest Phase 1 analyzer improvements
- additive PDF OCR support
- fix for Copilot Studio uploads that can arrive as `upload.bin`

## Expected source version

After pulling from `main`, this command should return the current approved commit:

```bash
git rev-parse --short HEAD
```

Expected value:

```text
3990de4
```

## What Nick needs to replace first

- `<YOUR_ACR_NAME>`
- `<YOUR_RESOURCE_GROUP>`
- if needed, `wcag-analyzer-app` with the actual Container App name

## Commands to run in Azure Cloud Shell (Bash)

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

# Optional confidence check - should print 3990de4
git rev-parse --short HEAD

# Make sure the Container Apps CLI extension is available
az extension add --name containerapp --upgrade

# Build the updated image into the existing ACR with a new tag
az acr build \
  --registry <YOUR_ACR_NAME> \
  --image wcag-analyzer:phase1-2026-05-15-fix \
  --file Dockerfile .

# Point the existing Container App at the new image
az containerapp update \
  --name wcag-analyzer-app \
  --resource-group <YOUR_RESOURCE_GROUP> \
  --image <YOUR_ACR_NAME>.azurecr.io/wcag-analyzer:phase1-2026-05-15-fix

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

## Expected result

- ACR build completes successfully
- Container App updates to image tag `phase1-2026-05-15-fix`
- `az containerapp show` returns the app URL, image, and revision
- final `curl` returns JSON from `/api/analyze`

## What Nick should send back

- the JSON output from `az containerapp show`
- the first part of the JSON from the final `curl`

## Important note

This update does not change the existing app URL. It updates the code running behind the existing Container App.
