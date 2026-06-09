# WCAG Analyzer AI + Remediation Call Brief

## Executive Position

Copilot Studio can handle the AI assistance layer and orchestration for the first production-facing version. We do not need a separate external AI platform just to suggest alt text, rewrite generic link text, draft document titles, summarize findings, or guide users through review.

The recommended architecture is:

- Copilot Studio orchestrates the user experience.
- Copilot Studio prompt tools generate advisory text where human judgment is needed.
- The WCAG analyzer remains the deterministic evidence engine.
- The remediators apply only selected, approved, structured changes.
- Production readiness is achieved by hardening the API boundary, identity, logging, scale, and governance.

## Cost-Sensitive AI Recommendation

Start with Copilot Studio prompt tools before adding Foundry or a separate Azure OpenAI layer.

Use Copilot Studio AI for:

- Explaining accessibility findings in plain language.
- Suggesting alt text from `advisory_payload.context`.
- Rewriting generic link text.
- Suggesting page, document, slide, heading, or form labels.
- Summarizing before/after remediation results.
- Asking users to approve, edit, or reject AI suggestions.

Add Foundry or a separate AI service only if the client needs:

- Centralized prompt/model versioning outside Copilot Studio.
- Batch evaluation datasets and regression tracking for AI output quality.
- Custom model selection or deployment.
- Advanced image/vision analysis at scale.
- More detailed tracing, observability, and prompt governance.
- A custom agent runtime separate from Copilot Studio.

## Precision Boundary

Accuracy is critical, so AI should not be the source of truth for WCAG findings.

Keep deterministic:

- File type validation.
- OOXML/PDF/DOM parsing.
- Rendered HTML checks.
- OCR extraction.
- Contrast calculations.
- Confidence tiers.
- WCAG finding generation.
- Document patching.

Use AI only for advisory tasks:

- Suggested wording.
- User-friendly explanations.
- Prioritization guidance.
- Review support.

The clean message is: AI advises; deterministic code verifies and applies.

## Remediation Flow

Recommended first production remediation flow:

1. User uploads/selects a document in the Copilot Studio experience.
2. Copilot Studio calls `/api/analyze`.
3. Analyzer returns a FactSheet with findings, evidence, confidence, remediation IDs, and advisory payloads.
4. Copilot Studio shows confirmed issues and separates deterministic fixes from AI-assisted fixes.
5. For advisory payloads, Copilot Studio calls a prompt tool to suggest text.
6. User approves or edits suggestions.
7. Copilot Studio calls `/api/remediate` with selected `remediation_ids` and `remediation_overrides`.
8. Remediator patches the document deterministically.
9. Copilot Studio re-runs `/api/analyze` to verify the improvement.
10. User receives the remediated file plus before/after summary.

## Best First AI Use Cases

Best starting points:

- Alt text suggestions for missing DOCX/PPTX/HTML image descriptions.
- Link text suggestions for generic links like "click here" or "learn more".
- Slide/document title suggestions.
- Form/control label suggestions.
- Summary of top accessibility issues and recommended fix order.

Avoid at first:

- Fully automatic alt text application without review.
- Declaring full legal WCAG conformance from AI.
- Letting AI directly rewrite document XML.
- AI-driven layout fixes without deterministic validation.

## Production-Ready Conversation

Current state is a strong evaluation-ready service with meaningful code hardening. To describe it as production-ready for 35,000 users, the next step is not more AI. The next step is operational hardening.

Production readiness should include:

- Entra-authenticated access path from Copilot Studio/custom connector.
- API Management or equivalent front door for policy, throttling, and logging.
- Managed identity for ACR pull and Azure resource access.
- Image digest pinning instead of mutable tags.
- Centralized logs, metrics, alerts, and retention.
- Capacity planning for large document volume.
- Queue/asynchronous processing for long-running OCR or batch remediation.
- Re-analysis after remediation as proof of change.
- Human approval for AI-generated content before applying fixes.
- Clear ownership, patching, security scanning, and release process.

## Current Remediation Reality

The remediation layer is real today, but it is intentionally scoped. It should be positioned as targeted, deterministic remediation, not full autonomous document repair.

What exists today:

- DOCX and PPTX remediators can patch OOXML directly and return a modified file.
- The analyzer emits `remediation_id` and `remediation_data` so fixes can be selected precisely.
- The `/api/remediate` endpoint re-analyzes the file, applies supported remediations, and returns a patched document.
- The system already supports `remediation_overrides`, which is the handoff point for AI or user-approved text.

