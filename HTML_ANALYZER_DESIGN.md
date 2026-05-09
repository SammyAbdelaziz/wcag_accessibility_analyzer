# HTML Analyzer Layer — Architecture Design

**Status:** Design Phase (Ready for Phase 2 Implementation)  
**Date:** 2026-05-07  
**Intended for:** Engineering roadmap, Phase 2 planning

---

## Executive Summary

The HTML analyzer extends the existing WCAG analysis framework to cover HTML/CSS/JavaScript documents. It reuses the findings model, confidence tiers, and remediation patterns from DOCX/PPTX, but adds three new evidence sources:

- **RENDERED** — Facts measured from a headless browser (contrast, reflow, overlap)
- **INTERACTIVE** — Facts from keyboard/focus navigation simulation
- **SEMANTIC** — Facts from DOM structure and ARIA attributes

This design allows documents and HTML to report unified findings with comparable confidence levels.

---

## Architecture Overview

### Same Pipeline, New Extractor

```
┌─────────────────────────────┐
│   Copilot Studio / Input    │
│  (File Upload / URL)        │
└──────────────┬──────────────┘
               │
        ┌──────▼─────────┐
        │  File Type     │
        │  Detection     │
        └──────┬─────────┘
               │
   ┌───────────┼───────────┐
   │           │           │
   ▼           ▼           ▼
 DOCX        PPTX        HTML
  │            │           │
  ├─ DocxAnalyzer ────┐   HtmlAnalyzer
  ├─ PptxAnalyzer ────┤        │
  └─ OcrAnalyzer   ───┤        │
                  │   │        │
                  └───┼────────┤
                      ▼        ▼
                    Rule Engine
                  (Format-Agnostic)
                      │
                ┌─────▼──────┐
                │  FactSheet │
                │ + Findings │
                └─────┬──────┘
                      │
              ┌───────▼────────┐
              │  Remediation   │
              │  Engine        │
              └────────────────┘
```

### Key Design Principles

1. **Same FactSheet model** — HTML facts (like paragraphs, links, images) map to the same Finding structure
2. **New evidence sources** — RENDERED, INTERACTIVE, SEMANTIC (alongside XML_DIRECT, XML_INFERRED)
3. **Reuse confidence tiers** — CONFIRMED (renderering + accessibility tree) and POSSIBLE (heuristics)
4. **Graceful degradation** — If rendering layer absent, HTML analyzer silently no-ops (same as OCR)

---

## What HTML Analysis Unlocks

### Rendering-Dependent Criteria (Now CONFIRMED)

| Criterion | What we measure | Evidence source | Confidence |
|-----------|-----------------|-----------------|-----------|
| 1.4.3 Contrast | Text/graphics pixel contrast ratio | RENDERED (browser screenshot → color picker) | CONFIRMED |
| 1.4.4 Resize Text | Reflow at 200% zoom | RENDERED (Puppeteer zoom test) | CONFIRMED |
| 1.4.10 Reflow | Content readable at 320px viewport | RENDERED (headless browser at 320px width) | CONFIRMED |
| 1.4.11 Non-text Contrast | Icon/border contrast | RENDERED (border/icon color measurement) | CONFIRMED |
| 1.4.13 Content on Hover/Focus | Tooltips don't obscure content | INTERACTIVE (hover simulation, overlap check) | CONFIRMED |

### Interactive Behavior Criteria (Now CONFIRMED)

| Criterion | What we test | Evidence source | Confidence |
|-----------|--------------|-----------------|-----------|
| 2.1.1 Keyboard | All functionality accessible via keyboard | INTERACTIVE (Tab/Enter/Arrow navigation) | CONFIRMED |
| 2.1.2 No Keyboard Trap | Focus can move to all elements | INTERACTIVE (focus trap detection) | CONFIRMED |
| 2.4.3 Focus Order | Tab order matches visual order | INTERACTIVE (Tab key sequence + DOM order) | CONFIRMED |
| 2.4.7 Focus Visible | Focus indicator visible | RENDERED (screenshot with focused element) | CONFIRMED |
| 2.5.1–2.5.7 Pointer | Multi-touch, drag-drop work | INTERACTIVE (simulated pointer events) | POSSIBLE |

### Media & Semantic Criteria (Now CONFIRMED)

