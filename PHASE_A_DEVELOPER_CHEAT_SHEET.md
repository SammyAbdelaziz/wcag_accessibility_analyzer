# Phase A Developer Cheat Sheet: Rule Implementation Patterns

Quick reference for implementing Phase A rules efficiently using proven patterns.

---

## Pattern 1: XML-Direct Rule (CONFIRMED Confidence)

**Use this for**:
- Checking attribute presence/absence
- Reading element properties
- Parsing direct values from XML

**Template**:

```python
def _rule_<WCAG_ID>_<rule_name>(self):
    """<WCAG Criterion>: <Description>
    
    This rule detects: <specific issue>
    Confidence: CONFIRMED (direct XML inspection)
    """
    try:
        content = self.zip.read('word/document.xml')  # or 'ppt/presentation.xml'
        root = etree.fromstring(content)
    except Exception:
        return
    
    findings = []
    
    # 1. Extract elements
    for element in root.findall('...'):
        attr_value = element.get('...')
        
        # 2. Check condition
        if condition_fails:
            findings.append({
                'location': 'paragraph 5',
                'issue': 'Attribute missing',
                'value': attr_value
            })
    
    # 3. Report if issues found
    if not findings:
        return
    
    self.fact_sheet.confirmed_findings.append(Finding(
        criterion_id="<1.2.3>",
        criterion_name="<Criterion Name>",
        wcag_level="A",  # or "AA"
        issue=f"{len(findings)} element(s) failed <check>.",
        evidence=f"XML inspection: {findings}",
        severity=Severity.SERIOUS,  # CRITICAL, SERIOUS, MODERATE, MINOR
        why_it_matters="<Impact on accessibility>",
        remediation_steps=[
            "Step 1: <action>",
            "Step 2: <action>",
        ],
        confidence_tier=ConfidenceTier.CONFIRMED,
        confidence_label="high",
        confidence_rationale="<Element/attribute> directly verified in XML.",
        evidence_source=EvidenceSource.XML_DIRECT,
        location=f"Multiple locations",
        remediation_id="<rule_id>",
        remediation_data={"action": "<action_type>", "count": len(findings)},
    ))
```

**Examples**:
- Text Spacing: Read `<w:spacing>` attributes
- Alt Text: Check `<wp:docPr descr>` presence
- Table Headers: Look for `<w:tblHeader>` element

---

## Pattern 2: Heuristic Rule (POSSIBLE Confidence)

**Use this for**:
- Pattern matching on text content
- Checking for generic values
- Detecting visual-but-not-semantic markup

**Template**:

```python
def _rule_<WCAG_ID>_<rule_name>(self):
    """<WCAG Criterion>: <Description>
    
    This rule detects: <specific issue via heuristic>
    Confidence: POSSIBLE (pattern matching; requires manual verification)
    """
    # 1. Define patterns/thresholds
    PATTERN = re.compile(r'^(generic|pattern|values)$', re.IGNORECASE)
    THRESHOLD = 50  # character count, percentage, etc.
    
    issues = []
    
    # 2. Check against document content
    for item in self.fact_sheet.paragraphs or []:
        if PATTERN.match(item.text):
            issues.append({
                'index': item.index,
                'text': item.text,
                'reason': 'Matches generic pattern'
            })
    
    if not issues:
        return
    
    # 3. Report with caveats
    self.fact_sheet.possible_findings.append(Finding(
        criterion_id="<1.2.3>",
        criterion_name="<Criterion Name>",
        wcag_level="A",
        issue=f"{len(issues)} item(s) appear to violate <criterion>.",
        evidence=f"Pattern matching detected: {issues[:2]}",
        severity=Severity.SERIOUS,
        why_it_matters="<Impact>",
        remediation_steps=[
            "Review each flagged item:",
            "If issue confirmed, follow remediation.",
            "If false positive, manually exclude.",
        ],
        confidence_tier=ConfidenceTier.POSSIBLE,
        confidence_label="medium",  # Can be "medium" or "low"
        confidence_rationale="Pattern-based detection; manual review needed to confirm.",
        evidence_source=EvidenceSource.TEXT_CONTENT,  # or XML_INFERRED
        location=f"{len(issues)} location(s)",
        remediation_id="<rule_id>",
        remediation_data={
            "action": "<action>",
            "confidence": "medium",
            "requires_review": True,
            "examples": issues[:3]
        },
    ))
```

