# WCAG 4.1.3 Developer Guide

## Adding Enhancements to Live Regions Rule

This guide helps developers extend the existing `_rule_4_1_3_live_regions()` implementation with additional validations.

## Current Implementation

### What's Already Done
```python
def _rule_4_1_3_live_regions(self):
    1. Removes HTML comments
    2. Finds all aria-live elements
    3. Validates aria-live values (polite/assertive/off)
    4. Checks for aria-atomic on dynamic regions
    5. Reports findings with proper severity/confidence
```

## Enhancement Patterns

### Pattern 1: Adding New Validation Check

**Task:** Detect missing `role="status"` on live regions

**Steps:**
```python
# In _rule_4_1_3_live_regions(), after aria-atomic check:

elif aria_live_value in ("polite", "assertive"):
    # Check for aria-atomic (existing)
    atomic_match = re.search(r'aria-atomic\s*=\s*["\']([^"\']+)["\']', element_content, re.IGNORECASE)
    if not atomic_match:
        missing_atomic_issues.append({...})
    
    # NEW: Check for role="status" or role="alert"
    role_match = re.search(r'role\s*=\s*["\'](?:status|alert)["\']', element_content, re.IGNORECASE)
    if not role_match:
        missing_role_issues.append({
            "element_id": element_id,
            "value": aria_live_value,
        })

# After invalid findings, add new findings report:
for issue in missing_role_issues[:2]:
    self.fact_sheet.possible_findings.append(Finding(
        criterion_id="4.1.3",
        criterion_name="Status Messages",
        wcag_level="AAA",
        issue=f"Live region {issue['element_id']} should have role='status' or role='alert'.",
        # ... rest of Finding fields
    ))
```

**Key Points:**
- Keep regex pattern similar to existing patterns
- Use same Finding structure
- Add to appropriate findings list (confirmed/possible)
- Maintain limit on reported issues ([:2], [:3])

### Pattern 2: Extracting Additional Attributes

**Task:** Extract and validate aria-label on live regions

**Steps:**
```python
# In the loop, after extracting aria-live value:

aria_label_match = re.search(r'aria-label\s*=\s*["\']([^"\']+)["\']', element_content, re.IGNORECASE)
aria_label = aria_label_match.group(1) if aria_label_match else None

# Then use in validation:
if aria_live_value in ("polite", "assertive"):
    if not aria_label:
        missing_label_issues.append({
            "element_id": element_id,
            "value": aria_live_value,
        })
```

**Common Attributes to Extract:**
- `role="..."` - Use `(?:status|alert)` pattern
- `aria-label="..."` - Use `[^"\']+` to capture text
- `aria-labelledby="..."` - Reference to other element
- `aria-busy="..."` - For pending states
- `aria-live` attribute value (already done)

### Pattern 3: Complex Validation Rules

**Task:** Warn if aria-live="assertive" without proper role

**Steps:**
```python
elif aria_live_value == "assertive":
    # Check if role is "alert" (most appropriate for assertive)
    role_match = re.search(r'role\s*=\s*["\']alert["\']', element_content, re.IGNORECASE)
    if not role_match:
        # This is a MINOR issue (assertive can work without alert role, but it's better practice)
        self.fact_sheet.possible_findings.append(Finding(
            criterion_id="4.1.3",
            criterion_name="Status Messages",
            wcag_level="AAA",
            issue=f"aria-live='assertive' should use role='alert' for urgency clarity.",
            severity=Severity.MINOR,
            confidence_tier=ConfidenceTier.POSSIBLE,
            # ... etc
        ))
```

## Testing Enhancements

### Adding Test Cases

**Location:** `tests/fixtures/html/live_regions_test.html`

```html
<!-- NEW TEST CASE: Missing role attribute -->
<div class="test bad">
    <h2>✗ Bad: Missing role attribute</h2>
    <div id="status-no-role" aria-live="polite" aria-atomic="true">
        Status message without role attribute.
    </div>
</div>

<!-- NEW TEST CASE: Assertive without alert role -->
<div class="test bad">
    <h2>⚠ Warning: Assertive without alert role</h2>
    <div id="alert-no-role" aria-live="assertive" aria-atomic="true">
        Urgent message without role="alert".
    </div>
</div>
```

### Updating Test Script

**Location:** `test_4_1_3.py`

```python
def test_4_1_3_live_regions():
    # ... existing code ...
    
    # Add new expected counts
    expected_confirmed = 3
    expected_possible = 3  # Now includes missing-role cases
    
    # Add debug output for new issues
    print(f"\n📌 Missing Role Issues: {len(missing_role)}")
    for issue in missing_role:
        print(f"  - {issue['element_id']}")
```

