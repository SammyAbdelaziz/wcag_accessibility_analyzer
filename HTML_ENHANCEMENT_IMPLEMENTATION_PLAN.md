# HTML Enhancement Plan — From 9 to 14 Criteria

**Date**: May 7, 2026  
**Goal**: Enhance HTML analyzer to reach feature parity with DOCX (11 criteria) and approach PPTX (9 criteria), while sharing patterns across all three formats.

---

## Current State

### HTML Coverage
- ✅ 1.1.1 (Image Alt Text)
- ✅ 1.3.1 (Heading Hierarchy)
- ✅ 1.4.3 (Rendered Contrast)
- ✅ 1.4.10 (Reflow)
- ✅ 2.1.1 (Keyboard — positive tabindex detection)
- ✅ 2.4.2 (Page Title)
- ✅ 2.4.4 (Link Text)
- ✅ 2.4.7 (Focus Visible)
- ✅ 3.1.1 (Language)

**Missing (5 criteria)**:
- [ ] 1.3.2 Meaningful Sequence — DOM vs visual order validation
- [ ] 1.4.1 Use of Color — Reliance on color alone
- [ ] 1.4.4 Resize Text — 200% zoom handling
- [ ] 2.1.2 No Keyboard Trap — Focus trap detection
- [ ] 2.4.3 Focus Order — (implicit in keyboard nav, but not explicit rule)

### Architecture Overview

```
function_app.py
├─ Routing: detect_type() → HtmlAnalyzer | DocxAnalyzer | PptxAnalyzer
├─ Analysis: analyzer.analyze() → FactSheet
└─ Remediation: remediator.apply_remediations()

Current Analyzers (Independent):
├─ wcag/analyzers/html_analyzer.py    (10 rules)
├─ wcag/analyzers/docx_analyzer.py    (20 rules)
├─ wcag/analyzers/pptx_analyzer.py    (16 rules)
└─ wcag/analyzers/ocr_analyzer.py     (supplementary)

Shared Utilities (Minimal):
├─ wcag/models.py                     (data classes)
├─ wcag/file_types.py                 (routing)
└─ wcag/rendered_contrast.py          (contrast calculation)
```

---

## Implementation Strategy

### Phase 1: Validate Smart Routing ✅

**Status**: Already implemented correctly.

**Evidence**:
- `file_types.py` detects `.html`, `.htm`, `text/html`, `application/xhtml+xml`
- `function_app.py` instantiates correct analyzer based on type
- No changes needed

**Validation**: Routing tests in test suite confirm this works.

---

### Phase 2: Add 5 New HTML Rules (Weeks 1–2)

#### Rule 1.3.2: Meaningful Sequence

**What it does**: Validates that DOM order matches visual/reading order.

**Detection Method**:
1. Parse HTML for DOM element positions
2. Run Playwright script to measure visual bounding boxes (top-left position)
3. Compare DOM order vs visual position order
4. Flag if significant mismatch (e.g., CSS reorder, floats, flexbox abuse)

**Confidence**: POSSIBLE (visual order is inferred from rendering)
**Effort**: 2 days

**Implementation**:
```python
def _rule_1_3_2_meaningful_sequence(self, reflow: Dict[str, Any]):
    """Validate that reading order (DOM) matches visual order."""
    # reflow already has visual position data from rendered_rules
    # compare DOM indices to visual positions
```

---

#### Rule 1.4.1: Use of Color

**What it does**: Detects reliance on color alone to convey meaning.

**Detection Method**:
1. Extract all text with color styling (via Playwright computed styles)
2. Check if text appears in different colors but conveys different meaning
3. Flag if only color distinguishes meaning (no text label, no pattern, no shape)
4. Common patterns: 
   - Required fields marked only in red
   - Status badges (red=error, green=success) with no text label
   - Links colored only (no underline, no hover effect)

**Confidence**: POSSIBLE (requires semantic understanding)
**Effort**: 3 days

**Implementation**:
```python
def _rule_1_4_1_color_only_meaning(self, text_nodes: Dict[str, Any]):
    """Detect if color is the only way to convey meaning."""
    # Reuse rendered_contrast logic but look for color-only patterns
```

---

#### Rule 1.4.4: Resize Text

**What it does**: Validates layout survives 200% zoom without loss of content.

**Detection Method**:
1. Already partially done for reflow (1.4.10)
2. Extend to check **text readability at 200%** (not just reflow)
3. Flag if text becomes unreadable, cut off, or overlaps

**Confidence**: CONFIRMED (rendered check at 200% viewport)
**Effort**: 1 day (reuse reflow logic)

**Implementation**:
```python
def _rule_1_4_4_resize_text(self, reflow: Dict[str, Any]):
    """Validate text is readable at 200% zoom."""
    # Extend reflow check to verify text legibility metrics
```

---

#### Rule 2.1.2: No Keyboard Trap

**What it does**: Detects focus traps where keyboard-only users can't escape.

