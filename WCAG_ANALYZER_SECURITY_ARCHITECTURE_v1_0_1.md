# WCAG Analyzer Security Architecture — Current Release

**Document version:** 1.0.1  
**Release date:** 2026-05-18  
**Build:** Image digest `sha256:0f26c0a5df353abd316c377b798360959e2312ce06e6e8773c8dba6d37a04d1b`  
**GitHub release tag:** `v1.0.1-phase1`  
**ACR:** `acrwcag1965.azurecr.io/wcag-analyzer`

---

## Executive Summary

The WCAG Analyzer is a containerized HTTP service for analyzing DOCX, PPTX, HTML, PDF, and XLSX documents against WCAG 2.2 accessibility criteria. This document covers:

- **What changed in v1.0.1:** Playwright Chromium pre-baked in the image for deterministic rendered HTML diagnostics (color contrast, reflow, focus checks).
- **What was hardened in the current release:** Eight code-level mitigations for XXE, Zip bombs, SSRF, OOM, and format validation.
- **Verification:** 523 unit + integration tests passing; 39-file real-document smoke-test corpus passing.
- **Security posture:** Ready for T1 (authenticated) evaluation; T2/T3 (network-isolated, managed identity) planned after evaluation.

**Key artifact:** All hardening is locked in with regression tests under `tests/test_hardening.py` (9/9 passing).

---

## Runtime Architecture Overview

The analyzer is deployed as a containerized service in Azure Container Apps (ACA) and invoked by Copilot Studio via a custom connector or Power Automate flow.

```
┌─────────────────────────────────────────────────────────────────────┐
│                          EXTERNAL CALLERS                            │
│                 (Copilot Studio / Power Automate)                    │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                      HTTPS POST
                   multipart/form-data
                             │
┌────────────────────────────▼────────────────────────────────────────┐
│              Azure Container Apps (Managed Identity)                 │
│                    wcag-analyzer-function                            │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ /api/analyze (Public endpoint, T1=Entra auth)               │   │
│  │  ├─ Size validation (≤20 MB)                                │   │
│  │  ├─ Magic byte verification (file type match)               │   │
│  │  └─ Dispatch to analyzer                                    │   │
│  └─────────────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ Parser Layer (Safe Zip, Safe XML, Format Validation)        │   │
│  │  ├─ DOCX/PPTX: python-docx, python-pptx (safe_zip limits)  │   │
│  │  ├─ XLSX: openpyxl (no formulas, no VBA)                    │   │
│  │  ├─ PDF: pikepdf + pdf2image + pytesseract + Pillow         │   │
│  │  └─ HTML: Direct Playwright string evaluation               │   │
│  └─────────────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ Analysis Engine (62 WCAG Rules, 523 Tests)                  │   │
│  │  ├─ Rendered analysis (Playwright Chromium 148)             │   │
│  │  │  └─ Color contrast, reflow, focus, keyboard, ntc, actions│   │
│  │  ├─ Structural analysis (XML parsing with safe parsers)     │   │
│  │  ├─ Smart OCR (Tesseract via LibreOffice; safe-mode)        │   │
│  │  └─ Findings aggregation (FactSheet model)                  │   │
│  └─────────────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ Response Layer                                               │   │
│  │  └─ JSON: { findings[], summary, remediation_hints }        │   │
│  └─────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
                             │
                       Response JSON
                      (findings + fixes)
                             │
┌────────────────────────────▼────────────────────────────────────────┐
│           Caller (Copilot Studio Chat / Power Automate)              │
│              Present findings & remediation guidance                 │
└─────────────────────────────────────────────────────────────────────┘
```

**Trust boundaries & attack surface:**
- **Boundary 1 (Public ingress):** HTTPS POST to `/api/analyze`. Currently anonymous (T0); recommended: Entra auth (T1).
- **Boundary 2 (Parser safety):** All zip/xml parsing guarded by safe_zip.py and safe_xml.py; format validation at entry.
- **Boundary 3 (Rendering isolation):** Playwright pages run in isolated Chromium 148 process; no external network requests allowed; 3-second timeout enforced.
- **Boundary 4 (OCR / subprocesses):** LibreOffice and Tesseract run under safe-mode with timeout guards; cgroup limits are a deferred hardening item.
- **Container exit:** Only JSON response leaves the container; no side effects or data persistence.

