# Strategic Analysis: Next Phase Direction

**Date:** May 7, 2026  
**Current State:** Phase 5 Complete (WCAG 1.3.2 Text Spacing Rule)  
**Decision Point:** Architecture & Roadmap for next phase

---

## Current Architecture Overview

### Copilot Studio Agent (WCAGReviewerDev_analysis)
```
┌─────────────────────────────────────┐
│  Copilot Studio Bot                 │
│  ├─ Topics: CaptureFile, etc.       │
│  ├─ File Analysis: ✅ Enabled       │
│  ├─ Generative Actions: ✅          │
│  └─ Channels: Teams + M365 Copilot  │
└──────────────┬──────────────────────┘
               │
               ▼
        ┌──────────────┐
        │ WCAGPython   │ (Action)
        │ Review       │
        └──────┬───────┘
               │
               ▼
    ┌──────────────────────────────┐
    │ Python Analyzer              │
    │                              │
    │ ├─ DocxAnalyzer             │ (16 rules)
    │ ├─ PptxAnalyzer             │ (12 rules)
    │ ├─ HtmlAnalyzer             │ (18 rules)
    │ ├─ OcrAnalyzer              │ (Layer 3)
    │ └─ RenderedContrastAnalyzer │
    └──────────────────────────────┘
```

### Current Unified Architecture (Monolithic)
- **Single entry point:** All formats → `wcag_file_types.detect_type()`
- **Shared rules:** Common logic (color, contrast, spacing)
- **Format-specific rules:** Per-analyzer implementations
- **One `FactSheet` model:** All format findings merged into same object
- **Single orchestration:** All formats use `function_app.py`

**Pros of Current Approach:**
- ✅ Centralized logic easy to maintain
- ✅ Shared rules avoid duplication (color contrast, language detection)
- ✅ Single JSON output format for UI
- ✅ Easier testing (one test suite)
- ✅ Simpler CI/CD pipeline

**Cons of Current Approach:**
- ❌ HTML rules mix with DOCX/PPTX (unrelated concerns)
- ❌ Performance: Loads all analyzers even for single format
- ❌ Harder to scale (new format = modify core)
- ❌ Format-specific optimizations harder (e.g., OCR only for DOCX)
- ❌ UI must handle all format variants (complexity in Copilot Studio)

---

## Option 1: Keep Monolithic (Unified Analysis)

**Description:** Continue current architecture. Add new rules to existing analyzers, refine coverage.

### Next Phase Work (continuing as-is):
1. **Expand WCAG 2.2 coverage** (currently at ~46 criteria)
   - Add 1.1.1 enhancements (OCR-based image analysis)
   - Add 1.4.11 (Non-text Contrast) - UI components
   - Add 2.1.1 improvements (keyboard accessibility)
   - Add 3.2.x (Predictability) rules
   - Add 3.3.x (Input Assistance) rules

2. **Refine existing rules** (high-value targets):
   - Phase 6: 1.3.1 (table header associations) → expand complexity detection
   - Phase 7: 1.4.3 (contrast) → add more color space support
   - Phase 8: Remediation → add automated fixes for simple rules

3. **Layer 2 Enhancements**
   - Improve heuristics for images of text
   - Enhance semantic flow analysis
   - Better form field detection

4. **Layer 3 (OCR) Integration**
   - Currently graceful no-op when LibreOffice absent
   - Could upgrade 1.4.5 findings from POSSIBLE → CONFIRMED

### Pros:
- Minimal refactoring needed
- Clear incremental progress
- Can leverage shared test framework
- Single FactSheet model simplifies UI integration

### Cons:
- Becomes increasingly complex as rules grow
- Harder to maintain focus (46 → 100+ rules = cognitive load)
- Performance may suffer as analyzer grows
- Hard to "pause" work on one format without affecting others

### Effort Estimate:
- **1.1.1 Enhanced:** 1-2 weeks
- **1.4.11 New:** 1 week
- **2.1.1 Enhanced:** 1 week
- **3.2/3.3 New rules:** 3-4 weeks
- **Remediation improvements:** 2-3 weeks
- **OCR integration:** 2 weeks

**Total: ~10-13 weeks for 60-80% WCAG 2.2 coverage**

---

## Option 2: Split by Format (Modular Architecture)

**Description:** Separate analyzers into distinct format-specific modules with shared utilities.