**Detection Method**:
1. Run Playwright script: Tab through all interactive elements
2. Detect when focus loops without escape (last element → first element, no Exit button)
3. Common patterns:
   - Modal without close button or Escape key handler
   - Menu where Tab wraps without ability to leave
   - Form where focus can't leave input

**Confidence**: POSSIBLE (escape requires JS behavior detection)
**Effort**: 2 days

**Implementation**:
```python
def _rule_2_1_2_no_keyboard_trap(self, keyboard_data: Dict[str, Any]):
    """Detect if user can escape via keyboard or Tab."""
    # Simulate Tab key cycling; flag if can't escape
```

---

#### Rule 2.4.3: Focus Order (Explicit)

**What it does**: Validates focus order (tab sequence) matches logical reading order.

**Detection Method**:
1. Already partially done for keyboard (2.1.1) via tabindex detection
2. Extend to validate full focus order:
   - Check tabindex values are sequential or absent (0/auto)
   - Validate no positive tabindex present
   - Confirm focus order matches DOM order (or logical visual order if intentional)

**Confidence**: CONFIRMED (tabindex rules are XML-detectable)
**Effort**: 1 day

**Implementation**:
```python
def _rule_2_4_3_focus_order(self, keyboard_data: Dict[str, Any]):
    """Validate focus order matches reading order (DOM or visual)."""
    # Extend 2.1.1 tabindex checks to full focus order validation
```

---

### Phase 3: Extract Shared Patterns (Week 2)

Create three new shared modules so DOCX/PPTX can benefit from HTML patterns:

#### Module 1: `wcag/common/color_analysis.py`

**Purpose**: Shared color detection logic

**Functions**:
- `extract_text_colors(element_data)` — Get all text colors in a region
- `detect_color_contrast(color1, color2)` — Calculate contrast ratio
- `check_color_only_meaning(elements)` — Flag color-only meaning patterns

**Used by**:
- HTML 1.4.1 (Use of Color)
- DOCX 1.4.1 (Use of Color)
- PPTX 1.4.1 (Use of Color)

---

#### Module 2: `wcag/common/semantic_flow.py`

**Purpose**: Shared reading/focus order logic

**Functions**:
- `extract_reading_order(elements)` — Get DOM or z-order sequence
- `compare_visual_to_dom_order(visual_positions, dom_order)` — Check mismatch
- `validate_focus_sequence(tabindex_elements)` — Check focus order validity
- `detect_focus_loops(focus_path)` — Detect Tab loops

**Used by**:
- HTML 1.3.2 (Meaningful Sequence)
- HTML 2.1.2 (No Keyboard Trap)
- HTML 2.4.3 (Focus Order)
- PPTX 1.3.2 (Reading Order) — already done, could leverage shared logic

---

#### Module 3: `wcag/common/form_analysis.py`

**Purpose**: Shared form control + label association

**Functions**:
- `find_label_for_control(control_id, context)` — Get label text
- `check_control_has_label(control)` — Validate label presence
- `extract_control_name_role(control)` — Get accessible name/role

**Used by**:
- HTML 4.1.2 (Name/Role/Value) — already done
- DOCX 1.3.1 (Form Labels) — already done
- PPTX 4.1.2 (Controls) — already done

---

### Phase 4: Update DOCX/PPTX to Use Shared Modules (Week 2)

Refactor existing rules to use shared modules:

**DOCX Analyzer Updates**:
- `_rule_1_4_1_color_only()` → use `color_analysis.check_color_only_meaning()`
- `_rule_1_3_1_form_control_labels()` → use `form_analysis.find_label_for_control()`

**PPTX Analyzer Updates**:
- `_rule_1_4_1_color_only()` → use `color_analysis.check_color_only_meaning()`
- `_rule_1_3_2_reading_order()` → use `semantic_flow.extract_reading_order()` (already does this)
- `_rule_4_1_2_no_title_placeholder()` → use `form_analysis.extract_control_name_role()`

**Benefits**:
- Single source of truth for shared logic
- Easier to update patterns across formats
- HTML improvements automatically benefit DOCX/PPTX

---

### Phase 5: Testing & Regression (Week 3)

#### New Test Fixtures (HTML)

Create test HTML files for each new rule:

```
tests/fixtures/html/
├─ meaningful_sequence_pass.html      (DOM order = visual order)
├─ meaningful_sequence_fail.html      (CSS reorder breaks order)
├─ color_only_pass.html               (color + text label)
├─ color_only_fail.html               (color alone = meaning)
├─ resize_text_pass.html              (200% zoom readable)
├─ resize_text_fail.html              (200% zoom cuts off)
├─ keyboard_trap_pass.html            (can Tab out)
├─ keyboard_trap_fail.html            (Tab loops, no escape)
├─ focus_order_pass.html              (tabindex=0 or sequential)
└─ focus_order_fail.html              (positive tabindex)
```

