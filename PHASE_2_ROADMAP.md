# Phase 2 Roadmap: HTML Analyzer Implementation

**Current State:** Phase 1 Complete (DOCX + PPTX + OCR)  
**Next Milestone:** Phase 2 Start (Design Approved)  
**Target Timeline:** 8–9 weeks after kickoff  

---

## Overview

Phase 2 extends WCAG analysis to HTML documents, moving from **20 criteria coverage** (documents) to **40+ criteria coverage** (HTML). This enables a unified accessibility analysis platform that grows with customer needs.

---

## Phase 2 Phases (Sequential)

### Sprint 1: HTML Parser + Static Rules (Weeks 1–2)

**Deliverables:**
- ✅ Layer 1: HTML structure parser (BeautifulSoup)
- ✅ Layer 2: 15–20 static WCAG rules (no rendering)
- ✅ 30+ regression tests for static rules
- ✅ Test fixtures: 20 HTML files (broken + correct samples)

**Criteria covered:**
- 1.1.1 (alt text)
- 1.2.1–1.2.9 (media captions)
- 2.4.2 (page title)
- 3.1.1 (language)
- 3.3.x (form labels)
- 4.1.2 (ARIA attributes)

**Effort:** 2 dev FTE

**Decision point:** If rendering unavailable, static layer still adds 6 criteria. Worth shipping?

---

### Sprint 2: Rendering Infrastructure Decision (Week 2–3)

**Choose one:**

| Option | Pros | Cons | Timeline |
|--------|------|------|----------|
| **Puppeteer** (Node.js) | Battle-tested, Chrome-native, fast CDP | Requires Node.js runtime, subprocess overhead | 1 week integration |
| **Playwright** (Python native) | Integrated with Python, simpler subprocess | Slightly newer, larger binary | 1 week integration |
| **Selenium** (Classic) | Mature, known issues known | Slower, less CDP access, outdated | 1.5 weeks |
| **None (static only)** | Simpler, no browser dependency | Can't measure contrast/reflow/focus | Option to defer |

**Recommendation:** Start with **Playwright** (Python-native, minimal subprocess complexity). Lock this choice before Sprint 3.

---

### Sprint 3: Rendering Rules (Weeks 4–5)

**If rendering chosen:**

**Deliverables:**
- ✅ Contrast measurement (1.4.3)
- ✅ Reflow/zoom testing (1.4.4, 1.4.10)
- ✅ Focus visibility (2.4.7)
- ✅ Non-text contrast (1.4.11)
- ✅ Hover/focus overlap (1.4.13)
- ✅ 20+ rendering regression tests
- ✅ HTML fixtures for rendering tests

**Criteria covered:**
- 1.4.3, 1.4.4, 1.4.10, 1.4.11, 1.4.13

**Effort:** 2 dev, 1 QA

**Risk:** Rendering is non-deterministic (font rendering, subpixel antialiasing). Lock baseline tests carefully.

---

### Sprint 4: Keyboard + Interactive Rules (Weeks 6–7)

**Deliverables:**
- ✅ Keyboard navigation simulation (2.1.1, 2.1.2)
- ✅ Focus order detection (2.4.3)
- ✅ Focus trap detection (2.1.2)
- ✅ 15+ interactive regression tests
- ✅ HTML fixtures: form, modal, nested menu

**Criteria covered:**
- 2.1.1, 2.1.2, 2.4.3

**Effort:** 1.5 dev, 0.5 QA

**Challenge:** Keyboard simulation via CDP is finicky. Plan for this being the "sticky" sprint.

---

### Sprint 5: Integration + Polish (Weeks 8–9)

**Deliverables:**
- ✅ HTML analyzer wired into function_app.py
- ✅ Docker image updated with Puppeteer/Playwright + Chrome
- ✅ Unified FactSheet structure (DOCX + PPTX + HTML)
- ✅ Regression suite expanded to 100+ tests (locked)
- ✅ Capabilities document updated with Phase 2 results
- ✅ Smoke tests: end-to-end analysis on sample HTML pages

**Effort:** 1 dev, 1 QA

---

## Success Metrics

| Metric | Target |
|--------|--------|
| Static HTML rules pass rate | 100% |
| Rendering test pass rate | 95%+ (accept non-determinism) |
| Keyboard navigation test pass rate | 100% |
| Total regression tests | 100+ (locked) |
| False positive rate (rendering) | < 5% |
| False negative rate (contrast) | < 2% |
| End-to-end latency (HTML page) | < 60 seconds (static + rendering) |
| Docker image size | < 2GB (with browser) |

---

## Risks & Mitigation

### Risk 1: Rendering Latency

**Problem:** Each page takes 30+ seconds to render. Customers won't tolerate this.

**Mitigation:**
- Render layer is async; doesn't block static findings
- Offer "Fast Scan" (static only) vs "Deep Scan" (with rendering) in UI
- Cache rendered pages by URL hash (if same URL, reuse results for 1 hour)
- Set timeout: if rendering takes > 30s, return static findings + timeout message