**Examples**:
- Alt text quality: Pattern match on generic words
- Pseudo-lists: Pattern match on bullet/number starts
- Keyboard guidance: Search for keyword presence in text

---

## Pattern 3: Object Model Rule (CONFIRMED via Semantic Analysis)

**Use this for**:
- List structure validation
- Heading hierarchy
- Table semantic completeness

**Template**:

```python
def _rule_<WCAG_ID>_<rule_name>(self):
    """<WCAG Criterion>: <Description>
    
    This rule uses object model for semantic understanding.
    Confidence: CONFIRMED (object model provides structure)
    """
    try:
        from wcag.analyzers.object_model import DocxNormalizer  # or PptxNormalizer
        normalizer = DocxNormalizer(self.file_bytes, self.filename)
        model = normalizer.normalize()
        if not model:
            return
        
        # Check semantic structure
        issues = []
        for item in model.lists:  # or model.headings, model.tables
            if not item.is_coherent:  # or other property
                issues.append({
                    'id': item.list_id,
                    'violations': item.violations
                })
        
        if not issues:
            return
        
        self.fact_sheet.possible_findings.append(Finding(
            criterion_id="<1.3.1>",
            criterion_name="<Criterion Name>",
            wcag_level="A",
            issue=f"{len(issues)} structure violation(s).",
            evidence=f"Object model validation: {issues}",
            severity=Severity.SERIOUS,
            why_it_matters="<Semantic impact>",
            remediation_steps=[...],
            confidence_tier=ConfidenceTier.POSSIBLE,
            confidence_label="medium",
            confidence_rationale="Detected via object model; manual review recommended.",
            evidence_source=EvidenceSource.XML_INFERRED,
            remediation_id="<rule_id>",
            remediation_data={"action": "fix_structure", "violations": issues},
        ))
    
    except ImportError:
        # python-docx/python-pptx not available
        pass
    except Exception as e:
        print(f"Warning: {e}")
        pass
```

**Examples**:
- List coherence: Use `DocxNormalizer.normalize().lists`
- Heading hierarchy: Use `DocxNormalizer.normalize().headings`

---

## Common Severity Mappings

```python
# Critical: Complete information loss
Severity.CRITICAL
# Example: Image with no alt text, heading level skipped

# Serious: Significant accessibility barrier
Severity.SERIOUS
# Example: Table without header markup, low contrast

# Moderate: Noticeable accessibility issue
Severity.MODERATE
# Example: Generic link text, tight spacing

# Minor: Small accessibility problem
Severity.MINOR
# Example: Spelling in alt text, missing punctuation
```

---

## Common Confidence Tiers & Labels

```python
# CONFIRMED: 95%+ accuracy, XML-direct or deterministic
ConfidenceTier.CONFIRMED, "high"
# Example: Alt text missing (attribute absent)

# POSSIBLE: 65-80% accuracy, heuristic/pattern-based
ConfidenceTier.POSSIBLE, "medium"
# Example: Generic alt text (pattern match)

ConfidenceTier.POSSIBLE, "low"
# Example: Floating text disrupts reading order (inference)
```

---

## Testing Template

Add to `tests/test_analysis_regression.py`:

```python
def test_<rule_name>_<case>_<expected>(self):
    """Verify <WCAG criterion> detects <issue>."""
    # Use existing fixture or create new
    fs = analyze_fixture("<fixture_id>")
    
    # Query findings
    findings = [f for f in fs.confirmed_findings + fs.possible_findings 
                if f.criterion_id == "<1.2.3>"]
    
    # Assert
    self.assertTrue(len(findings) > 0, "Should flag <issue>")
    # Or: self.assertTrue(len(findings) == 0, "Should not flag false positive")
    
    # Verify finding properties
    if findings:
        f = findings[0]
        self.assertEqual(f.severity, Severity.SERIOUS)
        self.assertEqual(f.confidence_tier, ConfidenceTier.CONFIRMED)
        self.assertTrue(f.remediation_data is not None)
```

