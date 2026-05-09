# WCAG 4.1.3: Status Messages (Live Regions) Implementation

## Overview
This document describes the implementation of **WCAG 4.1.3 (Status Messages)** for HTML analysis, which validates proper use of ARIA live regions for announcing dynamic content changes to screen reader users.

## WCAG 4.1.3 Specification
**Level:** AAA  
**Criterion:** "In content implemented using markup languages, status messages can be programmatically determined through role or properties such that they can be presented to the user by assistive technologies without receiving focus."

## What This Rule Checks

### 1. Valid aria-live Values (CONFIRMED)
The rule validates that elements with `aria-live` use only valid values:
- **`polite`** - Announcement waits for current speech to finish (default, recommended)
- **`assertive`** - Announcement interrupts current speech (urgent alerts only)
- **`off`** - Announcement disabled (intentional suppression)

**Invalid values** detected:
- Typos: `quickly`, `poliet`, `silent` (should be `polite` or `off`)
- Non-standard values not in the ARIA spec

**Severity:** SERIOUS  
**Confidence:** CONFIRMED (DOM_DIRECT) - validated directly from HTML markup

### 2. Missing aria-atomic for Dynamic Regions (POSSIBLE - Best Practice)
For elements with `aria-live="polite"` or `aria-live="assertive"`, the rule checks for `aria-atomic="true"`.

**Why this matters:**
- `aria-atomic="true"` tells screen readers to announce the entire region when it changes
- Without it, only the changed parts are announced, losing context
- Example: "Error: field required" should be read as one phrase, not separately

**Severity:** MINOR  
**Confidence:** POSSIBLE - best practice suggestion, not a strict requirement

## Implementation Details

### File Location
`wcag/analyzers/html_analyzer.py`

### Method
```python
def _rule_4_1_3_live_regions(self):
    """WCAG 4.1.3: Validate proper use of ARIA live regions for status messages."""
```

### Key Features
1. **Comment Filtering** - Removes HTML comments to avoid false positives from comments containing `aria-live`
2. **ID Extraction** - Captures element IDs when available for precise location reporting
3. **Dual Validation** - Checks both validity of aria-live values and presence of aria-atomic
4. **Limited Reporting** - Reports only first 3 invalid values and first 2 missing atomic issues to avoid noise

### Code Flow
1. Parse HTML to remove comments
2. Find all elements with `aria-live` attribute using regex
3. For each element:
   - Extract aria-live value and element ID
   - Validate aria-live is one of: `polite`, `assertive`, `off`
   - If valid and dynamic (polite/assertive), check for `aria-atomic`
4. Report findings to confirmed_findings or possible_findings

## Test Fixture
Location: `tests/fixtures/html/live_regions_test.html`

### Test Cases
| Element ID | aria-live | aria-atomic | Expected Finding |
|-----------|-----------|-------------|------------------|
| status-good | polite | true | ✓ PASS |
| alert-urgent | assertive | true | ✓ PASS |
| status-bad1 | quickly | — | ✗ Invalid value |
| status-bad2 | poliet | true | ✗ Invalid value |
| status-missing-atomic | polite | — | ⚠ Missing atomic |
| status-off | off | — | ✓ PASS |
| status-bad3 | silent | — | ✗ Invalid value |

### Test Results
```
✅ PASS - Expected: 3 confirmed, 1 possible
  Got: 3 confirmed, 1 possible
```

## Remediation Guidance

### For Invalid aria-live Values
1. Replace invalid value with one of: `polite`, `assertive`, or `off`
2. Use `polite` for most cases (wait for pause before announcing)
3. Use `assertive` only for urgent alerts that need immediate attention
4. Use `off` only when intentionally suppressing announcements

### For Missing aria-atomic
1. Add `aria-atomic="true"` to the element
2. This ensures screen readers announce the full region text as one unit
3. Recommended for elements with multiple parts (e.g., "Error: field required")

### Example Fix
**Before (WCAG violation):**
```html
<div aria-live="polite">
    Email validation: <strong>This field is required</strong>
</div>
```

**After (WCAG 4.1.3 compliant):**
```html
<div aria-live="polite" aria-atomic="true" role="status">
    Email validation: <strong>This field is required</strong>
</div>
```

## Confidence Levels

### CONFIRMED (DOM_DIRECT)
- Invalid aria-live values
- Ratio: 100% confident
- Source: Direct HTML markup inspection

### POSSIBLE (DOM_DIRECT)
- Missing aria-atomic on valid live regions
- Ratio: 60-70% confident (best practice, not strict requirement)
- Source: ARIA structure inspection

## Integration Points

### Called From
- `_run_rules()` method in HtmlAnalyzer

### Uses
- Finding dataclass (models.py)
- EvidenceSource enum (BROWSER_RENDERED, DOM_DIRECT)
- Severity enum (SERIOUS, MINOR)
- ConfidenceTier enum (CONFIRMED, POSSIBLE)

## Limitations & Notes

1. **Static Analysis Only** - Rule checks markup presence, not runtime behavior
2. **No Content Analysis** - Rule doesn't validate actual message content
3. **Simplified Detection** - Regex-based detection, not full DOM parsing
4. **Comment Filtering** - Deliberately removes comments to avoid false positives
5. **Limited Reporting** - First 3 invalid, first 2 missing (configurable)

## References

- [WCAG 2.1 4.1.3 Status Messages](https://www.w3.org/WAI/WCAG21/Understanding/status-messages.html)
- [ARIA Live Regions](https://www.w3.org/WAI/ARIA/apg/patterns/liveregion/)
- [Using aria-atomic](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Attributes/aria-atomic)
- [Using aria-live](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Attributes/aria-live)

## Test Command

```bash
cd c:\Users\sabdelaziz\Desktop\wcag-container-extract\wwwroot
python test_4_1_3.py
```

## Next Steps

1. ✅ Core implementation complete
2. ✅ Test fixture created and passing
3. Next: Integration with full test suite
4. Next: Real-world HTML document testing
5. Next: Expand to detect missing `role="status"` or `role="alert"`