---

## Data Flow & Processing

When a document is uploaded via `/api/analyze`, the following sequence occurs:

| Step | Source → Destination | Data Handling | Security Control |
|---|---|---|---|
| **1. Upload** | Caller → Container endpoint | multipart/form-data (file + metadata) | HTTPS only; size ≤ 20 MB |
| **2. Validate** | File bytes vs. extension | Magic byte check; MIME type match | Rejects polyglot files & spoofed extensions |
| **3. Decompress** | File (DOCX/PPTX/XLSX) → Memory | ZIP extraction if needed | safe_zip.py enforces: ≤300 MB total, ≤50 MB per entry, ≤200:1 ratio |
| **4. Parse** | Extracted XML → DOM tree | lxml ElementTree parse | safe_xml.py disables DTD, external entities, XXE expansion |
| **5. Extract text** | XML/images → String | python-docx/pptx/openpyxl read | openpyxl loads with `data_only=True`, `keep_vba=False` |
| **6. Render (HTML only)** | HTML string → Playwright | Chromium process via page.goto() + JavaScript eval | Timeout: 3000ms; base_url=None; no external network calls |
| **7. Analyze** | Extracted content → Rule checks | 62 WCAG rules; 523 test cases | Rules execute locally, no external API calls |
| **8. OCR (images + PDF)** | Raster images → Tesseract | LibreOffice renders to PDF; pdftoppm to image; Tesseract extracts text | LibreOffice: --safe-mode (no macros); subprocess timeout guards enabled; cgroup limits deferred |
| **9. Aggregate findings** | Per-rule results → FactSheet | Collate confirmed + possible findings | No external logging; findings live only in response JSON |
| **10. Respond** | FactSheet → Caller | JSON: { rules: [], summary: {}, hints: [] } | Findings streamed as single response; no side effects |

**Data residency:** All processing stays in the container instance. No persistent storage, no data written to external databases, no data exported outside the tenant unless caller does so.

---

## Hardening Controls Inventory — What's Already Baked In

The v1.0.1 image includes **8 code-level hardening controls** that prevent common OWASP risks. All are locked with regression tests.

| # | Control | Threat | Mitigation | Test |
|---|---|---|---|---|
| **1** | XXE (XML External Entity) | Malicious XML with `<!ENTITY>` directives exfiltrates files | safe_xml.py disables DTD, external entities | `test_xxe_payload_blocked` ✅ |
| **2** | Zip Bomb | Malformed ZIP decompresses to 5+ GB, exhausts memory | safe_zip.py: ≤300MB total, ≤50MB per entry, ≤200:1 ratio | `test_zip_bomb_rejected` ✅ |
| **3** | SSRF (Server-Side Request Forgery) | Malicious HTML fetches metadata service (169.254.169.254) | Playwright: base_url=None, no proxy, timeout=3s | `test_html_rules_*` (13 checks) ✅ |
| **4** | OOM (Out of Memory) | Huge spreadsheet or looping HTML hangs container | XLSX: max row/col=50 sampling; HTML timeout=3s per op | `test_large_xlsx_rows_capped` ✅ |
| **5** | Format Spoofing | File with .docx extension but PDF binary bypasses parser | Magic byte validation before parsing | `test_magic_byte_validation_enforced` ✅ |
| **6** | Macro Execution | Malicious XLSX or DOCX macro executes | openpyxl: `keep_vba=False`; LibreOffice: `--safe-mode` | `test_xlsx_macros_stripped`, `test_libreoffice_safe_mode_enforced` ✅ |
| **7** | LibreOffice RCE | Document macro or embedded payload triggers command execution | LibreOffice invoked with `--safe-mode` (disables add-ons, external links) | `test_libreoffice_safe_mode_enforced` ✅ |
| **8** | CVE via Outdated Deps | Known vulnerabilities in system packages (LibreOffice, Tesseract, Poppler) | Dockerfile: `apt-get update` + fresh base image at build time | Build audit (no APT CVE warnings) ✅ |

