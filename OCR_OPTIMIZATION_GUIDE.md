# WCAG Analyzer API — OCR Optimization Guide

## Updated Behavior (May 11, 2026)

### /api/analyze Endpoint

**Query Parameters:**

| Parameter | Default | Behavior | Latency |
|-----------|---------|----------|---------|
| `includeOCR=auto` | `auto` | Smart path: lightweight OCR only when useful | ~2-8 seconds typical |
| `includeOCR=false` | — | Fastest path: no OCR | ~2-3 seconds |
| `includeOCR=true` | — | Deep path: full OCR for image-text detection | ~40-50 seconds |

**Examples:**

```
# Smart default (recommended) — API decides whether OCR is worth running
POST /api/analyze
Content-Type: multipart/form-data
file: document.docx

# Explicit fast mode — never run OCR
POST /api/analyze?includeOCR=false
Content-Type: multipart/form-data
file: document.docx

# Explicit deep mode — always run OCR
POST /api/analyze?includeOCR=true
Content-Type: multipart/form-data
file: document.docx
```

### Recommended Usage Pattern

**For quick feedback (demos, live testing):**
```
POST /api/analyze  # includeOCR defaults to auto
```
Expected findings: 1.1.1, 1.3.1, 1.4.3, 2.4.2, 3.1.1, 4.1.2, etc.
Response time: usually near fast path; OCR added only for likely OCR-value docs

**For thorough audit (compliance review):**
```
POST /api/analyze?includeOCR=true
```
Expected findings: all above + 1.4.5 candidates (images of text)
Response time: 40-50 seconds

### Why This Matters

- **Users are not forced to decide OCR upfront** — auto mode handles that.
- **Fast path behavior is preserved** when OCR is unlikely to add value.
- **Deep path is still available** for full compliance audits.
- No additional infrastructure cost: same container, smarter runtime decision.

### Backward Compatibility

Existing calls with `includeOCR=true` or `includeOCR=false` still work.
Calls without the parameter now default to `includeOCR=auto`.

### Deployment Note

Rebuild container after this change:
```bash
docker build -t acrwcag1965.azurecr.io/wcag-analyzer:v20260511-ocr-optional .
docker push acrwcag1965.azurecr.io/wcag-analyzer:v20260511-ocr-optional
```

Update Container Apps with the new image.
