# Architecture Optimization Plan – Phase 3+

**Date**: May 7, 2026  
**Status**: Planning Phase  
**Goal**: Refactor for DRY principles, enable cross-format knowledge sharing, and optimize performance.

---

## Current State Analysis

### Duplicated Logic Detected

| Item | Location(s) | Type | Opportunity |
|------|-----------|------|-------------|
| `_hex_luminance()` | docx_analyzer.py | Color analysis | Extract to shared module |
| `GENERIC_LINK_TEXT` regex | html, docx, pptx analyzers | Pattern matching | Move to shared constants |
| `URL_PATTERN` regex | html, docx, pptx analyzers | Pattern matching | Move to shared constants |
| `_is_generic_title()` | pptx_analyzer.py, docx_analyzer.py | Heading detection | Extract to shared module |
| Color contrast checks | docx, pptx, html | Contrast validation | Share logic |
| Form label logic | html (rule 4.1.2) | Form analysis | Share with docx/pptx |
| Reading order checks | html (1.3.2), pptx (1.3.2) | Semantic flow | Share logic |
| Heading hierarchy | html (1.3.1), docx | Structure detection | Share logic |

### Current Architecture

```
wcag/
├── analyzers/
│   ├── html_analyzer.py      (14 rules, ~1500 LOC)
│   ├── docx_analyzer.py      (20 rules, ~2000 LOC)
│   ├── pptx_analyzer.py      (16 rules, ~1800 LOC)
│   ├── object_model.py
│   ├── ocr_analyzer.py
│   └── __init__.py
├── models.py                  (Finding, FactSheet, etc.)
├── file_types.py              (Smart routing)
├── rendered_contrast.py
├── theme_resolver.py
└── __init__.py
```

**Drawbacks**:
- Code duplication across analyzers
- Inconsistent rule implementations
- Difficult to add new cross-format rules
- Hard to maintain common patterns

### Rule Distribution

| Analyzer | Count | Focus | Gaps |
|----------|-------|-------|------|
| HTML | 14 | Rendered content, keyboard, contrast | Missing: color-only, focus order (partially) |
| DOCX | 20 | Structure, semantic meaning, text styling | Missing: form field validation, color-only |
| PPTX | 16 | Structure, reading order, theme colors | Missing: color-only, focus order |

---

## Phase 3: Shared Modules Strategy

### 3.1 Create Common Utilities Module

**File**: `wcag/common/utils.py`

```python
# Color analysis utilities
def hex_luminance(hex_str: str) -> float:
    """Shared luminance calculation for all formats."""

def contrast_ratio(lum1: float, lum2: float) -> float:
    """Calculate WCAG contrast ratio."""

# Pattern utilities  
GENERIC_LINK_TEXT = re.compile(...)
URL_PATTERN = re.compile(...)
HEADING_PATTERNS = [...]
UNICODE_CHECKBOXES = {'☐', '☑', ...}

# Type checking utilities
def is_generic_text(text: str, pattern_list: List[re.Pattern]) -> bool:
    """Check if text matches generic patterns."""
```

**Benefits**:
- Single source of truth for patterns
- Consistent color calculations
- Easier maintenance

### 3.2 Create Color Analysis Module

**File**: `wcag/common/color_analysis.py`

```python
class ColorAnalyzer:
    """Shared color analysis for 1.4.1, 1.4.3 across all formats."""
    
    def detect_color_only_meaning(
        self, 
        elements: List[Dict],
        context: str = "html"  # "html", "docx", "pptx"
    ) -> List[Finding]:
        """Detect reliance on color alone (WCAG 1.4.1)."""
    
    def check_contrast(
        self,
        fg_color: str,
        bg_color: str,
        level: str = "AA"  # "A" or "AA"
    ) -> Tuple[float, bool]:
        """Check color contrast ratio."""
    
    def extract_colors(
        self,
        element: Dict,
        context: str
    ) -> Tuple[Optional[str], Optional[str]]:
        """Extract FG/BG colors from element (format-specific)."""
```

**WCAG Rules**:
- 1.4.1 – Color Alone (Level A)
- 1.4.3 – Contrast Minimum (Level AA)
- 1.4.11 – Non-text Contrast (Level AA)

### 3.3 Create Semantic Flow Module

**File**: `wcag/common/semantic_flow.py`