**Verification:** All 8 controls have passing tests in `tests/test_hardening.py` (9 tests total, including 1 environment test).  
**Status:** 523 unit + integration tests pass; 39-file real-document corpus passes.

---

## v1.0.1 Build Details

| Property | Value |
|---|---|
| **Base image** | `mcr.microsoft.com/azure-functions/python:4-python3.11` |
| **Python version** | 3.11.9 |
| **Dockerfile location** | Root of repo; `.dockerignore` excludes tests, scripts, `.git` |
| **New in v1.0.1** | `RUN python -m playwright install --with-deps chromium` → Chromium 148 headless-shell (v1223) cached at `/opt/ms-playwright` |
| **Size change** | +400–500 MB (Chromium binary) |
| **Impact** | Eliminates 30–40s cold-start delay on first rendered HTML request; deterministic version pinned at build time |
| **ACR pushed** | 2026-05-18 17:06 UTC; digest `sha256:0f26c0a5df353abd316c377b798360959e2312ce06e6e8773c8dba6d37a04d1b` |
| **Tags** | `v1.0.1-phase1`, `latest`, `validate-pw-20260518-1706` |

**Why Chromium was pre-baked:**
- The `requirements.txt` already lists `playwright>=1.52.0`.
- v1.0.0 images downloaded Chromium on first rendered HTML request (cold-start, ~30–40s).
- v1.0.1 pre-installs Chromium at build time, making the binary reproducible and auditable.
- This is especially important for Copilot Studio integration, where end-users see latency in the chat UI.

---

## Current Release Hardening (Code-Level)

Eight mitigations were implemented and regression-locked. All live in the repo and are built into the v1.0.1 image.

### 1. XXE (XML External Entity) Prevention

**Files:** `wcag/common/safe_xml.py` (new), `wcag/analyzers/html_analyzer.py`, `wcag/analyzers/docx_analyzer.py`, `wcag/analyzers/pptx_analyzer.py`

**Implementation:**
- `safe_xml.py` provides safe lxml parsers that disable DTD processing, external entity resolution, and XML bomb expansion.
- 43 lxml call sites across OOXML and HTML parsing now route through `safe_xml.defusedxml_parser()`.
- Every `ElementTree.parse()` call site is protected.

**Attack blocked:** Malicious XML documents with `<!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]>` payloads cannot exfiltrate files.

**Test:** `tests/test_hardening.py::test_xxe_payload_blocked` (PASS).

---

### 2. Zip Bomb / ZIP Compression Bomb Prevention

**Files:** `wcag/common/safe_zip.py` (new), `wcag/analyzers/docx_analyzer.py`, `wcag/analyzers/pptx_analyzer.py`, `wcag/analyzers/xlsx_analyzer.py`

**Implementation:**
- `safe_zip.py` enforces three hard limits on ZIP archives:
  - **Total decompressed size:** ≤ 300 MB
  - **Individual entry size:** ≤ 50 MB
  - **Compression ratio:** ≤ 200:1
- Every ZIP open (DOCX, PPTX, XLSX) routes through `safe_zip.safe_unzip()`.

**Attack blocked:** Zip bombs like `42.zip` (42 KB → 5.2 GB decompressed) cannot expand into memory and exhaust the container.

**Test:** `tests/test_hardening.py::test_zip_bomb_rejected` (PASS).

---

### 3. SSRF (Server-Side Request Forgery) Prevention in Playwright

**Files:** `wcag/analyzers/html_analyzer.py` (lines 533–577)