---

### Risk 2: Non-Deterministic Rendering Tests

**Problem:** Same page renders differently on different runs (font antialiasing, subpixel positions).

**Mitigation:**
- Lock test fixtures carefully; use regression suite
- For contrast measurement, add 5% tolerance (e.g., 4.5:1 becomes "passing if ≥ 4.3:1")
- Screenshot-based tests (focus visibility) may need per-fixture baselines
- Document known flaky tests and accept them

---

### Risk 3: Keyboard Simulation Failure

**Problem:** CDP keyboard events don't fire the same as real keyboard (timing, event order).

**Mitigation:**
- Test on real browsers first (manual review of expected behavior)
- Use fixture-based regression: lock expected focus order per HTML file
- If simulation unreliable, fall back to: "Keyboard navigation likely works; manual verification recommended"

---

### Risk 4: Docker Image Bloat

**Problem:** Adding Puppeteer + Chrome adds 1–2GB to Docker image.

**Mitigation:**
- Multi-stage Docker build: base image (Python + static deps) + optional chrome layer
- Offer two Docker images: "lite" (no rendering) and "full" (with rendering)
- Customers can choose based on needs
- Document: "Lite supports DOCX/PPTX and basic HTML; Full adds rendering tests"

---

## Dependency Updates

| Package | Current | Phase 2 | Reason |
|---------|---------|---------|--------|
| beautifulsoup4 | — | 4.12+ | HTML parsing |
| playwright | — | 1.40+ | Headless browser automation (pick this over Puppeteer) |
| pytest-asyncio | — | 0.21+ | Async test framework |
| python-docx | 0.8.x | 0.8.x | No change |
| lxml | 4.x | 4.x | No change |

---

## Deployment Strategy

### Before Phase 2 Starts

- [ ] Allocate 2–3 dev FTE + 1 QA for 9 weeks
- [ ] Decide: Puppeteer vs Playwright (recommend Playwright)
- [ ] Estimate: Docker image size + storage cost
- [ ] Plan: "Lite" vs "Full" image strategy (if needed)

### During Phase 2

- [ ] Week 1–2: HTML parser + static rules ship to staging
- [ ] Week 3: Rendering infra decision finalized; Docker experimental build
- [ ] Week 5: Rendering rules + fixtures ship to staging
- [ ] Week 7: Keyboard rules ship; full test suite locked
- [ ] Week 9: Phase 2 release (production deployment)

### After Phase 2

- [ ] Update capabilities doc: "Documents + HTML coverage"
- [ ] Announce Phase 3 roadmap: PDF + Code Analysis
- [ ] Gather telemetry: which rules fire most? What's the false positive rate in production?
- [ ] Plan Phase 3 based on customer demand

---

## Phase 2 Launch Criteria

**Do NOT ship Phase 2 until:**

- ✅ All 100+ regression tests pass
- ✅ Static HTML rules match Office Checker accuracy for applicable criteria
- ✅ Rendering tests have < 5% false positive rate (measured on 100 real pages)
- ✅ Keyboard navigation tests are lock-tested on 20+ HTML fixtures
- ✅ Contrast measurement verified against manual samples
- ✅ Docker build successful; image size acceptable
- ✅ End-to-end smoke test: upload HTML → get findings → verify remediation guidance
- ✅ Capabilities document reviewed and approved by stakeholder team

---

## Phase 3 Roadmap (Future)

Once Phase 2 ships, start planning Phase 3:

| Component | Effort | Value |
|-----------|--------|-------|
| **PDF Analyzer** | 4 weeks | Medium (some customers) |
| **Code/Codebase Analysis** | 6 weeks | High (developers) |
| **WCAG-EM Report Generation** | 2 weeks | High (compliance) |
| **Accessibility Tree Validation** | 3 weeks | Medium (advanced users) |
| **Accessibility Testing Framework** | 8 weeks | High (CI/CD integration) |

**Recommendation:** After Phase 2, prioritize WCAG-EM reporting (proves compliance) + Code analysis (reaches developers). PDF can wait unless customer demand is high.

---

## Success Story (Phase 2 Complete)

> **"We now offer unified WCAG 2.2 analysis across three formats: Office documents, HTML pages, and (coming soon) source code. Our customers can drop a file or paste a URL, and we tell them exactly what's broken and how to fix it. We cover 40+ WCAG criteria, with OCR detecting images of text and rendering tests confirming contrast and reflow. We've locked 100+ regression tests to ensure consistency. Phase 3 will add code analysis and WCAG-EM reporting for full compliance validation."**

---

## Next Step

Approve this roadmap. Then:

1. Pick rendering tool (Puppeteer vs Playwright)
2. Allocate engineering team
3. Kick off Sprint 1: HTML parser + static rules
4. Start building test fixtures

Ready?
