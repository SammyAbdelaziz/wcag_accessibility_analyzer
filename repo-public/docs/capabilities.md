# Capabilities

What this analyzer actually does, how it stacks up against existing
tooling, and where the boundaries are. This is the technical companion to
the README.

> **Status note.** This is a working proof point: the pipeline runs
> end-to-end against real documents in five formats and produces
> evidence-backed findings. To move from "proof that it works" to a
> hardened, supported service, it needs a security/auth layer in front,
> private networking where required, and ownership through your
> organization's standard engineering channels. The capabilities below
> are the same whether it runs as a POC or a productionized deployment —
> only the surrounding controls change.

---

## Process flow (what happens on a request)

```mermaid
graph TB
    A["Client upload<br/>DOCX · PPTX · HTML · PDF · XLSX"]
    B["Copilot Studio<br/>or Power Automate<br/>(or any HTTP client)"]
    C["Container App<br/>(this repo)"]
    D["Layer 1<br/>Structural Analysis<br/>XML / DOM / object model"]
    E["Layer 2<br/>Rendering &amp; Contrast<br/>Theme + luminance"]
    F["Layer 3<br/>OCR (optional)<br/>LibreOffice + Tesseract<br/>auto / on / off"]
    G["FactSheet model<br/>Confirmed + Possible<br/>findings"]
    H["JSON response<br/>criterion · evidence ·<br/>remediation ref"]
    I["Triage / fix<br/>(human, agent, or pipeline)"]

    A -->|multipart/form-data| B
    B -->|POST /api/analyze| C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> B
    B --> I
```

Three layers, one output contract. Layer 1 and Layer 2 always run; Layer 3
only runs when it is likely to add signal (or when the caller forces it
on).

---

## Supported formats and analyzers

| Format | Module | Analyze | Remediate |
|---|---|---|---|
| DOCX  | `wcag/analyzers/docx_analyzer.py` | Yes | Yes (deterministic subset) |
| PPTX  | `wcag/analyzers/pptx_analyzer.py` | Yes | Yes (deterministic subset) |
| HTML  | `wcag/analyzers/html_analyzer.py` | Yes | No |
| PDF   | `wcag/analyzers/pdf_analyzer.py`  | Yes | No |
| XLSX  | `wcag/analyzers/xlsx_analyzer.py` | Yes | No |
| OCR   | `wcag/analyzers/ocr_analyzer.py`  | Optional layer for DOCX/PPTX | No |

Remediators live under `wcag/remediators/` and intentionally cover only
deterministic fixes (`docx_remediator.py`, `pptx_remediator.py`).

---

## Capability matrix (criteria coverage at a glance)

Roughly **45 WCAG 2.2 criteria** are implemented across the five formats.
The matrix below is a high-impact sample — see the analyzer source for
the authoritative list.

| WCAG criterion | What it checks | DOCX | PPTX | HTML | PDF | XLSX |
|---|---|:---:|:---:|:---:|:---:|:---:|
| 1.1.1 Non-text content | Alt text presence + obvious-quality boundary | ✅ | ✅ | ✅ | ✅ | ✅ |
| 1.3.1 Info & relationships | Headings, table structure, list semantics | ✅ | ✅ | ✅ | ✅ (tagged) | ✅ |
| 1.3.2 Meaningful sequence | Reading order / tab order | ✅ | ✅ | ✅ | ✅ (tagged) | — |
| 1.4.1 Use of color | Color-only meaning signals | ✅ | ✅ | ✅ | — | — |
| 1.4.3 Contrast (minimum) | Text vs background luminance, theme-resolved | ✅ | ✅ | ✅ | — | — |
| 1.4.5 Images of text | OCR-detected text inside images | ✅ (OCR) | ✅ (OCR) | ✅ | — | — |
| 2.4.2 Page titled | Title metadata present / non-default | ✅ | ✅ (slide) | ✅ | ✅ | ✅ (sheet) |
| 2.4.4 Link purpose | "Click here", URL-as-text, ambiguous links | ✅ | ✅ | ✅ | ✅ | ✅ |
| 2.4.6 Headings & labels | Descriptive, non-empty, hierarchy gaps | ✅ | ✅ | ✅ | ✅ | — |
| 3.1.1 Language of page | Doc-level language attribute set | ✅ | ✅ | ✅ | ✅ | — |
| 3.3.2 Labels or instructions | Form control labelling | — | — | ✅ | — | — |
| 4.1.2 Name, role, value | ARIA / accessible name on interactive elements | — | — | ✅ | — | — |

Legend: ✅ implemented · — not applicable / not in scope for that format.

**Coverage math** (so the numbers are not vibes):

- 45 / 86 of full WCAG 2.2 (A + AA + AAA) ≈ **52%**.
- 45 / 56 of WCAG 2.2 A/AA ≈ **80%**.
- 45 / 51 of practical A/AA (excluding 1.2.x time-based media) ≈ **88%**.

Strongest where checks are structural and machine-verifiable. Weakest
where intent matters (semantic alt quality, complex visual layout, media).

---

## Competitive positioning

This analyzer is **not** trying to replace the Microsoft Accessibility
Checker or browser-based tools like axe/WAVE. It targets a different job.