| Criterion | What we check | Evidence source | Confidence |
|-----------|--------------|-----------------|-----------|
| 1.2.1–1.2.9 Media | `<video>` has `<track>`, captions in page | SEMANTIC (DOM inspection) | CONFIRMED |
| 2.2.1 Timing | Animations can be paused, timers adjustable | INTERACTIVE (JavaScript introspection) | POSSIBLE |
| 3.3.x Input Assistance | Form inputs have labels, error messages present | SEMANTIC (ARIA labels, HTML labels) | CONFIRMED |
| 4.1.2 Name, Role, Value | ARIA attributes present, live regions work | SEMANTIC (accessibility tree via Puppeteer) | CONFIRMED |

### New Coverage Summary

**Documents (DOCX/PPTX):** ~20 criteria (structure + some rendering via OCR)  
**HTML:** ~40+ criteria (structure + rendering + interaction + media)  
**Combined:** ~50 WCAG A/AA criteria (85% of all applicable criteria)

---

## Implementation Layers

### Layer 1: HTML Parser (Low effort)

```python
# wcag/analyzers/html_analyzer.py — Layer 1
from html.parser import HTMLParser
from urllib.parse import urljoin
from wcag.models import FactSheet, HtmlPageInfo

class HtmlAnalyzer:
    """Extract structural facts from HTML without rendering."""
    
    def __init__(self, html_content: str, base_url: str = ""):
        self.html = html_content
        self.base_url = base_url
    
    def extract_facts(self) -> HtmlPageInfo:
        """Returns: paragraphs, headings, links, images, forms, tables, language, title."""
        parser = HtmlStructureParser()
        parser.feed(self.html)
        return HtmlPageInfo(
            page_title=parser.title,
            language=parser.lang,
            headings=parser.headings,
            paragraphs=parser.paragraphs,
            images=parser.images,
            links=parser.links,
            forms=parser.forms,
            tables=parser.tables,
            media_elements=parser.media,  # <video>, <audio>
            skip_nav_present=parser.has_skip_nav,
            landmark_regions=parser.landmarks,  # <nav>, <main>, <aside>, etc.
            aria_attributes=parser.aria_attrs,
        )
```

### Layer 2: Static Rules (Medium effort)

```python
# wcag/rules/html_rules.py — Static analysis (no rendering)
# Reuses EvidenceSource.SEMANTIC

HTML_STATIC_RULES = [
    # 1.1.1 Non-text Content
    Rule(
        criterion="1.1.1",
        name="Image alt text",
        check=lambda facts: _check_image_alt(facts),
        # Same logic as DOCX/PPTX, but parsed from HTML
    ),
    # 1.2.1–1.2.9 Media
    Rule(
        criterion="1.2.1",
        name="Video captions",
        check=lambda facts: _check_video_captions(facts),
        # Check if <video> has <track kind="captions">
    ),
    # 2.4.2 Page title
    Rule(
        criterion="2.4.2",
        name="Page title present",
        check=lambda facts: _check_page_title(facts),
    ),
    # 3.3.x Input Assistance
    Rule(
        criterion="3.3.1",
        name="Form input labels",
        check=lambda facts: _check_form_labels(facts),
        # Check <label> or aria-label on <input>
    ),
    # 4.1.2 Name, Role, Value (ARIA)
    Rule(
        criterion="4.1.2",
        name="ARIA attributes valid",
        check=lambda facts: _check_aria_attributes(facts),
    ),
    # ... etc (15–20 static rules)
]
```

### Layer 3: Rendering Rules (Higher effort)

```python
# wcag/renderers/puppeteer_renderer.py (Node/Python bridge via subprocess)
# OR: wcag/renderers/playwright_renderer.py (Python-native)

class HtmlRenderer:
    """Use headless browser to render HTML and measure accessibility."""
    
    async def render_page(self, url_or_html: str) -> RenderedPageInfo:
        """Returns: screenshot, accessibility tree, computed styles, focus order."""
        # Via Puppeteer/Playwright CDP (Chrome DevTools Protocol)
        return RenderedPageInfo(
            screenshot=PIL.Image,  # Full page
            accessibility_tree=json,  # ARIA tree
            computed_styles=dict,  # {selector: css_props}
            focus_order=list,  # DOM traversal order
            viewport_sizes=[320, 768, 1024],  # Tested widths
        )
    
    async def measure_contrast(self, element_selector: str) -> ContrastResult:
        """Measure foreground/background contrast via pixel sampling."""
    
    async def test_keyboard_navigation(self) -> KeyboardResult:
        """Simulate Tab key, track focus movement, detect traps."""
        
    async def test_reflow(self, zoom_levels=[200]) -> ReflowResult:
        """Zoom in, check for horizontal scrolling at each level."""
```