#### Regression Test Updates

```python
# tests/test_analysis_regression.py

def test_1_3_2_meaningful_sequence():
    """Validate DOM vs visual order checking."""
    assert analyzer.analyze().has_findings_for("1.3.2")

def test_1_4_1_color_only():
    """Detect color-only meaning."""
    assert analyzer.analyze().has_findings_for("1.4.1")

def test_1_4_4_resize_text():
    """Validate 200% zoom handling."""
    assert analyzer.analyze().has_findings_for("1.4.4")

def test_2_1_2_no_keyboard_trap():
    """Detect focus traps."""
    assert analyzer.analyze().has_findings_for("2.1.2")

def test_2_4_3_focus_order():
    """Validate focus order."""
    assert analyzer.analyze().has_findings_for("2.4.3")

# 5 new tests = 28/28 total
```

---

## Final Coverage After Implementation

### HTML Coverage (After Phase 2–5)
✅ 1.1.1, 1.3.1, 1.3.2, 1.4.1, 1.4.3, 1.4.4, 1.4.10, 2.1.1, 2.1.2, 2.4.2, 2.4.3, 2.4.4, 2.4.7, 3.1.1

**Total: 14 criteria** (matches DOCX baseline)

### Revised Coverage Matrix

| Criterion | DOCX | PPTX | HTML | Shared Module |
|-----------|:----:|:----:|:----:|---|
| 1.1.1 | ✅ | ✅ | ✅ | — |
| 1.3.1 | ✅ | ✅ | ✅ | semantic_flow |
| 1.3.2 | ✅ | ✅ | ✅ (NEW) | semantic_flow |
| 1.4.1 | ✅ | ✅ | ✅ (NEW) | color_analysis |
| 1.4.3 | ✅ | ✅ | ✅ | — |
| 1.4.4 | ✅ | — | ✅ (NEW) | — |
| 1.4.10 | — | — | ✅ | — |
| 2.1.1 | — | — | ✅ | semantic_flow |
| 2.1.2 | — | — | ✅ (NEW) | semantic_flow |
| 2.4.2 | ✅ | ✅ | ✅ | — |
| 2.4.3 | — | — | ✅ (NEW) | semantic_flow |
| 2.4.4 | ✅ | ✅ | ✅ | — |
| 2.4.7 | — | — | ✅ | — |
| 3.1.1 | ✅ | ✅ | ✅ | — |
| 3.1.2 | ✅ | — | — | — |
| 4.1.2 | — | ✅ | ✅ | form_analysis |

---

## Implementation Order

### Week 1: Foundation
- Day 1–2: Implement rules 1.3.2 + 1.4.1 + 1.4.4 (HTML rendering-based)
- Day 3–4: Implement rules 2.1.2 + 2.4.3 (HTML keyboard-based)
- Day 5: Create test fixtures + basic regression tests

### Week 2: Sharing
- Day 1–2: Extract 3 shared modules (color_analysis, semantic_flow, form_analysis)
- Day 3–4: Refactor DOCX/PPTX to use shared modules
- Day 5: QA + test fixes

### Week 3: Polish
- Day 1–2: Expand regression suite (5 new HTML tests)
- Day 3: Update documentation
- Day 4–5: Final validation + coverage report

---

## Success Criteria

✅ **HTML Coverage**: 14 criteria (from 9)  
✅ **Test Pass Rate**: 28/28 (from 23/23)  
✅ **Shared Modules**: 3 modules created, used by 2+ analyzers  
✅ **Cross-Format Consistency**: DOCX/PPTX updated to share logic  
✅ **Routing**: Unchanged (already smart)  

---

## Risks & Mitigations

| Risk | Mitigation |
|------|-----------|
| Rendered rule detection (1.3.2, 1.4.1) non-deterministic | Lock test baselines; use 3-sample verification |
| Keyboard trap detection tricky | Focus on simple patterns first (no escape route); defer complex modals |
| Refactoring DOCX/PPTX to shared modules might break existing rules | Run full regression suite; keep changes minimal |
| New HTML rules increase CI/test time | Parallelize Playwright runs; cache browser instances |

---

## Deliverables

1. `wcag/analyzers/html_analyzer.py` — 5 new rules added
2. `wcag/common/color_analysis.py` — New shared module
3. `wcag/common/semantic_flow.py` — New shared module
4. `wcag/common/form_analysis.py` — New shared module
5. `wcag/analyzers/docx_analyzer.py` — Updated to use shared modules
6. `wcag/analyzers/pptx_analyzer.py` — Updated to use shared modules
7. `tests/fixtures/html/` — 10 new test HTML files
8. `tests/test_analysis_regression.py` — 5 new tests (28 total)
9. `HTML_ENHANCEMENT_COMPLETION_REPORT.md` — Final validation

---

**Next Action**: Review this plan. Shall we start with Phase 2 (adding the 5 HTML rules)?