```python
class SemanticFlowAnalyzer:
    """Analyze reading order, focus order, heading hierarchy."""
    
    def check_meaningful_sequence(
        self,
        elements: List[Dict],
        context: str = "html"
    ) -> List[Finding]:
        """WCAG 1.3.2 – Meaningful Sequence."""
    
    def validate_heading_hierarchy(
        self,
        headings: List[Dict]
    ) -> List[Finding]:
        """WCAG 1.3.1 – Info and Relationships (headings)."""
    
    def check_focus_order(
        self,
        focusable: List[Dict],
        context: str = "html"
    ) -> List[Finding]:
        """WCAG 2.4.3 – Focus Order."""
```

**WCAG Rules**:
- 1.3.1 – Info and Relationships (Heading hierarchy)
- 1.3.2 – Meaningful Sequence
- 2.4.3 – Focus Order
- 2.4.7 – Focus Visible (HTML-specific)

### 3.4 Create Form Analysis Module

**File**: `wcag/common/form_analysis.py`

```python
class FormAnalyzer:
    """Analyze form structure and labels across formats."""
    
    def validate_labels(
        self,
        inputs: List[Dict],
        context: str = "html"
    ) -> List[Finding]:
        """WCAG 4.1.2 – Name, Role, Value (labels)."""
    
    def detect_form_controls(
        self,
        elements: List[Dict],
        context: str
    ) -> List[Dict]:
        """Extract form controls in a format-agnostic way."""
```

**WCAG Rules**:
- 4.1.2 – Name, Role, Value (Form fields)

---

## Phase 4: Refactoring Strategy

### 4.1 HTML Analyzer Refactoring

**Current**: 14 rules, standalone implementations  
**After**: 14 rules + shared modules

```python
from wcag.common.color_analysis import ColorAnalyzer
from wcag.common.semantic_flow import SemanticFlowAnalyzer
from wcag.common.form_analysis import FormAnalyzer

class HtmlAnalyzer:
    def __init__(self):
        self.color_analyzer = ColorAnalyzer()
        self.flow_analyzer = SemanticFlowAnalyzer()
        self.form_analyzer = FormAnalyzer()
    
    def _rule_1_4_1_color_only(self, text_nodes):
        """Delegate to shared module."""
        return self.color_analyzer.detect_color_only_meaning(
            text_nodes, 
            context="html"
        )
    
    def _rule_1_3_2_meaningful_sequence(self, keyboard_data):
        """Delegate to shared module."""
        return self.flow_analyzer.check_meaningful_sequence(
            keyboard_data.get("focusableElements"),
            context="html"
        )
    
    def _rule_4_1_2_input_name(self, inputs):
        """Delegate to shared module."""
        return self.form_analyzer.validate_labels(inputs, context="html")
```

**Benefits**:
- Reduced duplication
- Consistent rule logic across formats
- Easier to add new rules

### 4.2 DOCX Analyzer Enhancements

**Current Coverage**: 20 rules  
**Target**: Add 5 new rules from HTML analyzer

| New Rule | WCAG | Effort | Impact |
|----------|------|--------|--------|
| 1.4.1 | Color Alone | Low | Leverages ColorAnalyzer |
| 1.3.2 | Meaningful Sequence | Medium | Leverages SemanticFlowAnalyzer |
| 2.1.2 | Keyboard Trap | N/A | Not applicable (static doc) |
| 2.4.3 | Focus Order | N/A | Not applicable (static doc) |
| 1.4.4 | Resize Text | Medium | Text size analysis |

**Strategy**:
- Add 1.4.1 (color-only) via ColorAnalyzer
- Add 1.3.2 (meaningful sequence) via SemanticFlowAnalyzer
- Add 1.4.4 (text size/zoom) as document-level rule
- Extend 1.3.1 (heading hierarchy) via SemanticFlowAnalyzer

**Target**: 22-24 rules for DOCX

### 4.3 PPTX Analyzer Enhancements

**Current Coverage**: 16 rules  
**Target**: Add 3-4 new rules

| New Rule | WCAG | Effort | Impact |
|----------|------|--------|--------|
| 1.4.1 | Color Alone | Low | Leverages ColorAnalyzer |
| 2.1.1 | Keyboard | N/A | Not applicable (presentation) |
| 2.4.7 | Focus Visible | N/A | Not applicable (presentation) |