## Common Pitfalls

### 1. Regex Greedy Matching
❌ **Wrong:**
```python
r'<([^>]+aria-live[^>]*)>'  # Matches up to LAST >
```

✅ **Right:**
```python
r'<([^>]+aria-live\s*=\s*["\']([^"\']+)["\'][^>]*)>'  # Specific pattern
```

### 2. Case Sensitivity
❌ **Wrong:**
```python
if aria_live_value == "Polite":  # HTML is case-insensitive, but ARIA values are not
```

✅ **Right:**
```python
if aria_live_value.lower() == "polite":  # Always normalize
```

### 3. Forgetting Comment Stripping
❌ **Wrong:**
```python
# Direct regex on self._html_text
for match in pattern.finditer(self._html_text):
    # May match comments!
```

✅ **Right:**
```python
html_without_comments = re.sub(r'<!--.*?-->', '', self._html_text, flags=re.DOTALL)
for match in pattern.finditer(html_without_comments):
    # Safe from comments
```

### 4. Reporting Too Many Issues
❌ **Wrong:**
```python
for issue in invalid_issues:  # Reports ALL issues
    self.fact_sheet.confirmed_findings.append(Finding(...))
```

✅ **Right:**
```python
for issue in invalid_issues[:3]:  # Limit to first 3
    self.fact_sheet.confirmed_findings.append(Finding(...))
```

## Code Style Guidelines

### Naming Conventions
```python
# Elements storage
invalid_issues = []           # Plural for lists
missing_atomic_issues = []    # Descriptive names

# Single items
issue = invalid_issues[0]     # Singular for items
element_id = "status-foo"     # Snake_case for variables
aria_live_value = "polite"    # Full descriptive names
```

### Comments
```python
# Good: Explains WHY
# Remove HTML comments to avoid false positives from aria-live in comments
html_without_comments = ...

# Bad: Explains WHAT (code already shows)
# Remove html comments
html_without_comments = ...
```

### Finding Fields
Always include these in Finding constructor:
```python
Finding(
    criterion_id="4.1.3",              # WCAG criterion
    criterion_name="Status Messages",  # Human readable
    wcag_level="AAA",                  # A, AA, or AAA
    issue="...",                       # User-facing problem statement
    evidence="...",                    # Technical evidence found
    severity=Severity.SERIOUS,         # How bad?
    why_it_matters="...",              # Why should user care?
    remediation_steps=[...],           # How to fix (list of strings)
    confidence_tier=ConfidenceTier.CONFIRMED,  # How confident?
    confidence_label=CONFIDENCE_LABEL[EvidenceSource.DOM_DIRECT],
    confidence_rationale="...",        # Why that confidence?
    evidence_source=EvidenceSource.DOM_DIRECT,  # Where found?
    location="...",                    # Where in document?
    remediation_id="html_4_1_3_...",   # Unique fix identifier
)
```

## Integration Checklist

Before submitting enhancements:

- [ ] New validation logic added to method
- [ ] Test fixture updated with new test cases
- [ ] Test script updated with new expected counts
- [ ] All tests passing
- [ ] No regressions in other rules
- [ ] Documentation updated (docstring + external docs)
- [ ] Code follows existing style guidelines
- [ ] Regex patterns properly escape special characters
- [ ] Finding objects have all required fields
- [ ] Results are limited to prevent noise ([:2], [:3], etc.)

## Useful Regex Patterns

```python
# Extract aria-* attribute values
r'aria-(\w+)\s*=\s*["\']([^"\']+)["\']'

# Extract id attribute
r'id\s*=\s*["\']([^"\']+)["\']'

# Extract role attribute (with multiple values)
r'role\s*=\s*["\']([^"\']+)["\']'

# Match specific attribute value
r'aria-live\s*=\s*["\'](?:polite|assertive|off)["\']'

# Remove HTML comments
r'<!--.*?-->'
# Use with: re.sub(pattern, '', text, flags=re.DOTALL)

# Find all ARIA attributes
r'aria-\w+\s*=\s*["\'][^"\']*["\']'
```

## References

- [ARIA Live Region Spec](https://www.w3.org/WAI/ARIA/apg/patterns/liveregion/)
- [Python regex documentation](https://docs.python.org/3/library/re.html)
- Existing rule implementations in `html_analyzer.py`
- Finding model in `models.py`

## Getting Help

If extending this rule, refer to:
1. Similar rules in `html_analyzer.py` (e.g., `_rule_2_4_4_generic_link_text`)
2. The Finding dataclass definition in `models.py`
3. This developer guide
4. WCAG_4_1_3_IMPLEMENTATION.md for technical details