```
├─ wcag/
│  ├─ shared/
│  │  ├─ base_analyzer.py       (abstract base)
│  │  ├─ color_analyzer.py      (shared logic)
│  │  ├─ contrast_models.py     (shared)
│  │  └─ models.py             (Finding, FactSheet)
│  │
│  ├─ docx/
│  │  ├─ docx_analyzer.py       (DOCX-specific)
│  │  ├─ docx_rules/
│  │  │  ├─ structured_rules.py (1.3.1, 1.3.2)
│  │  │  ├─ appearance_rules.py (1.4.x)
│  │  │  └─ ...
│  │  └─ docx_test_suite.py
│  │
│  ├─ pptx/
│  │  ├─ pptx_analyzer.py
│  │  ├─ pptx_rules/
│  │  └─ pptx_test_suite.py
│  │
│  └─ html/
│     ├─ html_analyzer.py
│     ├─ html_rules/
│     └─ html_test_suite.py
│
├─ layers/
│  ├─ layer2_semantic.py
│  ├─ layer3_ocr.py
│  └─ layer4_rendered.py
│
└─ function_app.py (router)
```

### Architectural Changes:

**Before (current):**
```python
# function_app.py
file_type = detect_type(filename)
if file_type == 'docx':
    analyzer = DocxAnalyzer(data, filename)
elif file_type == 'html':
    analyzer = HtmlAnalyzer(data, filename)
fact_sheet = analyzer.analyze()
return fact_sheet.to_dict()
```

**After (modular):**
```python
# function_app.py (router)
from wcag.docx.docx_analyzer import DocxAnalyzer
from wcag.pptx.pptx_analyzer import PptxAnalyzer
from wcag.html.html_analyzer import HtmlAnalyzer

analyzers = {
    'docx': DocxAnalyzer,
    'pptx': PptxAnalyzer,
    'html': HtmlAnalyzer,
}
analyzer_class = analyzers[file_type]
analyzer = analyzer_class(data, filename)
fact_sheet = analyzer.analyze()
return fact_sheet.to_dict()
```

### Pros:
- Clear separation of concerns
- Easier to scale (add format X without touching format Y)
- Better performance (only load needed analyzer)
- Simpler rules per module
- Can optimize per format (OCR only for DOCX, etc.)
- Easier for teams to work in parallel

### Cons:
- Requires refactoring (~40-50 hours)
- Must extract shared utilities carefully
- More test files to maintain
- Need clear contracts between modules

### Effort Estimate:
- **Refactoring:** 40-50 hours
- **Then gains:** 10-15% faster development on new rules

### Which Rules Should Split?

| Rule | Shared? | Why |
|------|---------|-----|
| 1.4.3 Contrast | Yes | Color logic identical |
| 1.3.1 Headings | No | Specific to DOCX |
| 1.3.1 Tables | No | Different per format |
| 1.1.1 Images | Partial | Alt text check same, location differs |
| 3.1.1 Language | Yes | Same detection everywhere |
| 2.4.2 Titles | No | Different location per format |

---

## Option 3: Hybrid (Smart Routing)

**Description:** Keep monolithic analyzer but add smart routing in Copilot Studio for format-specific conversation flows.

**Changes:**
- Python side: Stays the same (monolithic)
- Copilot Studio: Create format-aware topics
  - `CaptureFile_DOCX` → specific guidance for DOCX
  - `CaptureFile_HTML` → specific guidance for HTML
  - `RemediateFlow_DOCX` → DOCX-specific fixes
  - `RemediateFlow_HTML` → HTML-specific fixes
- UI: Format-aware remediation panels

**Pros:**
- Minimal Python refactoring
- Better UX (user sees format-specific guidance)
- Easier to extend Copilot Studio logic
- Python can still grow monolithic

**Cons:**
- Python side still becomes complex
- Copilot Studio becomes more complex instead
- Doesn't solve performance/scalability issues

---

## Recommended Path (My Assessment)

**For the next 3 months, I recommend: Option 1 (Keep Monolithic) + Targeted Expansion**

### Why?
1. **You're winning with current model** - Phase 5 proved the architecture works
2. **Rule expansion has clear ROI** - Each rule adds measurable value
3. **Refactoring can wait** - Split later when you hit ~80-100 rules
4. **Time-to-value is higher** - New WCAG coverage > architecture
5. **User feedback first** - Try current model with real users before redesigning

### Suggested Next Phases (in priority order):

**Phase 6A: Critical WCAG Gaps (High-Impact, Medium Effort)**
- 1.1.1 Enhanced (images with OCR verification)
- 1.4.11 Non-text Contrast (buttons, form elements)
- 2.1.1 Keyboard (keyboard traps, focus management)
- 3.1.2 Language of Parts (mixed language detection)

**Phase 6B: Remediation Intelligence (High-Impact, High-Effort)**
- Auto-generate DOCX fixes (title, spacing, language)
- Auto-generate HTML fixes (lang attribute, link text)
- Suggest best practices for complex issues

**Phase 7: Audience Analysis (Medium-Impact, Low-Effort)**
- Detect "who breaks this" - dyslexia? low vision? mobility?
- Prioritize findings by disability impact
- Suggest severity based on user persona

