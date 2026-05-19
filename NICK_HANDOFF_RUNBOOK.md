# WCAG Analyzer — Client Deployment Runbook (for Nick)

**Goal:** Stand up the WCAG Analyzer container in your Azure tenant and get a working API URL.
**Time:** ~30–45 minutes.
**You will need:** Owner or Contributor on an existing Resource Group, Azure CLI installed, the source zip we provided.

> Log Analytics, alerting, and custom domains can be added later. This runbook gets you to a working endpoint first.

---

## What you are building

```
[Source zip we sent]
        │
        │ az acr build (Azure builds image remotely — no Docker required locally)
        ▼
[Your Azure Container Registry]   ← image registered here
        │
        │ pulled by
        ▼
[Your Azure Container App]        ← runs the analyzer
        │
        │ HTTPS public endpoint
        ▼
[Power Automate / Copilot Studio] ← we will point this at your URL
```

Only **two new resources** in your tenant:
1. Azure Container Registry (ACR)
2. Azure Container App (with its Container Apps Environment)

That’s it. No Functions plan, no AKS, no storage account.

---

## What you receive from us

A zip file containing the analyzer source code. Inside the root you will see:
- `Dockerfile`
- `function_app.py`
- `requirements.txt`
- `wcag/` (analyzer modules)

You **do not** need Docker installed. Azure builds the image for you.

---

## Step 0 — Set your variables (edit these once)

```powershell
# Edit these before running anything
$RG       = "<your-existing-resource-group>"
$LOCATION = "eastus"                       # or your preferred region
$ACR      = "wcaganalyzeracr$(Get-Random -Maximum 9999)"   # must be globally unique, lowercase
$ENV      = "wcag-analyzer-env"
$APP      = "wcag-analyzer-app"
$IMAGE    = "wcag-analyzer:v1"
$SRC_DIR  = "C:\path\to\unzipped\source"   # folder that contains the Dockerfile
```

---

## Step 1 — Sign in to your tenant

```powershell
az login
az account set --subscription "<your-subscription-id-or-name>"
```

Confirm you are in the right place:

```powershell
az account show --query "{sub:name, tenant:tenantId}" -o table
```

---

## Step 2 — Create the Container Registry (image store)

This is the only place your image will live in your tenant.

```powershell
az acr create `
  --name $ACR `
  --resource-group $RG `
  --sku Standard `
  --admin-enabled true
```

> Admin-enabled is the simplest way to let the Container App pull the image. You can switch to managed identity later if your security policy requires it.

---

## Step 3 — Build and register the image directly in your ACR

This is the key step. **Azure builds the image in the cloud from the source zip.** You do not need Docker locally.

```powershell
cd $SRC_DIR

az acr build `
  --registry $ACR `
  --image $IMAGE `
  --file Dockerfile .
```

Verify it landed:

```powershell
az acr repository show-tags --name $ACR --repository wcag-analyzer -o table
```

You should see `v1` listed.

---

## Step 4 — Create the Container Apps Environment

The environment is the runtime substrate. You create it once.

```powershell
# Make sure the extension is available
az extension add --name containerapp --upgrade

# Register required providers (one-time per subscription)
az provider register --namespace Microsoft.App
az provider register --namespace Microsoft.OperationalInsights

az containerapp env create `
  --name $ENV `
  --resource-group $RG `
  --location $LOCATION
```

> Azure may auto-create a small Log Analytics workspace as part of this. That is fine; you do not have to configure dashboards or alerts now.

---

## Step 5 — Get ACR credentials (for the app to pull the image)

```powershell
$ACR_USER = az acr credential show --name $ACR --query username -o tsv
$ACR_PASS = az acr credential show --name $ACR --query "passwords[0].value" -o tsv
$ACR_SERVER = "$ACR.azurecr.io"
```

---

## Step 6 — Create the Container App