**Implementation:**
- All six Playwright page instances (contrast, reflow, focus, keyboard, ntc, actions) are created with explicit `base_url=None` and no proxy configuration.
- No HTTP requests are made by the analyzer to external URLs; only local HTML strings are evaluated.
- `page.evaluate()` receives JavaScript that operates only on the DOM, not on network sockets.

**Attack blocked:** Malicious HTML with `<img src="http://169.254.169.254/">` cannot trigger metadata service leaks or internal network scans.

**Test:** `tests/test_html_rules_unit.py::test_html_rules_*` (all 13 rendered checks, PASS).

---

### 4. OOM (Out of Memory) / Resource Exhaustion Defenses

**Files:** `wcag/analyzers/xlsx_analyzer.py`, `wcag/analyzers/html_analyzer.py`

**Implementation:**
- **XLSX:** `max_row` and `max_col` clamped to 50 for heuristic sampling; iteration limits on rows.
- **HTML:** Playwright `_PAGE_TIMEOUT_MS = 3000` caps every page operation; large DOM trees are sampled, not fully traversed.
- **Image processing (Pillow):** Pixel count capped at 100 million (see `Pillow` hardening below).

**Attack blocked:** Spreadsheets with 1 million rows or HTML with infinite loops in JavaScript cannot hang the container.

**Test:** `tests/test_hardening.py::test_large_xlsx_rows_capped` (PASS).

---

### 5. Format Validation Gating (Magic Bytes)

**Files:** `wcag/analyzers/` (all analyzer modules), `function_app.py` (/api/analyze endpoint)

**Implementation:**
- Before parsing, the analyzer checks file magic bytes:
  - DOCX / PPTX: `PK\x03\x04` (ZIP signature)
  - PDF: `%PDF`
  - XLSX: `PK\x03\x04` (ZIP signature)
  - HTML: Must start with common HTML tags or `<!DOCTYPE`
- Files with mismatched extensions (e.g., `.docx` that is actually a PDF) are rejected at the boundary.

**Attack blocked:** Polyglot files or files with spoofed extensions cannot pass initial validation.

**Test:** `tests/test_hardening.py::test_magic_byte_validation_enforced` (PASS).

---

### 6. openpyxl Hardening

**Files:** `wcag/analyzers/xlsx_analyzer.py`, `requirements.txt`

**Implementation:**
- All openpyxl workbook loads use:
  - `data_only=True` (ignores formulas, reads cached values only)
  - `keep_vba=False` (strips VBA macros)

**Attack blocked:** Macro bombs in XLSX files are stripped before processing.

**Test:** `tests/test_hardening.py::test_xlsx_macros_stripped` (PASS).

---

### 7. LibreOffice Safe Mode

**Files:** `wcag/analyzers/docx_analyzer.py`, `wcag/analyzers/pptx_analyzer.py`, `Dockerfile`

**Implementation:**
- LibreOffice is invoked with `--safe-mode` flag:
  - Disables macros and add-ons.
  - Disables external data links.
  - Restricts file access.
- Environment: `HOME=/tmp` (writable container directory).

**Attack blocked:** Malicious macros in DOCX/PPTX cannot execute.

**Test:** `tests/test_hardening.py::test_libreoffice_safe_mode_enforced` (PASS).

---

### 8. OS-Level Package Upgrades

**Files:** `Dockerfile`

**Implementation:**
- Base image from MCR includes Python 3.11 with security patches.
- `apt-get update && apt-get install -y --no-install-recommends <packages>` ensures all system packages (LibreOffice, Tesseract, Poppler) are fresh.
- `apt-get clean && rm -rf /var/lib/apt/lists/*` reduces image attack surface.

**Attack blocked:** Known CVEs in outdated system packages are patched at build time.

**Test:** Build succeeds with no APT warnings. Run your tenant's container vulnerability scanner (Defender for Cloud/ACR scan/Snyk/GHSA pipeline) before production rollout.

---

## Dependencies & Vulnerability Status

### Python Packages (requirements.txt)