**Phase 8: Format-Specific Optimization (Low-Effort)**
- DOCX: Theme colors optimization
- HTML: Rendering context awareness
- PPTX: Slide visibility detection

### When to Refactor (to Option 2)?
- After Phase 8 (100+ rules)
- When new rules take >30% longer to add
- When performance metrics decline
- When team wants to parallelize work

---

## Current Rule Coverage

### DOCX (16 rules)
- ✅ 1.1.1 (Non-text Content) - images
- ✅ 1.3.1 (Info & Relationships) - tables, forms, headings, lists, checkboxes
- ✅ 1.3.2 (Meaningful Sequence) - empty paras, spacing, floating objects, **text spacing** (Phase 5)
- ✅ 1.4.1 (Use of Color)
- ✅ 1.4.3 (Contrast)
- ✅ 1.4.4 (Resize Text)
- ✅ 1.4.5 (Images of Text)
- ✅ 2.4.2 (Page Titled)
- ✅ 2.4.4 (Link Purpose)
- ✅ 3.1.1 (Language)
- ✅ 3.1.2 (Language of Parts)

### PPTX (12 rules)
- ✅ 1.1.1 (Non-text Content)
- ✅ 1.3.1 (Info & Relationships) - lists, inverted lists
- ✅ 1.4.3 (Contrast)
- ✅ 2.4.2 (Page Titled) - slide titles
- ✅ 3.1.1 (Language)

### HTML (18 rules)
- ✅ 1.1.1 (Non-text Content)
- ✅ 1.3.1 (Info & Relationships) - headings, lists, form labels
- ✅ 1.3.2 (Meaningful Sequence)
- ✅ 1.4.1 (Use of Color)
- ✅ 1.4.3 (Contrast)
- ✅ 1.4.10 (Reflow)
- ✅ 2.1.1 (Keyboard)
- ✅ 2.1.2 (No Keyboard Trap)
- ✅ 2.4.2 (Page Titled)
- ✅ 2.4.3 (Focus Order)
- ✅ 2.4.4 (Link Purpose)
- ✅ 2.4.7 (Focus Visible)
- ✅ 3.1.1 (Language)
- ✅ 3.2.x (Predictability) - partially
- ✅ 4.1.2 (Name, Role, Value)

**Overall Coverage: ~46/108 WCAG 2.2 criteria (~43%)**

---

## Decision Questions for You

Before we commit to the next phase, please answer:

1. **User Feedback:** Are real users happy with current output? Any format-specific issues?

2. **Performance:** Are you hitting any latency issues with large files?

3. **Team Size:** How many people will work on WCAG rules going forward?
   - Solo dev → Keep monolithic (easier to maintain)
   - Team → Consider Option 2 (split) for parallel work

4. **Priority:** What matters most for next 3 months?
   - [ ] More criteria coverage (breadth)
   - [ ] Better remediation (depth)
   - [ ] Faster analysis (performance)
   - [ ] Better UX (Copilot Studio integration)

5. **Scope:** Should we:
   - [ ] Stay focused on WCAG 2.2 (46→80 criteria)
   - [ ] Expand to WCAG 2.1 backcompat
   - [ ] Add Section 508 compliance checks
   - [ ] Add PDF/other formats

---

## My Honest Take

**Keep it simple. Add more rules.**

The Copilot Studio integration is working. Your Python analyzer is solid. The bottleneck isn't architecture—it's content (which criteria to add next). 

**Do 6 more months of Phase 5-style work.** Get to 60-70% coverage. Let real users tell you what to build next. THEN refactor if needed.

Architecture decisions are reversible. Feature decisions are not.

---

## Action Items

**If you choose Option 1 (Recommended):**
1. ✅ Phase 5 complete
2. Pick Phase 6A rules (1.1.1 enhanced, 1.4.11, 2.1.1, 3.1.2)
3. Start Phase 6A (2-3 week sprint)
4. Gather user feedback while building

**If you choose Option 2 (Refactor):**
1. Plan refactoring effort (40-50 hours)
2. Extract shared utilities
3. Create module structure
4. Migrate existing rules one-by-one
5. Same test suite (most portable)

**If you choose Option 3 (Hybrid):**
1. Keep Python unchanged
2. Map format → Copilot Studio flows
3. Create format-aware topics
4. Design format-specific remediation panels

---

## Resources

- Current implementation: `/wcag/analyzers/` (3 analyzers, 46 rules)
- Copilot Studio bot: `WCAGReviewerDev_analysis` (already in Teams + M365 Copilot)
- Test suite: `tests/test_analysis_regression.py` (230+ tests)
- Phase 5 deliverables: `PHASE_5_TEXT_SPACING_IMPLEMENTATION.md`

**Ready to discuss?** Let me know which direction resonates, and we can dive deeper into the specific next phase.
