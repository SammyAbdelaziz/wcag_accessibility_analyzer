# Copilot Studio Custom Connector Feasibility

Date: 2026-05-14

## Current State Confirmed From The Imported Solution

Package inspected:

- `WCAGReviewerDev_2_1_0_1_IMPORT_READY (2).zip`

Relevant exported assets found inside the solution:

- `Workflows/WCAGPythonReview-B62457BF-6101-75B2-8752-686A25335F42.json`
- `Workflows/RemediateFlow-D14C9184-1840-F111-88B4-000D3A36C970.json`
- `botcomponents/crbee_WCAGReview.action.WCAGPythonReview/data`
- `botcomponents/crbee_WCAGReview.action.RemediateFlow/data`
- `botcomponents/crbee_WCAGReview.gpt.default/data`

What the package is doing today:

1. The agent is using two Power Automate skills flows as actions.
2. Those flows call the live Azure container app directly with raw `Http` actions.
3. The live URLs are hardcoded to the current container app.
4. The agent is using generative actions, not classic topic-bound HTTP logic.

## Action Inventory

### 1. WCAG Python Review

Action type today:

- `InvokeFlowTaskAction`

Flow behavior today:

- Triggered as a Copilot Studio skills flow.
- Accepts a file payload.
- Calls:
  - `POST https://ca-wcag-1965.graybay-4e80eca5.eastus2.azurecontainerapps.io/api/analyze`
- Sends the file as raw binary with `Content-Type: application/octet-stream`.
- Returns:
  - `analysisjson_`
  - `originalfilename_`
  - `image_count`

### 2. Remediate Flow

Action type today:

- `InvokeFlowTaskAction`

Flow behavior today:

1. Calls `/api/analyze` on the original file.
2. Calls `/api/remediate` on the same file.
3. Parses the returned `file_b64`.
4. Calls `/api/analyze` again on the remediated file.
5. Computes before/after counts and reduction.
6. Saves the remediated file to OneDrive for Business.
7. Creates a share link.
8. Returns:
  - `analysis_before`
  - `remediationresult_`
  - `analysisafter_`
  - `confirmedbefore_`
  - `afterconfirmed`
  - `confirmedreduction_`
  - `remediatedfile`

This is not a single API call today. It is an orchestration flow.

## Important Technical Reality

The current shipped solution is not using the JSON contract described in `COPILOT_STUDIO_INTEGRATION_GUIDE.md`.

The actual live integration path is simpler and different:

- `/api/analyze` is called with raw request body plus `filename` query string fallback.
- `/api/remediate` is called with raw request body.
- The backend re-analyzes internally when remediation is invoked.

That matters because the custom connector should be designed from the actual running contract, not from the future-state guide.

## Feasibility Assessment

### Analyze action

Feasibility: High

Why:

- The current analyze flow is basically a thin wrapper over one container API call.
- A custom connector can replace that wrapper cleanly.
- Copilot Studio already supports connector tools and custom connectors.

What must be preserved:

- File input.
- Optional filename handling.
- JSON response fields used by the agent.
- `image_count` behavior, either directly from the API response or as a derived field.

### Remediate action

Feasibility: Medium for functional replacement.
Feasibility: Low for exact one-tool parity without another orchestration layer or backend change.

Why:

- The current remediation experience is not just `/api/remediate`.
- It also does before-analysis, after-analysis, delta calculation, file persistence, and share-link creation.
- A single connector action maps most naturally to a single API operation.

So if the requirement is "same expectations as today," a direct one-for-one custom connector swap is not enough by itself.

## Best Migration Options

### Option A. Best practical path

Use a custom connector for the container API, but keep a thin Power Automate flow for remediation orchestration.

Result:

- No raw HTTP actions remain in the flows.
- Analyze can move directly to a connector action if desired.
- Remediation can keep the current before/after/share-link experience.
- Lowest risk to the current agent behavior.

Recommended shape:

1. Custom connector operation: `AnalyzeDocument`
2. Custom connector operation: `RemediateDocument`
3. Copilot Studio action for Analyze: call connector directly
4. Power Automate flow for Remediation: call connector operations plus OneDrive actions

### Option B. Pure connector path

Move both actions fully to custom connector tools and remove Power Automate flows.

This is only recommended if the backend is extended first.

What the backend would need:

- A composite remediation endpoint that returns:
  - analysis before
  - remediation result
  - analysis after
  - confirmed reduction
  - remediated file or downloadable URL

Without that composite endpoint, the current remediation experience is being provided by the flow, not by the API.

## What You Need To Do

### Required user-side portal work

1. Create a custom connector in the target Power Platform environment.
2. Point it at the actual container app host.
3. Define at least two actions:
   - analyze
   - remediate
4. Create a connection for the connector.
5. Add the connector action(s) into the Copilot Studio agent through the UI.
6. If you want full remediation parity, keep or rebuild a thin flow that uses the connector plus OneDrive.

### Recommended implementation order

1. Replace the Analyze flow first.
2. Test file upload, result rendering, and image count behavior.
3. Then decide whether Remediation should stay as a thin orchestration flow or whether the backend should be expanded.

## What I Can Do Next

1. Draft the custom connector action contract from the actual current API.
2. Create a starter Swagger/OpenAPI 2.0 file or a create-from-blank field map for the connector.
3. Propose the exact Copilot Studio tool descriptions so the orchestrator uses them cleanly.
4. If you want, review a pulled connector action package after you add it in the UI.

## Repo State Reminder

As of this review:

- The local workspace repo has uncommitted changes.
- The workspace repo currently has no configured Git remote.
- The previously aligned canonical repo is at commit `cd357fd` on `origin`.
- The currently inspected solution is hardcoded to the live container app URL, so local uncommitted changes are not reflected there unless they are separately pushed and deployed.