**Strategy**:
- Add 1.4.1 (color-only) via ColorAnalyzer
- Enhance 1.3.1 (heading hierarchy) via SemanticFlowAnalyzer
- Add 1.4.4 (text size) as slide-level rule

**Target**: 18-20 rules for PPTX

---

## Phase 5: Testing & Validation

### 5.1 Real Content Testing

**Test Set**: Sample documents from workspace

1. **HTML Testing**
   - Test current 14 rules on real pages
   - Validate shared module integration
   - Benchmark performance

2. **DOCX Testing**
   - Test new rules on real documents
   - Validate 1.4.1 (color-only) detection
   - Verify no regressions on existing 20 rules

3. **PPTX Testing**
   - Test new rules on real presentations
   - Validate 1.4.1 (color-only) detection
   - Verify no regressions on existing 16 rules

### 5.2 Architecture Validation

- **Code coverage**: Ensure >90% test coverage on shared modules
- **Performance**: Benchmark analyzer speed before/after
- **Consistency**: Verify rules behave identically across formats

### 5.3 Regression Testing

- Full test suite on all three formats
- Ensure no breaking changes
- Validate shared module integration

---

## Implementation Timeline

| Phase | Duration | Tasks | Outcome |
|-------|----------|-------|---------|
| **Phase 3.1** | 1 hour | Create utils.py, color_analysis.py | Shared utilities |
| **Phase 3.2** | 1.5 hours | Create semantic_flow.py, form_analysis.py | Shared analyzers |
| **Phase 4.1** | 1 hour | Refactor HTML analyzer | HTML uses shared modules |
| **Phase 4.2** | 1.5 hours | Add 4-5 rules to DOCX | 22-24 rules for DOCX |
| **Phase 4.3** | 1 hour | Add 2-3 rules to PPTX | 18-20 rules for PPTX |
| **Phase 5** | 1.5 hours | Real content testing, validation | Production-ready |

**Total**: ~7.5 hours

---

## Success Criteria

✅ **Architecture**:
- [ ] Zero code duplication between analyzers
- [ ] <10% LOC increase (new rules offset by refactoring)
- [ ] Shared modules have >90% test coverage
- [ ] Clear separation of concerns

✅ **Coverage**:
- [ ] HTML: 14 rules → 14 rules (stable)
- [ ] DOCX: 20 rules → 22-24 rules (+2-4)
- [ ] PPTX: 16 rules → 18-20 rules (+2-4)

✅ **Testing**:
- [ ] All existing tests pass
- [ ] New shared module tests cover edge cases
- [ ] Real content testing validates accuracy
- [ ] Performance within baseline

✅ **Maintainability**:
- [ ] Adding a new cross-format rule takes <30 min
- [ ] Rule logic updates propagate automatically
- [ ] Clear documentation for each shared module

---

## Open Questions

1. **Should 2.1.2 (keyboard trap) be added to DOCX?**
   - Answer: NO – keyboard traps are runtime behavior, not detectable in static documents

2. **How to handle format-specific logic in shared modules?**
   - Answer: Use `context` parameter to pass format hints (e.g., "html", "docx", "pptx")

3. **Should we move file routing to a shared location?**
   - Answer: YES – refactor `file_types.py` to use analyzers as plugins

4. **How to validate color-only detection in DOCX/PPTX?**
   - Answer: Extract shape/text colors via theme resolver, apply ColorAnalyzer

---

## Risk Mitigation

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|-----------|
| Regression in existing rules | Medium | High | Comprehensive regression testing before/after |
| Shared modules too opinionated | Medium | Medium | Design modules with clear abstraction, test on all formats |
| Performance degradation | Low | Medium | Benchmark before/after, optimize hot paths |
| Format-specific edge cases | Medium | Low | Use context parameter, test each format separately |

---

## Next Steps

1. Create `wcag/common/` directory
2. Implement utils.py (constants, helper functions)
3. Implement color_analysis.py
4. Implement semantic_flow.py
5. Implement form_analysis.py
6. Refactor HTML analyzer to use shared modules
7. Test HTML analyzer with real content
8. Add new rules to DOCX analyzer
9. Test DOCX analyzer with real content
10. Add new rules to PPTX analyzer
11. Test PPTX analyzer with real content
12. Full regression testing
13. Optimization and performance tuning