```powershell
az containerapp create `
  --name $APP `
  --resource-group $RG `
  --environment $ENV `
  --image "$ACR_SERVER/$IMAGE" `
  --registry-server $ACR_SERVER `
  --registry-username $ACR_USER `
  --registry-password $ACR_PASS `
  --target-port 80 `
  --ingress external `
  --min-replicas 1 `
  --max-replicas 3 `
  --cpu 1.0 `
  --memory 2.0Gi
```

> The container is the Azure Functions Python base image. It serves on port 80.
> 1 CPU / 2 GiB is enough for normal documents because LibreOffice + Tesseract are bundled inside the image.

---

## Step 7 — Get the public URL

```powershell
$FQDN = az containerapp show --name $APP --resource-group $RG `
  --query properties.configuration.ingress.fqdn -o tsv

"https://$FQDN/api/analyze"
```

Copy this URL. This is what you will hand back to us so we can repoint Power Automate / Copilot Studio.

---

## Step 8 — Smoke test the API

Use any DOCX file you have.

```powershell
$TEST_FILE = "C:\path\to\sample.docx"

curl.exe -X POST "https://$FQDN/api/analyze" `
  -F "file=@$TEST_FILE" `
  -o response.json

Get-Content response.json | Select-Object -First 40
```

You should get back JSON with `confirmed_findings` and `possible_findings`.

> The first request after deployment may take a few seconds longer (cold start). After that, default responses are fast.

---

## Step 9 — (Optional) Test deep mode

The analyzer has three OCR modes:
- `auto` (default): smart, runs OCR only when likely useful
- `false`: never run OCR (fastest)
- `true`: always run OCR (deepest, ~40s)

```powershell
# Smart default — recommended
curl.exe -X POST "https://$FQDN/api/analyze" -F "file=@$TEST_FILE"

# Explicit deep audit
curl.exe -X POST "https://$FQDN/api/analyze?includeOCR=true" -F "file=@$TEST_FILE"
```

You do not need to expose this to end users. We will keep `auto` as the default in the Copilot Studio flow.

---

## Step 10 — Hand the URL back to us

Send back:
1. The full API URL (for example `https://wcag-analyzer-app.<random>.eastus.azurecontainerapps.io/api/analyze`)
2. Confirmation that the smoke test returned JSON

We will update the Power Automate connection to point to your URL. Nothing else changes on the Copilot Studio side.

---

## What you do NOT need to do today

- ❌ Set up Log Analytics dashboards
- ❌ Configure alerts
- ❌ Create a custom domain
- ❌ Set up CI/CD
- ❌ Configure managed identity (admin creds are fine for v1)
- ❌ Install Docker locally

Each of these can be added later without changing the deployment.

---

## Updating the image later

When we ship a new version:
1. We send a new source zip.
2. You re-run **Step 3** with a new tag (for example `wcag-analyzer:v2`).
3. You update the app:

```powershell
az containerapp update `
  --name $APP `
  --resource-group $RG `
  --image "$ACR_SERVER/wcag-analyzer:v2"
```

Container Apps performs a zero-downtime revision swap.

---

## If something fails

| Symptom | Most likely cause | Fix |
|---|---|---|
| `az acr build` fails on push | Wrong working directory; no `Dockerfile` found | `cd` into the unzipped folder containing `Dockerfile` |
| Container App stuck on `Provisioning` | Image pull auth failed | Re-run Step 5 + Step 6, confirm `$ACR_USER` is non-empty |
| 502 / 503 from API URL | Container still cold-starting | Wait 30s and retry; check `az containerapp logs show -n $APP -g $RG` |
| `404` on `/api/analyze` | Used wrong path | Path must be `/api/analyze` exactly |
| Long latency on every request | Min replicas set to 0 | Confirm `--min-replicas 1` was used in Step 6 |

Logs in real time:

```powershell
az containerapp logs show --name $APP --resource-group $RG --follow
```

---

## Summary for your records

You created exactly:
1. **1 ACR** (`$ACR`) — holds the image
2. **1 Container Apps Environment** (`$ENV`) — runtime substrate
3. **1 Container App** (`$APP`) — runs the analyzer, exposes the API

All inside your existing resource group `$RG`. No other Azure services were required.