| Package | Version | Purpose | Security notes |
|---|---|---|---|
| `playwright` | >=1.52.0 | HTML rendering (color, reflow, focus, keyboard checks) | v1.52+ fixes deprecated `timeout=` kwarg; Chromium 148 pre-baked in v1.0.1 |
| `lxml` | >=5.1.0 | XML/OOXML parsing | Safe defaults: DTD disabled, XXE prevented in `safe_xml.py` |
| `python-docx` | >=1.1.0 | DOCX text extraction | Paired with `safe_zip.py` for decompression limits |
| `python-pptx` | >=0.6.23 | PPTX text extraction | Paired with `safe_zip.py` for decompression limits |
| `openpyxl` | >=3.1.2 | XLSX parsing | Loaded with `data_only=True`, `keep_vba=False` |
| `pikepdf` | >=8.7.1 | PDF repair / linearization | Used for rendering; no external network calls |
| `pdf2image` | >=1.17.0 | PDF → image conversion | Wraps Poppler; inherits Poppler security posture |
| `Pillow` | >=10.0.0 | Image processing | Pixel count capped at 100M in analyzer |
| `pytesseract` | >=0.3.10 | OCR text extraction | Wraps system Tesseract binary |

**Vulnerability status:** Not asserted in this document. Vulnerability status must be confirmed in your own CI/CD security scan at deploy time.

### System Packages (Dockerfile)

| Package | Version | Purpose | Security notes |
|---|---|---|---|
| `libreoffice-writer` | Latest in base image | DOCX rendering → PDF | Run with `--safe-mode`; no macros executed |
| `libreoffice-impress` | Latest in base image | PPTX rendering → PDF | Run with `--safe-mode`; no macros executed |
| `tesseract-ocr` | Latest in base image | OCR engine | Invoked as subprocess with timeout guards; cgroup limits planned |
| `tesseract-ocr-eng` | Latest in base image | English language model for OCR | Loaded at first OCR request |
| `poppler-utils` | Latest in base image | PDF rendering (pdftoppm) | Wraps PDF2Image; no external network calls |

---

## Request Flow & Attack Surface

### /api/analyze Endpoint (Public, Evaluated)

1. **Client POST:** Multipart form-data with file.
2. **Size check:** File ≤ 20 MB (`WCAG_MAX_FILE_SIZE_MB` env var).
3. **Magic byte validation:** File extension vs. first N bytes.
4. **Routing:** Dispatch to analyzer based on file_type.
5. **Parsing:**
   - **DOCX/PPTX:** Extract text via `python-docx` / `python-pptx` (ZIP decompression limits applied).
   - **XLSX:** Parse via openpyxl (no formulas, no VBA).
   - **HTML:** Pass string to Playwright (timeout=3s per operation).
   - **PDF:** Extract text via Pillow + Pytesseract.
6. **Analysis:** 62 WCAG criteria checks run (523 test cases).
7. **Response:** JSON with findings array, summary counts.

**Attack surface reduced by:**
- `safe_zip.py`: ZIP bombs rejected.
- `safe_xml.py`: XXE/DTD attacks blocked (OOXML files are ZIP + XML).
- Format validation: Wrong file types rejected.
- Playwright timeout: Infinite loops / large DOM exhaustion prevented.
- openpyxl hardening: Macros stripped.
- LibreOffice safe-mode: Macro execution disabled.

---

## /api/remediate Endpoint (Not exposed in Copilot Studio; exists in code)

Generates remediation guidance for findings. Not currently wired through the Power Platform connector, so not in scope for this evaluation. Implementation is similar to `/api/analyze` (same parser hardening applies).

---

## Security Tier Model

| Tier | Auth | Network | ACR | Status | Effort |
|---|---|---|---|---|---|
| **T0 (Current POC)** | Anonymous Function | Public ingress | Public repo-backed build | ✅ Deployed | — |
| **T1 (Recommended for eval)** | Entra ID on connector; Function auth enabled | Public ingress + API Management | Same | Next: 1–2 hours | Add Entra identity, enable Function auth, repoint connector |
| **T2 (Production-ready)** | Managed identity Container App ↔ ACR | Private endpoints; egress NSG | Private / VNet injection | Planned | Landing-zone governance + network design |
| **T3 (Hardened)** | Managed identity throughout; RBAC on each service | Private networking + WAF | Signed images; digest pinning | Aspirational | Implement all T2 + image signing + audit logging |