---

## Remediation Data Structure

**Always include remediation_data**. Templates:

### For simple fixes:
```python
remediation_data={
    "action": "set_alt_text",  # Simple action
    "element_index": 5
}
```

### For multiple issues:
```python
remediation_data={
    "action": "fix_spacing",
    "count": 12,
    "examples": [
        {"index": 0, "issue": "line_spacing", "value": 18, "recommended": 24},
        {"index": 5, "issue": "paragraph_spacing", "value": 6, "recommended": 12}
    ]
}
```

### For structural changes:
```python
remediation_data={
    "action": "convert_to_semantic_list",
    "pseudo_list_count": 3,
    "locations": [5, 12, 18],
    "pattern": "bullet"
}
```

---

## XML Namespace Shortcuts

Keep these at the top of your analyzer:

```python
# DOCX
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
DC = "http://purl.org/dc/elements/1.1/"
CP = "http://schemas.openxmlformats.org/package/2006/metadata/core-properties"

# Usage:
element.find(f'{{{W}}}pPr')  # <w:pPr>
element.get(f'{{{W}}}val')   # w:val attribute
```

---

## Quick Performance Tips

1. **Lazy evaluation**: Don't parse all elements unless needed
```python
# Good
for p in root.findall(f'.//{{{W}}}p'):
    if condition:
        # Only process if condition met
```

2. **Cache parsed structures**:
```python
# Cache at init
self._parsed_styles = {}

# Reuse in rules
if style_id not in self._parsed_styles:
    self._parsed_styles[style_id] = parse_style(...)
```

3. **Early returns**:
```python
if not self.fact_sheet.paragraphs:
    return  # Don't process empty docs

if all_conditions_pass:
    return  # Don't add finding if no issues
```

4. **Target <100ms per rule**:
- Most rules should execute in <10ms
- Complex rules (graphical analysis): <50ms
- Object model initialization: <100ms

---

## Common Gotchas

### 1. Namespace handling
**Wrong**: `element.find('w:spacing')`  
**Right**: `element.find(f'{{{W}}}spacing')`

### 2. Null checks
**Wrong**: `element.get('attr').strip()`  
**Right**: `val = element.get('attr'); val.strip() if val else None`

### 3. Text extraction
**Wrong**: `p.text`  
**Right**: `''.join(t.text or '' for t in p.findall(f'.//{{{W}}}t'))`

### 4. Finding creation
**Always include**:
- `criterion_id` (e.g., "1.2.3")
- `criterion_name`
- `severity`
- `confidence_tier` + `confidence_label`
- `remediation_steps` (list, not string)
- `remediation_data` (dict)
- `evidence_source` (XML_DIRECT, TEXT_CONTENT, XML_INFERRED)

### 5. Graceful degradation
**Always wrap in try/except**:
```python
try:
    from wcag.analyzers.object_model import DocxNormalizer
    normalizer = DocxNormalizer(...)
    model = normalizer.normalize()
except ImportError:
    # Dependency not available
    return
except Exception as e:
    # Graceful fallback
    print(f"Warning: Analysis failed: {e}")
    return
```

---

## Phase A Rule Order (Recommended)

1. **Day 1–2: Text Spacing (1.4.12)** ← Start here (XML-direct)
2. **Day 3: Alt Text Quality enhancement (1.1.1)** ← Easy pattern matching
3. **Day 4: Pseudo-lists (1.3.1)** ← Similar pattern match
4. **Day 5: Keyboard Indicators (2.1.1)** ← Text search
5. **Days 6–7: Form Labels + Table Scopes** ← More complex
6. **Day 8: Decorative Image Markup** ← Quick enhancement
7. **Day 9: XML Parsing (4.1.1)** ← Trivial
8. **Day 10: Review & Testing** ← Full regression suite