### Layer 4: Integration Point

```python
# wcag/analyzers/html_analyzer.py — Full analyzer

class HtmlAnalyzer:
    def __init__(self, html_or_url: str, render_if_available: bool = True):
        self.source = html_or_url
        self.render = render_if_available
    
    async def analyze(self) -> FactSheet:
        # Step 1: Parse HTML structure
        facts = self._extract_facts()
        
        # Step 2: Apply static rules (always)
        for rule in HTML_STATIC_RULES:
            findings.extend(rule.check(facts))
        
        # Step 3: Apply rendering rules (if rendering available)
        if self.render:
            try:
                rendered = await HtmlRenderer().render_page(self.source)
                for rule in HTML_RENDERING_RULES:
                    findings.extend(rule.check(facts, rendered))
            except ImportError:
                # Gracefully skip rendering if Puppeteer/Playwright absent
                pass
        
        return FactSheet(findings=findings, format_type="html")
```

---

## Test Fixture Strategy

### Static HTML Fixtures (No rendering needed)

```
data/fixtures/html/
├── missing_alt_text.html              # 1.1.1 image without alt
├── no_page_title.html                 # 2.4.2 <title> missing
├── form_without_labels.html           # 3.3.1 <input> no <label>
├── video_no_captions.html             # 1.2.1 <video> no <track>
├── invalid_heading_order.html         # 1.3.1 <h1> skipped, goes to <h3>
├── generic_link_text.html             # 2.4.4 "click here" links
└── missing_language.html              # 3.1.1 <html> no lang attribute
```

### Rendering HTML Fixtures (Rendering enabled)

```
data/fixtures/html/rendering/
├── low_contrast_text.html             # 1.4.3 text fails 4.5:1
├── no_resize_reflow.html              # 1.4.4 breaks at 200% zoom
├── no_focus_indicator.html            # 2.4.7 focused element invisible
├── keyboard_trap.html                 # 2.1.2 Tab key stuck in modal
├── tooltip_obscures_content.html      # 1.4.13 hover popup covers text
└── narrow_viewport_horizontal_scroll.html  # 1.4.10 needs scroll at 320px
```

### Regression Test Structure

```python
class HtmlStaticRegressionTests(unittest.TestCase):
    """Lock static HTML analysis behavior."""
    
    def test_missing_alt_text_detected(self):
        facts = HtmlAnalyzer(FIXTURE_missing_alt_text_html).extract_facts()
        # Should find 1.1.1 image without alt
        self.assertEqual(facts.images[0].alt_text, "")
    
    def test_form_without_labels(self):
        facts = HtmlAnalyzer(FIXTURE_form_without_labels_html).extract_facts()
        # Should find 3 inputs with no labels
        self.assertEqual(len([i for i in facts.forms[0].inputs if not i.label]), 3)

class HtmlRenderingRegressionTests(unittest.IsolatedAsyncioTestCase):
    """Lock rendering-based analysis (async, requires Puppeteer)."""
    
    async def test_low_contrast_detected(self):
        renderer = HtmlRenderer()
        rendered = await renderer.render_page(FIXTURE_low_contrast_html)
        contrast_result = await renderer.measure_contrast("p.body-text")
        self.assertLess(contrast_result.ratio, 4.5)  # Should fail minimum
    
    async def test_keyboard_navigation_trap(self):
        result = await renderer.test_keyboard_navigation(FIXTURE_keyboard_trap_html)
        self.assertTrue(result.has_trap)
        self.assertIn("modal", result.trap_location)
```

---

## Effort Breakdown (Implementation Phase 2)

| Component | Effort | Notes |
|-----------|--------|-------|
| **Layer 1: HTML Parser** | 1 week | BeautifulSoup + custom traversal for ARIA tree |
| **Layer 2: Static Rules** | 1.5 weeks | Reuse model from DOCX/PPTX for structure checks |
| **Layer 3: Rendering Setup** | 1 week | Puppeteer/Playwright integration, docker container update |
| **Layer 4: Rendering Rules** | 2 weeks | Contrast measurement, keyboard sim, reflow tests |
| **Test Fixtures** | 1.5 weeks | Write 20–30 HTML files + async test framework |
| **Integration + Docs** | 1 week | Wiring, CI/CD updates, capability doc update |
| **Total** | **8–9 weeks** | 2–3 dev FTE, 1 QA FTE |

