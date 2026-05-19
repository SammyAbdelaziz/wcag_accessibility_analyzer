# WCAG Analyzer - Azure Deployment Runbook for Nick

Repo-backed evaluation guide.

This version is intentionally anchored to the repo documentation so the Word handoff stays aligned with the source material.

If this document and the repo ever disagree, follow these files first:

- repo-public/deploy/azure-container-apps.md
- repo-public/deploy/SMOKE_TEST.md
- repo-public/SECURITY.md
- repo-public/docs/turning-it-off.md

## Outcome

By the end of this runbook you should have:

- A container image built into your Azure Container Registry.
- A Container App running the analyzer behind an HTTPS URL.
- A green smoke test against the live endpoint.
- A URL ready to hand back to Sam for the next integration step.

## What Nick Owns

- Create or choose the evaluation resource group.
- Build the image from the public repo into your Azure Container Registry.
- Create the Container App and verify the endpoint is up.
- Run the smoke test and confirm the API returns structured JSON.
- Send the final URL back to Sam.

## What Sam Owns After That

- Repoint the Power Automate flow to your URL.
- Keep the Copilot Studio side pointed at that updated flow.
- Handle any follow-on integration work described in COPILOT_STUDIO_INTEGRATION_GUIDE.md.

## What You Need Before You Start

- An Azure subscription where you can create resources.
- Permissions to create an Azure Container Registry, a Container Apps environment, and a Container App.
- Azure Portal access.
- Azure CLI available in Cloud Shell.
- The public repo URL:
  https://github.com/SammyAbdelaziz/wcag_accessibility_analyzer.git
- A dedicated evaluation resource group if possible. If you already have one, you can reuse it.

## Deployment Steps

## Step 1 - Sign in and choose the resource group

Use the Azure Portal at https://portal.azure.com.

- Sign in to the correct tenant.
- If you already have a dedicated evaluation resource group, reuse it.
- If you do not, create one now from Resource groups -> Create.
- Keep the resource group and region consistent across the resources below.

## Step 2 - Create the Azure Container Registry

In the Azure Portal:

- Search for Container registries and click Create.
- Put the registry in the same resource group you chose in Step 1.
- Choose a globally unique registry name.
- Use Basic SKU for evaluation.
- After creation, open Settings -> Access keys and enable Admin user for the simplest evaluation path.
- Note the login server value. It will look like your-registry.azurecr.io.

Why this exists:

The registry is where the analyzer image will live inside your tenant.

## Step 3 - Build the image from the public repo in Cloud Shell

Open Cloud Shell from the top bar of the Azure Portal and run:

```bash
git clone https://github.com/SammyAbdelaziz/wcag_accessibility_analyzer.git
cd wcag_accessibility_analyzer

az acr build \
  --registry <YOUR_ACR_NAME> \
  --image wcag-analyzer:poc \
  .
```

Notes:

- Replace <YOUR_ACR_NAME> with the registry name only, not the full login server.
- The build runs in Azure Container Registry, so Docker is not required on your local machine.
- When the build finishes, the image should be present in your registry as wcag-analyzer:poc.

## Step 4 - Create the Container Apps environment

Back in the Azure Portal:

- Search for Container Apps and click Create.
- On the Basics tab, choose the same resource group and region.
- Start creating the Container App, and when Azure asks for the Container Apps environment, create a new one in the same region.
- Use the Consumption plan for evaluation.

Why this exists:

The environment is the managed runtime boundary that hosts the Container App.

## Step 5 - Configure the container image

On the Container tab of the Container App create flow:

- Image source: Azure Container Registry.
- Registry: the ACR you created in Step 2.
- Image: wcag-analyzer.
- Image tag: poc.
- CPU / Memory: 1.0 CPU / 2.0 Gi.
- If Azure prompts for registry pull credentials, use the ACR admin-enabled path from Step 2.

Why this matters:

This is the point where the Container App is told exactly which analyzer image to run.

## Step 6 - Configure ingress

On the Ingress tab:

- Enable ingress.
- Accept traffic from anywhere for evaluation only.
- Set target port to 80.
- Use HTTP transport defaults.

Important:

This public ingress is for evaluation only. The repo security guidance says not to leave the endpoint public without an authentication layer for longer-term use.

## Step 7 - Review and create the Container App

- Review the configuration.
- Click Create.
- Wait for provisioning to finish.
- Open the newly created Container App once deployment succeeds.

## Step 8 - Capture the public URL

In the Container App:

- Open Overview.
- Copy the Application URL.
- Your analyzer endpoint will be that URL with /api/analyze appended.

Example:

```text
https://<your-app-url>/api/analyze
```

## Step 9 - Smoke test the endpoint

Use the repo smoke-test flow. The repo already includes bundled sample files under samples/.

From Cloud Shell, while inside the cloned repo folder:

```bash
curl -sS -X POST \
  -F "file=@samples/sample.docx" \
  https://<your-app-url>/api/analyze \
  | jq '.'
```

What you want to see:

- HTTP 200 response.
- A JSON payload.
- A findings array present in the response.
- file_type matching the uploaded file.

If jq is not available, this is also fine:

```bash
curl -sS -X POST \
  -F "file=@samples/sample.docx" \
  https://<your-app-url>/api/analyze
```

You can also try samples/sample.pptx after DOCX passes.

## What Happens Next

After Step 9 is green:

- Send Sam the full analyze URL.
- Confirm that the smoke test returned JSON successfully.
- Sam will repoint Power Automate to your URL.
- Copilot Studio integration happens after that handoff, not during the deployment steps above.

If someone wants the deeper integration details, use COPILOT_STUDIO_INTEGRATION_GUIDE.md as the next document, not this runbook.

## Optional Follow-Ups

These are useful, but not required for the first successful evaluation deployment:

- Turn on Log Analytics for logs and metrics.
- Set minimum replicas to 1 if cold-start delay becomes annoying.
- Replace ACR admin credentials with Managed Identity plus AcrPull.
- Add a custom domain only if the evaluation needs a stable friendly URL.

## Evaluation Boundaries

This project is a proof of concept, not a production-ready service.

Key repo-backed boundaries:

- The code does not implement authentication or authorization.
- The code does not implement rate limiting.
- The code does not provide production-grade audit controls by itself.
- Uploaded documents are read into memory for analysis; hosting logs and traces are your responsibility.

For anything beyond a short evaluation window, put the service behind an authentication layer and route it through your normal engineering and security review path.

## Turn It Off or Choose a Permanent Path

Turn the evaluation deployment off when any of these becomes true:

- The evaluation window is over.
- The endpoint is still public and unauthenticated.
- A non-evaluator starts sending traffic.
- Real or potentially sensitive documents are being uploaded.
- You see unexpected traffic patterns.

Fast off options from the repo:

- Disable ingress on the Container App.
- Scale the app to zero.
- Delete the Container App.
- Delete the resource group if it exists only for this evaluation.

If the evaluation succeeds and the capability is wanted long-term, do not promote this evaluation footprint as-is. Re-platform it through the standard engineering path with auth, networking, monitoring, patching, and ownership in place.

## Final Handoff Checklist

- Image built successfully in ACR.
- Container App provisioned successfully.
- Public analyze URL captured.
- Smoke test returned valid JSON.
- URL sent back to Sam.