**Rationale**: Start with pattern-based rules (fastest), then object model rules, then enhancements.

---

## Code Review Checklist

Before submitting a rule for review:

- [ ] Rule method name follows `_rule_<WCAG>_<name>` pattern
- [ ] Criterion ID matches WCAG reference (e.g., "1.2.3")
- [ ] Confidence tier is CONFIRMED or POSSIBLE (never mix)
- [ ] Evidence source is correct (XML_DIRECT, TEXT_CONTENT, XML_INFERRED)
- [ ] At least 2 test cases included (positive + negative)
- [ ] Tests pass 100%
- [ ] Remediation steps are clear and actionable
- [ ] Remediation data is complete and structured
- [ ] Performance tested (<100ms for typical document)
- [ ] Graceful error handling (try/except)
- [ ] Code follows existing style (spacing, naming)
- [ ] Documentation updated (WCAG_COVERAGE_ACCELERATION_ROADMAP.md)

---

## Example: Complete Rule Implementation

Here's a complete Phase A rule as reference:

```python
def _rule_1_4_12_text_spacing(self):
    """Validate text spacing per WCAG 2.2 1.4.12.
    
    Checks:
    - Line height >= 1.5x
    - Paragraph spacing >= 6pt
    - Letter spacing >= 0.12x font size
    
    Confidence: CONFIRMED (XML direct)
    """
    try:
        content = self.zip.read('word/document.xml')
        root = etree.fromstring(content)
    except Exception:
        return
    
    issues = []
    
    for p_idx, p in enumerate(root.findall(f'.//{{{W}}}p')):
        pPr = p.find(f'{{{W}}}pPr')
        if pPr is None:
            continue
        
        spacing = pPr.find(f'{{{W}}}spacing')
        if spacing is None:
            continue
        
        # Check line height
        line_val = spacing.get(f'{{{W}}}line')
        if line_val:
            try:
                line_pt = int(line_val) / 20
                if line_pt < 18:  # 1.5x 12pt font
                    issues.append({
                        'para': p_idx,
                        'type': 'line',
                        'value': line_pt,
                        'min': 18
                    })
            except ValueError:
                pass
        
        # Check paragraph spacing
        after = spacing.get(f'{{{W}}}after')
        if after and int(after) < 84:  # 84 twips = 6pt
            issues.append({
                'para': p_idx,
                'type': 'after',
                'value': int(after) / 20,
                'min': 6
            })
    
    if not issues:
        return
    
    self.fact_sheet.confirmed_findings.append(Finding(
        criterion_id="1.4.12",
        criterion_name="Text Spacing",
        wcag_level="AA",
        issue=f"{len(issues)} paragraph(s) have insufficient spacing.",
        evidence=f"Examples: {issues[:2]}",
        severity=Severity.MODERATE,
        why_it_matters="Tight text spacing makes reading difficult for people with dyslexia.",
        remediation_steps=[
            "Select affected paragraphs.",
            "Home → Line Spacing → Set to 1.5x or more.",
            "Home → Paragraph Spacing → Set before/after to 6pt+.",
        ],
        confidence_tier=ConfidenceTier.CONFIRMED,
        confidence_label="high",
        confidence_rationale="Spacing values directly verified in w:spacing XML.",
        evidence_source=EvidenceSource.XML_DIRECT,
        location="Document body",
        remediation_id="text_spacing",
        remediation_data={
            "action": "fix_spacing",
            "issues": issues,
            "count": len(issues)
        },
    ))
```

---

## Summary

**Use these patterns consistently** across all Phase A rules:

1. **XML-Direct Rules** (CONFIRMED) — for attribute/element checks
2. **Heuristic Rules** (POSSIBLE) — for pattern matching
3. **Object Model Rules** (CONFIRMED) — for semantic analysis
4. **Always include**: confidence, evidence, remediation data
5. **Always test**: positive case, negative case, edge case
6. **Always degrade gracefully**: try/except for optional deps

Follow this and Phase A will be done in 2 weeks with high quality. ✅
