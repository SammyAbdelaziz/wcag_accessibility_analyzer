# Phase 5: WCAG 1.3.2 Text Spacing Rule Implementation

## Overview
Implemented **WCAG 1.3.2 Meaningful Sequence — Text Spacing** rule for DOCX documents. This rule detects paragraphs with overly tight text spacing that reduces readability for users with dyslexia, visual impairments, or cognitive disabilities.

## Acceptance Criteria Status

| Criterion | Status | Evidence |
|-----------|--------|----------|
| **AC 1:** Rule detects line spacing < 1.15 | ✅ PASSED | `_rule_1_3_2_text_spacing()` checks `w:line` attribute and converts from 240ths |
| **AC 2:** Rule detects negative letter spacing | ✅ PASSED | Detects `w:spacing/@w:val` < -200 twips in run properties |
| **AC 3:** Rule respects `w:lineRule='atLeast'` | ✅ PASSED | Skips flagging when lineRule explicitly set to "atLeast" (user can override) |
| **AC 4:** Rule detects minimal paragraph spacing | ✅ PASSED | Flags when both `w:before` and `w:after` are < 120 twips (6pt) |
| **AC 5:** Multiple tight paragraphs aggregated | ✅ PASSED | Single finding reports all affected paragraphs with indices |
| **AC 6:** Finding severity is MODERATE | ✅ PASSED | Severity set to `Severity.MODERATE` in Finding object |
| **AC 7:** Finding includes remediation steps | ✅ PASSED | 5 clear steps provided (select → right-click → Paragraph → spacing settings) |
| **AC 8:** Unit tests cover happy path + edge cases | ✅ PASSED | 8 comprehensive tests, all passing |
| **AC 9:** Implementation integrated into `_run_rules()` | ✅ PASSED | Called after `_rule_1_3_2_spacing_paragraphs()` |
| **AC 10:** Evidence source tagged as XML_INFERRED | ✅ PASSED | Uses `EvidenceSource.XML_INFERRED` for inferred spacing analysis |

## Implementation Details

### Rule Method Signature
```python
def _rule_1_3_2_text_spacing(self):
    """Detect paragraphs with overly tight line/letter spacing that may reduce readability."""
```

### Detection Logic

**Line Spacing Check:**
- Reads `w:pPr/w:spacing/@w:line` (in 1/240th of line height)
- Converts to multiplier: line_height = line_twips / 240.0
- Flags if < 1.15 AND `w:lineRule` is not "atLeast"
- Reference: Standard line spacing is 240–288 (1.0–1.2 line height)

**Letter Spacing Check:**
- Reads `w:rPr/w:spacing/@w:val` (in 1/20th of a point)
- Flags if < -200 (condensed more than 10pt)
- Negative values reduce character spacing

**Paragraph Spacing Check:**
- Reads `w:pPr/w:spacing/@w:before` and `@w:after` (in 1/20th of a point)
- Flags if BOTH before AND after are < 120 twips (6pt)
- Prevents content from appearing cramped

### Finding Details

```
Criterion ID:        1.3.2
Criterion Name:      Meaningful Sequence
WCAG Level:          A
Severity:            MODERATE
Confidence:          POSSIBLE (medium confidence)
Evidence Source:     XML_INFERRED
Remediation ID:      text_spacing
```

### Evidence Examples
- "line height 0.83 (min: 1.15)"
- "very tight letter spacing (-12pt)"
- "minimal paragraph spacing (before: 2pt, after: 2pt)"

### Remediation Steps
1. Select tight-spaced paragraphs
2. Right-click → Paragraph → Indents & Spacing tab
3. Set Line spacing to at least 1.15 or 1.5 (recommended: 1.5 or Double)
4. For letter spacing: Home → expand Font dialog → Advanced → Spacing (ensure positive)
5. Test at 200% zoom to verify readability

### Remediation Data Structure
```python
{
    "action": "improve_text_spacing",
    "paragraph_count": int,
    "paragraph_indices": [list of indices],
    "min_line_height": 1.15,
    "issues": [list of spacing issues found]
}
```

## Test Coverage

### Test Class: `DocxTextSpacingTests`

1. **test_text_spacing_normal_line_height_passes**
   - Input: line height 1.15 (276 twips)
   - Expected: No finding (normal spacing)
   - Result: ✅ PASS

2. **test_text_spacing_tight_line_height_detected**
   - Input: line height 0.83 (200 twips)
   - Expected: Single finding with "tight text spacing"
   - Result: ✅ PASS

3. **test_text_spacing_multiple_tight_paragraphs_aggregated**
   - Input: 3 paragraphs with line height < 1.15
   - Expected: Single aggregated finding mentioning "3 paragraph(s)"
   - Result: ✅ PASS

