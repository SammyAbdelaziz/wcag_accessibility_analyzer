# Next Chat Handoff: Power Automate Flow To Custom Connector

Date: 2026-05-14

## Immediate Goal

The next task is to convert the current Power Automate flow integration in the imported solution from raw HTTP calls to a custom connector approach, starting with the analyze path.

This is not a greenfield design exercise. The solution package, current flow behavior, feasibility notes, and starter Swagger file have already been inspected and prepared.

## Best Starting Point

If possible, start from the existing connector artifacts and imported-solution findings rather than re-discovering the flow behavior.

Primary recommendation:

1. Move the Analyze flow to a custom connector first.
2. Keep Remediation as a thin orchestration flow unless or until the backend grows a composite remediation endpoint.

## Imported Solution Already Inspected

Package inspected:

- `C:\Users\sabdelaziz\Downloads\WCAGReviewerDev_2_1_0_1_IMPORT_READY (2).zip`

Relevant assets previously identified inside the solution:

- `Workflows/WCAGPythonReview-B62457BF-6101-75B2-8752-686A25335F42.json`
- `Workflows/RemediateFlow-D14C9184-1840-F111-88B4-000D3A36C970.json`
- `botcomponents/crbee_WCAGReview.action.WCAGPythonReview/data`
- `botcomponents/crbee_WCAGReview.action.RemediateFlow/data`
- `botcomponents/crbee_WCAGReview.gpt.default/data`

## Current Technical Reality

The imported solution is using Copilot Studio actions backed by Power Automate skills flows.

Today:

1. `WCAG Python Review` is a thin flow that calls the live Azure container app analyze endpoint.
2. `Remediate Flow` is an orchestration flow that does analyze-before, remediate, analyze-after, and file/share-link work.
3. The current flows use raw `Http` actions directly against the live container app.
4. The hardcoded live host is:
   `https://ca-wcag-1965.graybay-4e80eca5.eastus2.azurecontainerapps.io`

Important integration detail:

- The real running integration is based on the actual Azure Function contract in `function_app.py`, not the aspirational future-state contract in `COPILOT_STUDIO_INTEGRATION_GUIDE.md`.

## What The Current Analyze Flow Does

Current action:

- `WCAG Python Review`

Current behavior:

- Calls `POST /api/analyze`
- Existing flow used raw body / octet-stream behavior
- Live backend also supports multipart upload with a `file` field, which is the preferred custom connector shape

Current outputs used by the agent today:

- `analysisjson_`
- `originalfilename_`
- `image_count`

## What The Current Remediate Flow Does

Current action:

- `Remediate Flow`

Current behavior today:

1. Analyze original file
2. Remediate file
3. Re-analyze remediated file
4. Compute before/after counts and reduction
5. Save remediated file to OneDrive for Business
6. Create a share link
7. Return those orchestration results to the agent

This means remediation is not currently just one API call. It is a composed workflow.

## Recommended Migration Position

Best practical path:

- Use a custom connector for `AnalyzeDocument`
- Optionally define `RemediateDocument` in the connector too
- For now, keep a thin Power Automate flow for remediation orchestration so there are no raw HTTP actions left, but the current user experience stays intact

Do not force a pure connector-only remediation design unless the backend is extended to return a full composite response.

## Existing Artifacts Already Created

Feasibility note:

- `C:\Users\sabdelaziz\Desktop\wcag-container-extract\wwwroot\COPILOT_STUDIO_CUSTOM_CONNECTOR_FEASIBILITY.md`

Analyze connector setup guide:

- `C:\Users\sabdelaziz\Desktop\wcag-container-extract\wwwroot\CUSTOM_CONNECTOR_ANALYZE_SETUP.md`

Starter Swagger 2.0 file for analyze connector:

- `C:\Users\sabdelaziz\Desktop\wcag-container-extract\wwwroot\custom-connectors\wcag-analyze-custom-connector.swagger.json`

These are already grounded in the actual running endpoint.

## Current Backend Contract Anchor

Relevant runtime file:

- `C:\Users\sabdelaziz\Desktop\wcag-container-extract\wwwroot\function_app.py`

Current analyze endpoint facts:

- Route: `POST /api/analyze`
- Accepts multipart/form-data with `file`
- Falls back to raw body + `filename` query string when needed
- Supports optional `includeOCR` query parameter with `auto`, `true`, `false`
- Returns structured analyzer JSON with `summary`, `confirmed_findings`, and `possible_findings`

## What The Next Chat Should Do

The next chat should focus on one of these two tracks:

### Track A: Portal-guided implementation

1. Use the starter Swagger file to create the custom connector in the correct Power Platform environment.
2. Validate the connector with a real uploaded DOCX/PPTX/PDF/XLSX/HTML file.
3. Plan the swap from the current `WCAG Python Review` flow to the connector tool.
4. Decide whether remediation remains a thin orchestration flow.

### Track B: Local package review and migration planning

1. Re-read the feasibility note and analyze setup guide.
2. If needed, re-inspect the solution package in Downloads.
3. Prepare exact field mapping and compatibility notes for replacing flow outputs with direct connector outputs.
4. Define how Copilot Studio should consume the connector response.

## Key Constraints To Preserve

1. Do not break current live behavior while experimenting.
2. Replace raw HTTP usage first on Analyze.
3. Use the actual running container contract, not an imagined one.
4. Preserve file upload behavior and connector tool usability in Copilot Studio.
5. Keep remediation parity expectations realistic: exact parity currently requires orchestration.

## If Starting A New Chat, Use This Prompt

Paste this into the new chat:

"Read `CUSTOM_CONNECTOR_NEXT_CHAT_HANDOFF_2026-05-14.md`, `COPILOT_STUDIO_CUSTOM_CONNECTOR_FEASIBILITY.md`, `CUSTOM_CONNECTOR_ANALYZE_SETUP.md`, and `custom-connectors/wcag-analyze-custom-connector.swagger.json`. Then help me convert my current imported Power Automate analyze flow in `WCAGReviewerDev_2_1_0_1_IMPORT_READY (2).zip` into a custom connector-based integration without breaking current behavior. Start with the Analyze path, not Remediation." 

## Recommendation

Best for speed: continue in this chat.

Best for a clean handoff: start a new chat and point it at this file plus the three existing artifacts above.