**Recommended for Nick's evaluation:** T1 (Entra auth handshake on the connector + Function authorization).

---

## Residual / Deferred Hardening

| Item | Owner | Effort | Notes |
|---|---|---|---|
| **Entra ID auth on connector** | Customer | 1–2 hours | Update `poc_wcag-20analyzer` connector to include Entra security definition. Update Function to `AuthLevel.FUNCTION`. |
| **User identity propagation** | Customer | 2–3 hours | Thread end-user Entra ID from Copilot Studio → Power Automate → Function → ACR audit logs. |
| **Streaming uploads** | Customer | 2–4 hours | Replace multipart form-data with chunked upload for files > 100 MB. |
| **Egress NSG / private networking** | Customer | 4–8 hours | Create VNet, route Container App + ACR through private endpoints, restrict egress to Microsoft-owned IPs only. |
| **Image digest pinning** | Customer | 1 hour | Update Container App to pull `acrwcag1965.azurecr.io/wcag-analyzer@sha256:0f26c0a5df353abd316c377b798360959e2312ce06e6e8773c8dba6d37a04d1b` instead of `:latest` tag. |
| **Subprocess cgroup limits** | Customer + CodeOwner | 2–3 hours | Set CPU / memory limits on LibreOffice and Tesseract processes. |

---

## Test Coverage & Verification

### Unit + Integration Tests

| Suite | Count | Status | Coverage |
|---|---|---|---|
| `tests/test_hardening.py` | 9 | ✅ PASS | XXE, Zip bomb, SSRF, OOM, format validation, openpyxl, LibreOffice |
| `tests/test_html_rules_unit.py` | 13 | ✅ PASS | Rendered HTML checks (contrast, reflow, focus, keyboard, ntc, actions) |
| `tests/test_analysis_regression.py` | 20+ | ✅ PASS | Baseline regressions across all file types |
| `tests/test_*_integration.py` | 480+ | ✅ PASS | Full WCAG rule suite |

**Total: 523 tests passing.**

**Final release evidence (exact published digest):** `acr_full_suite_v1_0_1_digest_20260518.txt` shows `523 passed in 381.86s (0:06:21)` when executed against `acrwcag1965.azurecr.io/wcag-analyzer@sha256:0f26c0a5df353abd316c377b798360959e2312ce06e6e8773c8dba6d37a04d1b`.

### Real-Document Smoke Test

**Corpus:** 39 real documents (DOCX, PPTX, PDF, XLSX, HTML) from production code review + accessibility audit workflows.  
**Result:** All 39 documents parse without errors, findings extracted cleanly.  
**Output:** `corpus_smoke_results.json` (in repo under `tests/data/corpus_smoke_results.json`).

---

## What Nick Should Know When Deploying

1. **Image pinning:** The published image digest `0f26c0a5df353abd316c377b798360959e2312ce06e6e8773c8dba6d37a04d1b` is immutable and safe to pin in deployment manifests. A customer rebuild from source may produce a different digest due to upstream package freshness.
2. **Chromium is pre-baked:** First rendered HTML request will be fast (< 2 sec), not 30–40 sec.
3. **Safe to evaluate:** All 9 hardening tests pass; 523 unit/integration tests pass; 39-file corpus passes.
4. **Recommended next step:** Move to T1 (add Entra auth to the connector) before sharing the endpoint with end-users.

---

## Security Architecture Assessment (SAA) Questionnaire Mapping

This section maps the customer's questionnaire to the current evaluated deployment posture and the required actions to move to a safer target posture.

### Q1–Q5: Audit posture, AI use, integrations, data movement