---

## Phase Transition Path

### Phase 1 (Complete): Documents Only
- ✅ DOCX analyzer (11 criteria)
- ✅ PPTX analyzer (9 criteria)
- ✅ OCR Layer (adds 1.4.5 confirmation, 1.3.1 visual tables)
- ✅ 52 regression tests

### Phase 2 (Ready to Start): Documents + HTML
- 🔄 HTML Parser Layer (static analysis)
- 🔄 Rendering Infrastructure (Puppeteer/Playwright)
- 🔄 Interactive Testing (keyboard, focus, hover)
- 🔄 Media Validation (captions, transcripts)
- 🔄 Full regression suite for HTML (async)

### Phase 3 (Future): HTML + Code Analysis
- Future PDF analyzer (if needed)
- Accessibility tree validation (WCAG-EM report generation)

---

## Risk Mitigation

### Risk: False Positives in Rendering Tests

**Mitigation:**
- Lock rendering behavior in regression suite before expanding
- Separate static vs rendering findings by evidence source
- Allow manual override in UI: "This is not a real issue"

### Risk: Performance (Rendering is slow)

**Mitigation:**
- Rendering is async; doesn't block static findings
- Cache rendered pages if same URL analyzed multiple times
- Set timeout on rendering (30s); if exceeded, return only static findings
- Document in UI: "Fast scan (static only) vs Deep scan (with rendering)"

### Risk: Puppeteer/Playwright Complexity

**Mitigation:**
- Render layer is optional (graceful degradation)
- Separate Docker image build: base (static) vs full (with Puppeteer)
- If rendering layer crashes, analyzer continues with static findings only

---

## Dependencies

### Required (Already in place)
- Python 3.9+
- python-docx, lxml (existing)
- BeautifulSoup4 (new, small dependency)

### Optional (Rendering layer)
- Puppeteer (Node.js) OR Playwright (Python)
- Chrome/Chromium in Docker container
- Docker update to include browser binary

### Testing
- pytest-asyncio (for async test support)
- Same regression suite model as DOCX/PPTX

---

## Success Criteria

By end of Phase 2:

- ✅ HTML analyzer parses 100+ test fixtures without crashes
- ✅ 50+ regression tests, all passing
- ✅ Static HTML rules match Office Checker accuracy for applicable criteria
- ✅ Rendering rules detect contrast/reflow issues with <5% false positive rate
- ✅ Keyboard navigation tests identify focus traps reliably
- ✅ Combined DOCX + PPTX + HTML findings use same FactSheet model
- ✅ Capabilities document updated with HTML coverage
- ✅ Phase 3 roadmap defined (PDF, code analysis, full WCAG-EM)

---

## Appendix: Sample Integration Point

```python
# In function_app.py (main analyzer endpoint)

async def analyze(file_or_url: str, format_hint: str = "auto") -> FactSheet:
    """Analyze any document format and return unified findings."""
    
    if format_hint == "docx" or file_or_url.endswith(".docx"):
        analyzer = DocxAnalyzer(file_bytes)
        fact_sheet = analyzer.analyze()
        # Layer 3 OCR
        ocr = OcrAnalyzer(file_bytes, "input.docx", fact_sheet)
        ocr.run()
    
    elif format_hint == "pptx" or file_or_url.endswith(".pptx"):
        analyzer = PptxAnalyzer(file_bytes)
        fact_sheet = analyzer.analyze()
        # Layer 3 OCR
        ocr = OcrAnalyzer(file_bytes, "input.pptx", fact_sheet)
        ocr.run()
    
    elif format_hint == "html" or file_or_url.startswith("http"):
        analyzer = HtmlAnalyzer(file_or_url)
        fact_sheet = await analyzer.analyze()  # async
    
    return fact_sheet  # Same FactSheet structure for all formats
```

---

## Next Steps

1. **Approve** this design (or iterate)
2. **Allocate** engineering for Phase 2
3. **Create** HTML parser skeleton (Layer 1) — can start immediately
4. **Create** static rule definitions (Layer 2) — can start immediately
5. **Evaluate** rendering options (Puppeteer vs Playwright) — parallel decision
6. **Update** capabilities document to show Phase 2 roadmap
