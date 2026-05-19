# Analyze Custom Connector Setup

This is the cleanest Phase 1 path for replacing the current raw HTTP analyze flow with a custom connector.

## What This Replaces

Current state:

- Copilot Studio action `WCAG Python Review`
- Backed by a skills flow
- Flow uses a raw `Http` action to call the live analyzer container

Target state:

- A custom connector action for `analyze`
- Added to the Copilot Studio agent as a connector tool
- No raw `Http` action needed for analysis

Remediation stays out of scope for now.

## Files Created For This

- `custom-connectors/wcag-analyze-custom-connector.swagger.json`

That file is a starter Swagger 2.0 definition for the current live analyze endpoint.

## Design Choice

Use multipart file upload, not raw octet-stream.

Why:

- The live backend already supports multipart with a `file` field.
- This is cleaner for a custom connector than the current raw-body flow workaround.
- It avoids relying on the `filename` query-string fallback used by the existing flow.

## Step 1 - Import the custom connector

In Power Apps or Power Automate, in the same environment as the Copilot Studio agent:

1. Go to Solutions.
2. Open an unmanaged solution you use for agent assets.
3. Select New custom connector.
4. Choose Import an OpenAPI file.
5. Upload `custom-connectors/wcag-analyze-custom-connector.swagger.json`.
6. Name it `WCAG Analyze`.

## Step 2 - Review connector settings

On the connector pages, confirm these values:

- Scheme: `https`
- Host: `wcag-analyzer-app.jollyflower-83892956.eastus2.azurecontainerapps.io`
- Base URL: `/api`
- Authentication: `No authentication` for the current live container path

Use the client's host for the final connector, not the personal validation host.
If the target host changes later, update the `host` field before import or edit it in the connector UI.

## Step 3 - Review the action definition

Imported action should look like this conceptually:

- Operation: `AnalyzeDocument`
- Verb: `POST`
- Path: `/analyze`
- Required input: `file`
- Optional input: `includeOCR`

Recommended parameter behavior:

- `file`: important
- `includeOCR`: advanced, default `auto`

Recommended OCR behavior by format:

- DOCX/PPTX: `auto` by default, `true` only for image-heavy or scanned content, `false` for fastest text-first review.
- PDF: `auto` when the file may be scanned or image-only, `true` only when the user explicitly wants the deepest OCR review, `false` for born-digital PDFs.
- HTML/XLSX: leave at `false` or `auto`; OCR is not needed for normal Phase 1 use.

## Step 4 - Test the connector

On the Test tab:

1. Create the connection.
2. Upload a sample DOCX or PPTX.
3. Leave `includeOCR` as `auto`.
4. Run the test.

Then run one PDF test as well:

1. Upload a representative PDF.
2. Start with `includeOCR=false` if the PDF is likely born-digital.
3. Use `includeOCR=auto` if the PDF may be scanned or image-only.

Pass criteria:

- HTTP 200
- JSON body returned
- `file_type` matches the uploaded document
- `summary.confirmed_count` and `summary.possible_count` are present
- `structure.image_count` is present when the response includes image structure data

Do this before wiring it into Copilot Studio.

## Step 5 - Add it to Copilot Studio

In Copilot Studio:

1. Open the agent.
2. Go to Tools.
3. Select Add a tool.
4. Choose Connector.
5. Find the new custom connector.
6. Choose the `Analyze document` action.
7. Save the tool.

After that, pull the updated agent locally if you want me to edit the action YAML.

## Step 6 - Validate the file input mapping

This is the most important check.

You want to confirm the connector action can be invoked with the uploaded attachment cleanly.

What to test in the agent:

1. Upload a supported file.
2. Ask for a WCAG review.
3. Confirm the tool runs.
4. Confirm the tool receives the file rather than only plain text metadata.

If that works, the analyze path can move off the current raw HTTP flow.

If the file input mapping is awkward in Copilot Studio, the fallback is still acceptable:

- Keep a very thin skills flow
- Replace the raw `Http` action inside that flow with the custom connector action

That still removes direct HTTP from the solution.

## Step 7 - Update the agent behavior

Once the tool exists, the current action contract will not be identical to the old flow.

The old flow returned these helper outputs:

- `analysisjson_`
- `originalfilename_`
- `image_count`

The custom connector returns the actual analyzer JSON directly.
For image counts, use the raw response field `structure.image_count` when present.

That means one of these needs to happen next:

1. Update the agent instructions/tool description to use the raw JSON response directly.
2. Add a small compatibility layer later if you still want helper fields like `image_count`.

For Phase 1, option 1 is the simpler path.

## Recommended Tool Description

When you pull the connector action locally, I recommend shaping it roughly like this:

- Display name: `Analyze document for WCAG findings`
- Model description: `Analyzes an uploaded docx, pptx, pdf, xlsx, or html file and returns confirmed and possible WCAG findings with evidence and remediation guidance.`

## What I Can Change After You Add It

Once the connector tool exists in the agent and you pull the files locally, I can:

1. Edit the action YAML descriptions.
2. Tighten the model description so the orchestrator routes to it cleanly.
3. Update the agent instructions so they expect the connector response instead of the old flow output shape.
4. Help you decide whether to remove the old `WCAG Python Review` flow action entirely.

## Practical Recommendation

Do not remove the old analyze flow first.

Safer sequence:

1. Add the custom connector.
2. Test it directly.
3. Add it to the agent.
4. Verify the file mapping works.
5. Then retire or disconnect the old flow.