| Concern | Microsoft Accessibility Checker | Browser tools (axe / WAVE) | **This analyzer** |
|---|---|---|---|
| Primary surface | In-editor (Word, PowerPoint, Excel) | Live web page in a browser | HTTP API |
| Best for | Authors fixing as they write | Front-end engineers inspecting a page | Automation, agents, batch, CI |
| Output | UI panel + plain text | DOM-annotated UI report | Structured JSON `FactSheet` |
| Confidence tiers | No | No | **Yes — confirmed vs possible** |
| Cross-format (DOCX/PPTX/HTML/PDF/XLSX) | Office only | HTML only | **All five from one endpoint** |
| Deterministic remediation hook | Manual fixes in-app | None | **DOCX/PPTX programmatic fixes** |
| Suited to chat/Copilot orchestration | No (no API) | No (no API) | **Yes** |
| Author-in-the-loop guidance | Strong | n/a | Out of scope (delegated to agent UX) |

**Where it earns its keep:**

- **Automation surface.** Anything that needs to call a service and get
  JSON back — Copilot Studio agents, Power Automate, CI gates, batch jobs
  over a SharePoint library — has no equivalent in the Office checker.
- **Cross-format consistency.** Same finding model and remediation refs
  across DOCX, PPTX, HTML, PDF, and XLSX. Compliance teams reviewing
  mixed deliverables get one schema, not five.
- **Confidence tiers.** Every finding is `confirmed` (direct XML/DOM
  evidence — safe to auto-fix) or `possible` (heuristic / OCR-derived —
  review first). Downstream consumers can decide policy based on tier
  instead of treating everything as pass/fail.
- **Deterministic remediation.** DOCX and PPTX fixes are applied by code
  paths that touch the object model directly, not by an LLM rewriting
  files. Predictable, auditable, reversible.

**Where the Office checker still wins:** in-editor authoring guidance.
These are complementary: the Office checker helps the human author at
write-time; this analyzer covers everything that happens after.

---

## What each analyzer looks at

### DOCX (`docx_analyzer.py`)
- Document language and metadata.
- Heading structure and reading order.
- Image presence and alternative text (presence + obvious quality boundaries).
- Table structure (header rows, merged cells, layout vs data tables).
- Hyperlink text quality (generic "click here", URL-as-text).
- Color contrast on directly styled runs (via theme resolver).
- Lists vs visually-styled pseudo-lists.

### PPTX (`pptx_analyzer.py`)
- Slide titles and reading order.
- Alt text on pictures, charts, grouped shapes.
- Color contrast against slide background and theme.
- Table structure inside slides.
- Decorative vs informative image classification (best-effort).

### HTML (`html_analyzer.py`)
- Landmark and heading structure.
- `alt` attributes on `img`.
- Label/`for`/`aria-label` association on form controls.
- Link text quality.
- Tabular structure (`th`, `scope`, `caption`).
- Contrast on inline-styled and stylesheet-derived colors (best-effort).
- Language attribute on the root element.

### PDF (`pdf_analyzer.py`)
- Tagged-PDF presence and structure tree.
- Document language metadata.
- Alt text in marked content.
- Title metadata.
- (Heuristic) heading order from the structure tree.

### XLSX (`xlsx_analyzer.py`)
- Sheet titles (default `Sheet1` flagging).
- Merged cells in data ranges.
- Table objects vs free ranges.
- Alt text on embedded images.
- Hyperlink text quality.
- (Heuristic) header-row detection.

### OCR layer (`ocr_analyzer.py`) — DOCX / PPTX only
Runs LibreOffice headless to render the document, then Tesseract on the
rendered pages. Used for:
- Detecting **images of text** (WCAG 1.4.5 confirmation).
- Detecting **visual tables** that aren't real tables (1.3.1 signal).
- Sampling **rendered low contrast** that the structural layer can't see.

Modes (`includeOCR` query parameter on `/api/analyze`):
- `auto` (default) — run only when the structural layer suggests OCR is
  worthwhile. Caps at 3 pages.
- `true` — always run, up to 20 pages.
- `false` — never run.

---

## Output model

Every analyzer returns a `FactSheet` JSON containing:

- `filename`, `file_type`.
- `summary` with confirmed/possible counts.
- `findings[]` — each with:
  - `criterion` (e.g., `1.3.1`).
  - `confidence` — `confirmed` or `possible`.
  - `title`, `evidence`, `remediation_ref`.

The confidence split is the single most important contract:

- **Confirmed** = direct evidence (XML / DOM / object model). Safe to
  apply remediation immediately.
- **Possible** = heuristic or OCR-derived. Route through human review
  before changing the document.

---

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/analyze`   | Analyze one uploaded file. Returns FactSheet JSON. |
| POST | `/api/remediate` | Apply a list of remediations to a DOCX or PPTX. Returns the patched file (base64) plus an applied/skipped/errors report. |

Limits:

- Max upload size: **20 MB** (`WCAG_MAX_FILE_SIZE_MB` env var).
- Auth: **none in this repo**. Production deployments must add an
  authentication layer in front — see [`../SECURITY.md`](../SECURITY.md)
  and [`private-networking.md`](private-networking.md).

---

## Out of scope (by design, not by accident)

- **Time-based media (1.2.x):** captions, transcripts, audio description,
  sign-language. Requires domain tooling, not document parsing.
- **Full browser/runtime journey simulation** for interactive web apps.
  Static HTML structural analysis only.
- **Legal, medical, or HR determinations.** The analyzer reports facts;
  decisions stay with humans.
- **Semantic quality of alt text.** Presence and obvious failures are
  checked; intent-level judgment remains human-led.
- **WCAG conformance certification.** Passing the analyzer is not a
  certification — it is evidence input to a broader conformance program.

See [`architecture.md`](architecture.md) for the layered model that
produces these findings and [`turning-it-off.md`](turning-it-off.md) for
the decommissioning path.