Good deterministic fixes today:

- Set missing image alt text when text is provided.
- Add DOCX table header marking.
- Apply DOCX heading styles.
- Fix some heading hierarchy issues.
- Set document title and language.
- Fix link text when `new_text` is provided.
- Adjust explicit text colors in certain contrast cases.
- Increase font sizes in targeted cases.
- Improve spacing in targeted DOCX cases.
- Set content control titles.
- Fix PPTX list levels and title reading order.
- Set PPTX slide title when text is provided.

What should remain review-driven:

- Whether an image is decorative or meaningful.
- The actual wording of alt text.
- The correct purpose of a generic link.
- Whether a chart needs short alt text, long description, or a data table.
- Complex layout/table fixes.
- PDF tag tree remediation.

The practical message: remediation is strongest when the analyzer finds the location and the remediator writes a known safe patch. AI fills wording gaps; it does not directly rewrite the file.

## Improvement Game Plan

### Phase 1: Make Remediation Demo-Ready

Goal: show a credible end-to-end loop tomorrow or shortly after: analyze, suggest, approve, remediate, re-analyze.

Work items:

- Build a Copilot Studio topic path for "Fix accessibility issues".
- Add or expose a prompt tool for alt text suggestions using `advisory_payload`.
- Add or expose a prompt tool for generic link text rewrite.
- In the topic, separate findings into deterministic fixes and AI-assisted fixes.
- Require user approval before calling `/api/remediate` for AI-generated text.
- Re-run `/api/analyze` after remediation and summarize before/after evidence.
- Use a controlled DOCX/PPTX sample with known missing alt text, generic link text, missing title/language, and simple table header issue.

Acceptance criteria:

- User can analyze one DOCX or PPTX.
- User sees top issues grouped by fix type.
- User can approve at least one AI-generated alt text suggestion.
- Remediated file is returned.
- Re-analysis shows the selected finding is resolved or reduced.

### Phase 2: Harden Remediation for Pilot Users

Goal: make remediation reliable enough for pilot use, not just a demo.

Work items:

- Add a remediation capability manifest so Copilot Studio can show exactly which findings are auto-fixable, AI-assisted, or guidance-only.
- Add stricter validation for AI/user overrides, such as max length, no empty alt text unless decorative is explicitly selected, and no placeholder phrases.
- Add remediation dry-run mode: return planned changes without writing the file.
- Add before/after finding comparison in the API response.
- Add regression tests for every supported remediation action.
- Add sample files for each remediation path.
- Improve error messaging when a remediation is skipped because human judgment is required.

Acceptance criteria:

- Each supported remediation has a test fixture.
- Copilot Studio can show "safe auto-fix", "needs approval", and "manual guidance" categories.
- Re-analysis comparison is machine-readable.
- Failed/skipped remediation actions are explainable to a non-developer.

### Phase 3: Improve Vision and PDF Handling

Goal: improve evidence quality for PDFs, scanned documents, charts, diagrams, and image-heavy files without making AI the compliance authority.

Work items:

- Keep current Tesseract OCR as the local baseline for scanned text and image-of-text evidence.
- Add optional Azure Document Intelligence layout extraction for PDFs where local OCR is insufficient.
- Add optional AI vision only for advisory suggestions, such as chart alt text or screenshot descriptions.
- Add a routing rule: only send images/pages to AI vision when the analyzer emits an advisory payload or an uncertainty flag.
- Capture page/image snippets for reviewer context where security policy allows.
- Keep PDF remediation mostly guidance-first unless source documents are available.

Acceptance criteria:

- Scanned/image-only PDFs are clearly triaged.
- Layout/table findings distinguish deterministic evidence from possible/needs-review evidence.
- Vision-generated descriptions are labeled as suggestions and require approval.
- No AI output is used as final WCAG pass/fail evidence.

## Why Consider Document Intelligence?

Document Intelligence is not needed to replace the analyzer. It would be considered as an optional enhancement for document layout and OCR quality, especially for PDFs and scanned documents.

What we can do today without Document Intelligence:

- Parse DOCX/PPTX/XLSX OOXML directly.
- Parse PDF catalog metadata, structure tree presence, form fields, links, images, language, and title.
- Detect untagged PDFs and image-only/scanned PDF signals.
- Run local OCR with Tesseract after rendering pages.
- Detect image-of-text signals.
- Detect possible visual tables using OCR word bounding boxes.
- Sample severe rendered contrast issues from rasterized pages.

What is hard today:

- Reliable table extraction from arbitrary scanned PDFs.
- High-quality layout segmentation for complex PDF pages.
- Robust handwritten text extraction.
- Reading-order comparison between visual layout and PDF tag tree.
- Extracting structured regions from forms that are not proper AcroForms.
- Differentiating multi-column prose from visual tables with high confidence.
- Understanding chart/diagram regions well enough to suggest high-quality descriptions.
- Creating searchable text layers or richer OCR artifacts as part of a PDF workflow.

Where Document Intelligence could help:

- Better OCR and layout extraction than local Tesseract for difficult PDFs.
- Table, paragraph, selection mark, and layout-region extraction.
- High-resolution OCR add-ons for small text.
- Font/layout signals that may improve contrast and text-size evidence.
- Searchable PDF generation for scanned PDFs, if that becomes a supported remediation path.

Where Document Intelligence would not solve the whole problem:

- It does not decide WCAG conformance by itself.
- It does not know whether an image's alt text is semantically equivalent.
- It does not automatically fix PDF tag trees.
- It does not replace the analyzer's WCAG rule engine, evidence model, confidence tiers, or remediation IDs.

Recommended position:

"Document Intelligence is a possible Phase 2/3 enhancement for better PDF and scanned-document extraction. It improves the evidence layer, not the compliance authority. We should keep local OCR as the baseline and only add Document Intelligence where the client needs better PDF layout fidelity, scanned-document support, or higher OCR quality."

## GitHub Isolation Strategy

The current GitHub should be treated as the low-key production/canonical repository. Do not push experimental remediation work directly there until the remediation path is reviewed and intentionally promoted.

Recommended approach:

- Create a separate private development GitHub repository, for example `wcag_accessibility_analyzer_dev` or `wcag_accessibility_analyzer_remediation_lab`.
- Push the current local WIP branch and remediation work to that dev repository.
- Give the other developer access to the dev repository only.
- Keep the canonical/production GitHub remote intact but do not push to it from the remediation branch.
- Use pull requests or patches later to promote selected changes from dev back into canonical production.

Safe local remote pattern:

```text
canonical  -> production/current public repo
dev        -> private development/remediation repo
```

Example workflow:

```text
1. Create a new private GitHub repo.
2. Add it locally as remote `dev`.
3. Push the current remediation branch to `dev`.
4. Ask the other developer to branch from `dev`.
5. Merge through PRs in the dev repo.
6. When ready, cherry-pick or PR reviewed changes into canonical.
```

Important guardrails:

- Do not rename or remove the `canonical` remote.
- Do not force-push to canonical.
- Do not use `latest` production deployment tags from dev builds.
- Use separate ACR image tags for dev, such as `remediation-dev-YYYYMMDD`.
- Keep client/demo docs, sample files, and experimental AI prompts in dev until reviewed.
- If secrets or tenant-specific configs exist locally, exclude them before pushing to any repo.

Recommendation for tomorrow:

"We will keep the current GitHub as the stable/canonical codebase. For remediation and AI-assisted repair, we will create a separate private development repository so another developer can collaborate without touching the production-facing repo. Once the remediation path is reviewed, tested, and accepted, we can promote selected changes back through a controlled PR."

### Phase 4: Productionize for Organization-Scale Rollout

Goal: make the service supportable for a 35,000-user organization.

Work items:

- Put API Management or equivalent policy layer in front of the analyzer.
- Enable Entra-authenticated connector/API access.
- Use managed identity for Azure resource access and ACR pull.
- Pin container image by digest.
- Add queue/asynchronous job handling for long-running OCR or large batch remediation.
- Add telemetry for request counts, file type mix, latency, error rates, remediation success rates, and skipped-remediation reasons.
- Define data retention and logging policy.
- Add vulnerability scanning and release gates.
- Define ownership, support, and patching process.

Acceptance criteria:

- Authenticated path is required for all non-local use.
- Capacity and throttling limits are documented.
- Operational dashboard exists.
- Deployment/release process is repeatable.
- Customer security team can review data flow, identity, logging, and retention.

## Developer Workstreams

