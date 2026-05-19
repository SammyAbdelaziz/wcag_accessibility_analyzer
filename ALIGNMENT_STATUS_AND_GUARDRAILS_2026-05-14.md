# Alignment Status And Guardrails

Date: 2026-05-14

This note captures three things:

1. What code is protected and should be treated as product code.
2. What stays sandbox-only in the workspace repo.
3. Where GitHub, the workspace, ACR, and Azure runtime stand today.

## Current Truth Table

### Canonical GitHub-tracked repo

- Repo folder: `wcag-accessibility-analyzer-repo-v2`
- Branch: `main`
- Commit: `cd357fd`
- Remote: `origin -> https://github.com/SammyAbdelaziz/wcag_accessibility_analyzer.git`
- Status: clean

This is the code source of truth.

### Workspace repo

- Repo folder: `wwwroot`
- Branch: `master`
- Commit: `61fdb8e`
- Remote: no `origin`
- Comparison remote added: `canonical`
- `canonical/main`: `cd357fd`

Important clarification:

- The workspace repo is a different git repo.
- Its working tree currently contains the protected code files in the same state as `canonical/main`.
- Its repo history and many untracked files are not the same as the canonical repo.

### Azure Container Registry

- Registry: `acrwcag1965`
- Running-live tag in Azure today: `v20260511-htmlpdfxlsx`
- Candidate validated tag: `buildcheck-cd357fd-r2`
- Candidate digest: `sha256:a88d40b2d9c0bd458b553a2e220cc2ecb0b3465e0e48de9e3a336c0a1deef5f9`

### Live Azure Container App

- App: `ca-wcag-1965`
- Resource group: `rg-wcag-analyzer`
- Revision mode: `Single`
- Running revision: `ca-wcag-1965--0000004`
- Running image: `acrwcag1965.azurecr.io/wcag-analyzer:v20260511-htmlpdfxlsx`
- Running digest: `sha256:86545adf97940f658080fe6862848e6959d56773393c3db64384999fa92cd698`

## Protected Product Code Inventory

These are the files and directories that should be treated as product code or product tests.

If a change here affects runtime behavior, analyzer coverage, or regression protection, it belongs in the canonical repo and should be promoted intentionally.

### Top-level runtime files

- `function_app.py`
- `host.json`
- `Dockerfile`
- `requirements.txt`

### Analyzer and model code

- `wcag/**`

### Automated tests

- `tests/**`

## What Was Explicitly Preserved

The HTML, PDF, and XLSX analyzer additions you were worried about are preserved in the protected code.

Examples currently present in the protected code slice:

- HTML prerecorded media rules in `wcag/analyzers/html_analyzer.py`
- PDF scanned-image and form-label work in `wcag/analyzers/pdf_analyzer.py`
- XLSX navigation and structure additions in `wcag/analyzers/xlsx_analyzer.py`
- Supporting tests in `tests/test_phase_m_net_new.py`, `tests/test_phase_h_rules.py`, and `tests/test_xlsx_rules_unit.py`

The important operational fact is:

- preserved in canonical GitHub code: yes
- preserved in current workspace working tree: yes
- deployed to live Azure runtime: not yet

## Sandbox-only Workspace Content

These should stay out of the canonical code repo unless there is a deliberate reason to publish them.

### Demo, briefing, and client artifact content

- generated DOCX files
- generated PDF files
- generated HTML exports
- presentation-like client-ready documents
- handoff document drafts and intermediate versions

### Investigation and planning content

- ad hoc milestone summaries
- execution summaries
- feasibility notes
- gap-analysis writeups
- architecture sketches and exploratory notes

### Temporary or generated files

- probe JSON outputs
- temporary report text files
- one-off render or conversion outputs
- calibration outputs

## Working Rule Going Forward

Use this rule to keep the separation clean:

If the change affects runtime behavior, analyzer logic, API behavior, dependency behavior, or test truth, make it in the canonical repo.

If the change is a report, demo artifact, handoff material, generated document, exploratory note, or temporary output, keep it in the workspace repo only.

## Safe Repo Operating Model

### Canonical repo

Use for:

- code changes intended for GitHub
- test changes intended to ship with the code
- deployment-bound changes

### Workspace repo

Use for:

- docs for internal/demo/customer communication
- generated deliverables
- exploratory notes
- temporary scripts that support narrative work but are not part of the product

### Remote setup rule

Do not set the workspace repo `origin` to the production GitHub repo.

Current safe state:

- workspace repo has `canonical` remote for comparison only
- canonical repo has `origin` and remains the only push source for product code

## Deployment-ready Alignment Step

If you want Azure runtime to match the validated GitHub-aligned artifact, the cleanest exact deployment target is the candidate digest, not the mutable tag.

### Exact image to deploy

`acrwcag1965.azurecr.io/wcag-analyzer@sha256:a88d40b2d9c0bd458b553a2e220cc2ecb0b3465e0e48de9e3a336c0a1deef5f9`

### Update command

```powershell
az containerapp update `
  --name ca-wcag-1965 `
  --resource-group rg-wcag-analyzer `
  --image acrwcag1965.azurecr.io/wcag-analyzer@sha256:a88d40b2d9c0bd458b553a2e220cc2ecb0b3465e0e48de9e3a336c0a1deef5f9
```

### Immediate post-deploy checks

1. Confirm the running image:

```powershell
az containerapp show `
  --name ca-wcag-1965 `
  --resource-group rg-wcag-analyzer `
  --query "{revision:properties.latestRevisionName,image:properties.template.containers[0].image,runningStatus:properties.runningStatus}" -o json
```

2. Re-run the live smoke suite against `/api/analyze`.

## Where We Stand Right Now

### Aligned already

- Canonical repo local and GitHub remote
- Workspace working-tree protected code versus canonical protected code
- Candidate ACR image versus canonical GitHub commit lineage

### Not aligned yet

- Live Azure runtime versus canonical GitHub code
- Workspace git history versus canonical git history
- Workspace artifact inventory versus anything suitable for source control in product code

## Recommended Next Steps

1. Continue doing product-code changes in the canonical repo only.
2. Keep the workspace repo as the sandbox for docs and generated artifacts.
3. When ready, deploy the candidate digest to Azure and rerun smoke tests.
4. Only promote future analyzer/test changes from workspace to canonical intentionally and file-by-file.