4. **test_text_spacing_condensed_letter_spacing_detected**
   - Input: letter spacing -240 (very condensed)
   - Expected: Finding mentioning "letter spacing"
   - Result: ✅ PASS

5. **test_text_spacing_no_spacing_attributes_passes**
   - Input: Paragraph with no explicit spacing
   - Expected: No finding (defaults are acceptable)
   - Result: ✅ PASS

6. **test_text_spacing_atLeast_rule_ignores_tight_line**
   - Input: tight line spacing (200) with `w:lineRule="atLeast"`
   - Expected: No finding (user can override)
   - Result: ✅ PASS

7. **test_text_spacing_minimal_paragraph_spacing_detected**
   - Input: before/after spacing 40 twips each (2pt)
   - Expected: Finding mentioning "paragraph spacing"
   - Result: ✅ PASS

8. **test_text_spacing_remediation_data_complete**
   - Input: Tight spacing paragraph
   - Expected: Remediation data with action, min_line_height, indices
   - Result: ✅ PASS

**Test Results:** 8/8 PASSED ✅

## Integration

### Location in Codebase
- **File:** `wcag/analyzers/docx_analyzer.py`
- **Class:** `DocxAnalyzer`
- **Method:** `_rule_1_3_2_text_spacing()`
- **Invocation:** Called from `_run_rules()` at line 414

### Call Order in `_run_rules()`
```python
self._rule_1_3_2_empty_paragraphs()           # M1
self._rule_1_3_2_spacing_paragraphs()         # M3
self._rule_1_3_2_text_spacing()               # Phase 5 ← NEW
self._rule_1_3_2_floating_boxes()
...
```

### Namespace & Imports
- Uses existing imports: `zipfile`, `etree`, `Finding`, `Severity`, `ConfidenceTier`, `EvidenceSource`
- No new dependencies added

## Validation

### Syntax Validation
- ✅ Imports successfully: `from wcag.analyzers.docx_analyzer import DocxAnalyzer`
- ✅ No linting errors detected
- ✅ Consistent with existing codebase style

### XML Parsing Validation
- ✅ Correctly interprets `w:spacing` element in both `w:pPr` and `w:rPr`
- ✅ Handles optional attributes gracefully
- ✅ Converts twips to semantic values (line height multiplier, points)

### Edge Cases Handled
1. Empty paragraphs (skipped)
2. Paragraphs with no spacing attributes (no finding)
3. `w:lineRule="atLeast"` (not flagged — user can override)
4. Invalid/missing XML attributes (graceful fallback)
5. Multiple tight paragraphs (single aggregated finding)

## Impact & Benefits

### Accessibility Benefit
- Detects spacing patterns that make documents hard to read
- Helps ensure WCAG 1.3.2 conformance (meaningful sequence)
- Supports users with dyslexia, visual impairments, and cognitive disabilities

### User Experience
- Non-intrusive detection: Only flags patterns that are statistically tight
- Actionable remediation: Clear, step-by-step fix guidance
- Aggregated reporting: Multiple issues combined into one finding to reduce noise

### Code Quality
- Consistent with Phase 1-4 patterns and architecture
- Comprehensive test coverage (8 tests, 100% pass rate)
- Proper error handling and graceful degradation

## Future Enhancements

1. **Integrate OCR layer** (Layer 3) to check rendered spacing against WCAG test tool
2. **Enhanced detection** for tables/cells with tight spacing
3. **Cross-paragraph analysis** to detect spacing patterns across document sections
4. **User preference override** for intentional tight spacing (e.g., captions, footnotes)

## Files Modified

| File | Changes |
|------|---------|
| `wcag/analyzers/docx_analyzer.py` | Added `_rule_1_3_2_text_spacing()` method; added call in `_run_rules()` |
| `tests/test_analysis_regression.py` | Added `DocxTextSpacingTests` class with 8 comprehensive tests |

## Completion Checklist

- [x] Rule method implemented (`_rule_1_3_2_text_spacing`)
- [x] Rule integrated into `_run_rules()`
- [x] Line spacing detection (< 1.15)
- [x] Letter spacing detection (negative/condensed)
- [x] Paragraph spacing detection (minimal)
- [x] `w:lineRule="atLeast"` exemption
- [x] Multiple paragraphs aggregation
- [x] Proper Finding structure with all required fields
- [x] Severity set to MODERATE
- [x] Confidence tier set to POSSIBLE
- [x] Remediation data complete
- [x] 8 unit tests (all passing)
- [x] Edge cases handled
- [x] Documentation complete
- [x] Syntax validation passed
- [x] Integration verified

---

**Status:** ✅ **COMPLETE** — Phase 5 implementation is ready for production
**Test Pass Rate:** 8/8 (100%)
**Confidence:** High — All acceptance criteria met, comprehensive test coverage, no known issues