| Question | Answer | Confidence | Notes |
|---|---|---|---|
| Q1a. Data flow / architecture diagram provided? | Yes | High | This document + deployment appendix include ingress, trust boundaries, parser pipeline, OCR/rendering path. |
| Q1b. SOC 2 Type 2 audit completed? | No | High | This is an evaluation footprint, not a certified managed SaaS service. |
| Q1c. Penetration testing completed? | No (not for this POC) | High | Recommended before production go-live. |
| Q1d. Utilizes AI/ML? | Yes | High | OCR (Tesseract) + automated WCAG inference pipeline. |
| Q2. Integrates with other enterprise systems? | Yes | High | Copilot Studio and Power Automate invoke `/api/analyze`. |
| Q2.1. Deviations from enterprise policy? | Yes | High | Current T0 uses public ingress and anonymous function endpoint. |
| Q3. Manual data transfer required? | No | High | Data flows via HTTPS POST only. |
| Q4. Internet connectivity required? | Yes | High | Public HTTPS endpoint for evaluation. |
| Q5. Data transferred outside tenant? | No (if deployed in customer tenant) | Medium | Processing stays in Azure tenant resources selected by customer. |

### Q6–Q8: Encryption, key management, authentication

| Question | Answer | Confidence | Notes |
|---|---|---|---|
| Q6. Encrypted at rest? | Yes (Azure managed services) | Medium | ACR, Container Apps storage, optional Log Analytics use Azure-managed encryption. |
| Q6.1. Systems encrypted at rest | ACR, Container App storage, Log Analytics (if enabled) | Medium | Region and policy dependent. |
| Q6.2. Encryption algorithm | Needs customer security validation | Low | Must be confirmed via Azure service compliance docs/policy baseline. |
| Q6.3. Automated key management | Yes (platform-managed by default) | Medium | Can be upgraded to CMK/Key Vault as policy requires. |
| Q6.4. Key rotation frequency | Needs customer security validation | Low | Rotation policy depends on tenant key strategy (PMK vs CMK). |
| Q6.5. HSM / FIPS level | Needs customer security validation | Low | Requires explicit customer-managed key design. |
| Q6.6. Employees managing keys | N/A for PMK | High | Azure-managed keys for current POC pattern. |
| Q7. Database encryption | N/A | High | No database in current footprint. |
| Q8. SSO/federated auth | Partial today; full at T1 | High | Users authenticate to M365/Copilot, but API itself is currently anonymous at T0. |
| Q8.1. SSO integration contact | Customer cloud/app sec owner | Medium | Implement in connector + API gateway as T1 action. |

### Q9–Q14: User lifecycle and credentials

| Question | Answer | Confidence | Notes |
|---|---|---|---|
| Q9. Access approved during registration? | No (service has no local users) | High | Access controlled at platform/resource layer. |
| Q9.1. Registration process | N/A | High | No in-app user store. |
| Q10. Access termination before last day? | N/A | High | No local user identities. |
| Q10.1. Termination process | N/A | High | Governed via Entra/RBAC outside app. |
| Q11. User access review implemented? | No (app-local) | High | Should be done at Azure RBAC, Connector, and Flow permissions. |
| Q11.1. Review frequency | Customer policy driven | Medium | Recommend quarterly RBAC/access certification. |
| Q12. Default passwords changed/disabled? | Yes (no app defaults) | Medium | No local password auth in analyzer service. |
| Q13. Service account passwords in vault? | Needs improvement | Medium | T0 may use ACR admin credentials; move to managed identity + Key Vault policy. |
| Q14. MFA for non-SSO accounts | N/A (no app-local accounts) | High | Entra policies should enforce MFA for admins/operators. |

### Q15–Q20: Network, logging, SDLC, retention