Use this split if another developer joins the effort.

### Developer A: Analyzer and Remediator Core

- Own `wcag/analyzers/*` and `wcag/remediators/*`.
- Add remediation capability manifest.
- Add dry-run support.
- Add before/after comparison schema.
- Strengthen override validation.
- Add regression fixtures and tests.
- Improve PDF/OCR triage signals.

### Developer B: Copilot Studio and Integration

- Own Copilot Studio topics, prompt tools, custom connector, and user approval flow.
- Build the analyze -> suggest -> approve -> remediate -> re-analyze conversation.
- Create adaptive-card style review surfaces if supported in the client environment.
- Map FactSheet findings into user-friendly categories.
- Handle authentication, connector response formatting, and user-facing error messages.

### Shared Decisions

- Which remediations can be auto-applied?
- Which require user approval?
- Which are guidance-only?
- Is AI allowed to inspect actual images/pages, or only text context?
- Should remediated files overwrite originals or produce new copies?
- What audit trail is required for AI-suggested changes?
- What file size/page count limits apply during pilot?

## Proposed Remediation Classification

| Category | Examples | Recommended Handling |
|---|---|---|
| Safe deterministic | Set document language, set document title from approved value, add table header marker, fix PPTX reading order | Can be applied with user confirmation; no AI required |
| AI-assisted deterministic | Alt text, link text, slide title, form label, heading label | AI suggests; user approves/edits; remediator applies |
| Review-required | Visual table conversion, complex heading restructure, chart long descriptions, color-only meaning | AI can explain and draft guidance; user or specialist decides |
| Guidance-only for now | Arbitrary PDF tag tree repair, complex PDF reading order repair, legal conformance declaration | Provide instructions and evidence; recommend source-file remediation |

## PDF and Vision Positioning

PDFs should be handled carefully in the call. We can analyze many important PDF accessibility issues, but full PDF remediation is a separate level of complexity.

What we can credibly do:

- Detect untagged PDFs.
- Detect image-only/scanned PDF signals.
- Detect missing title/language.
- Detect images missing `/Alt`.
- Detect AcroForm fields missing tooltips/accessibility names.
- Detect links and some generic/empty link issues.
- Detect heading/tag structure issues where the structure tree is available.
- Use OCR/raster checks for image-of-text and severe rendered contrast signals.

What we should avoid promising as immediate auto-remediation:

- Complete PDF/UA repair.
- Correct arbitrary PDF reading order automatically.
- Retagging complex PDFs without manual review.
- Guaranteeing semantic equivalence of AI-generated alt text.

Recommended PDF message:

"For PDFs, the analyzer can provide strong triage and evidence. For remediation, the preferred path is often to fix the source document and re-export a tagged PDF. We can add AI assistance for descriptions and reviewer guidance, but full PDF tag repair should be treated as a later, specialist workflow."

## Tomorrow's Recommended Ask

Use the meeting to align on scope and risk before building more.

Questions to ask the client:

1. Do you want remediation in the first pilot, or only analysis plus guidance?
2. Which file types matter most for remediation: DOCX, PPTX, PDF, XLSX, HTML?
3. Are AI-generated alt text suggestions allowed to use actual image/page content, or only surrounding text?
4. Should users approve every AI-generated suggestion before application?
5. Should remediated files be saved as a new copy with an audit note?
6. What document sensitivity classes are allowed through the analyzer?
7. What latency is acceptable for OCR-heavy or PDF-heavy files?
8. Who owns production support and security patching after pilot?
9. Is the target a pilot group first, or direct scale to the full 35,000-user org?
10. What does success look like: fewer issues found, faster remediation, audit evidence, or user education?

## Recommended Talk Track

"Copilot Studio remains the right orchestration layer because the client wants the experience in the Microsoft 365/Power Platform surface. We can also use Copilot Studio's prompt tools for the AI portions, especially suggested alt text, link text, titles, labels, and plain-language explanations. The analyzer should remain deterministic and evidence-based. The remediator should only apply approved structured changes. That gives us the best balance of cost, precision, governance, and user trust. Foundry or a separate AI layer becomes useful later if the client needs advanced model governance, evals, image-vision scale, or centralized AI lifecycle management."

## Diagram

See [AI_PARTICIPATION_ARCHITECTURE.excalidraw](AI_PARTICIPATION_ARCHITECTURE.excalidraw).