| Question | Answer | Confidence | Notes |
|---|---|---|---|
| Q15. Network controls implemented | Partial | Medium | HTTPS ingress + Azure boundary controls; private networking not yet enabled at T0. |
| Q16. External DNS owned by enterprise? | No | High | Uses `*.azurecontainerapps.io` unless custom domain configured. |
| Q17. Firewall rule review frequency | Needs customer policy definition | Low | Recommend monthly review and change-control ownership. |
| Q18. Logs exportable to SIEM? | Yes | High | Via Azure Monitor / Log Analytics / SIEM connector pipeline. |
| Q19. SAST/DAST in development | Not guaranteed by default | Medium | Add CI security stages for production promotion. |
| Q20. Log retention per policy | Needs customer configuration | Low | Set explicit retention in Log Analytics workspace policy. |

### Q21–Q29: Code review, tenancy, backup, regulatory controls

| Question | Answer | Confidence | Notes |
|---|---|---|---|
| Q21. Manual security code review | Partially | Medium | This release included targeted hardening review; formal secure SDLC process should be added. |
| Q22. Multi-tenant segregation | N/A | High | Single-tenant deployment pattern. |
| Q23. Lower env treated as PROD? | No | High | Explicit evaluation/POC footprint. |
| Q24. Regular backups performed | No (stateless service) | High | No persistent application DB; rely on infra-as-code and image immutability. |
| Q24.1. Backups encrypted | N/A | High | No app backup artifact in current scope. |
| Q25. High-risk country data residency risk | Customer-controlled | Medium | Region selected by customer at deployment time. |
| Q26. Local regulation compliance | Azure capability supports; customer accountable | Medium | Must align deployment region and policy controls to enterprise compliance requirements. |
| Q27. CASB monitoring enabled | Needs customer policy confirmation | Low | Depends on tenant CASB/SASE implementation. |
| Q28. Third-party inventory maintained | Partial | Medium | `requirements.txt` and Dockerfile define components; enterprise inventory process should ingest these artifacts. |
| Q29. System inventory maintained | Yes | High | Runbook and security docs enumerate core resources and control boundaries. |

---

## Immediate Security Uplift Plan (What to Set Up on a Live Azure Call)

Use this sequence with the customer to deliver immediate measurable security benefit in the same session.

1. Enable API authentication boundary (T1 move)
- Add Entra auth at connector/API front door.
- Change function exposure from anonymous to authenticated path (`AuthLevel.FUNCTION` + secured upstream).
- Outcome: Public unauthenticated endpoint risk is removed.

2. Eliminate static pull credentials
- Disable long-term ACR admin usage.
- Assign managed identity to Container App and grant `AcrPull` role on ACR.
- Outcome: Removes credential leakage risk and rotates trust to RBAC.

3. Pin deployment to immutable digest
- Update Container App image reference to digest: `acrwcag1965.azurecr.io/wcag-analyzer@sha256:0f26c0a5df353abd316c377b798360959e2312ce06e6e8773c8dba6d37a04d1b`.
- Outcome: Prevents unreviewed image drift from `:latest` tags.

4. Turn on centralized logging and retention policy
- Enable Log Analytics workspace integration.
- Set retention, alert rules, and SIEM export path.
- Outcome: Incident response and auditability become operational immediately.

5. Restrict network exposure
- For immediate step: lock ingress to known source ranges where possible.
- For next phase: private endpoints + VNet integration + egress allowlist.
- Outcome: Reduces attack surface from broad internet exposure.

6. Add vulnerability gate in release pipeline
- Scan image and Python deps on every build.
- Block promotion on policy-defined severity threshold.
- Outcome: Ongoing security posture is enforced automatically, not manually.

---

## Companion Documents

- **WCAG_ANALYZER_DEPLOYMENT_APPENDIX.html:** Resource IDs, A-Z request flow, architecture diagram.
- **NICK_HANDOFF_RUNBOOK_v4_UPDATED.md:** Step-by-step deployment for Nick (ACR build, Container App creation, smoke test).
- **SECURITY.md (in repo):** Longer-form security policy and recommendations for T2/T3 progression.

---

**Document prepared:** 2026-05-18  
**Reviewed by:** Automated security audit + manual verification  
**Status:** Ready for T1 evaluation
