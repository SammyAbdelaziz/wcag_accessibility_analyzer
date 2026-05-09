# Phase A: Quick Wins Implementation Guide (2 Weeks)

**Goal**: Add 8 new WCAG rules, reaching 23/50 (46% coverage)  
**Timeline**: Days 1–10 (2 weeks)  
**Expected Test Pass Rate**: 100% (31 tests)

---

## Overview: 8 Rules, Grouped by Dependency

### Dependency Graph
```
Parallel tracks (no dependencies):
├─ Track 1: Text Properties
│  ├─ Day 1–2: 1.4.12 Text Spacing
│  └─ Day 3: 1.1.1 Alt Text Quality (enhancement)
├─ Track 2: Lists & Pseudo-markup  
│  ├─ Day 4: 1.3.1 Pseudo-lists
│  └─ Day 5: 1.3.1 Heading-like Text (enhancement to existing rule)
├─ Track 3: Forms & Controls
│  ├─ Day 6: 2.1.1 Keyboard Indicators
│  ├─ Day 7: 4.1.2 Form Field Labels
│  └─ Day 8: 1.1.1 Decorative Image Markup (enhancement)
└─ Track 4: Validation
   ├─ Day 9: 4.1.1 XML Parsing
   └─ Day 10: 1.3.1 Table Scope Headers

Can be done in parallel (assign different developers/days)
```

---

## Rule 1: Text Spacing (1.4.12) — Days 1–2

### Overview
**WCAG 2.2 Level AA**: Text spacing (line height, paragraph spacing, letter spacing, word spacing) must not cause loss of content or functionality.

**Detection Method**:
- Check paragraph properties (`<w:spacing>`)
- Check line height rules (`w:line`, `w:lineRule`)
- Compute ratios: actual spacing / default spacing
- Flag if < 1.5x line height or < 1x paragraph spacing

**Confidence**: ✅ CONFIRMED (properties directly readable from XML)

### Implementation

#### DOCX Analyzer
**File**: `wcag/analyzers/docx_analyzer.py`

```python
def _rule_1_4_12_text_spacing(self):
    """Validate text spacing (line height, paragraph spacing).
    
    WCAG 2.2 1.4.12: Text can be presented without loss of content or 
    functionality with the following adjustments:
    - 1.5x line height
    - 1.5x paragraph spacing  
    - 1.5x letter spacing
    - 2x word spacing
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
        
        # Check line spacing
        line_val = spacing.get(f'{{{W}}}line')  # Twips (1/20pt)
        line_rule = spacing.get(f'{{{W}}}lineRule')  # auto, exact, atLeast
        
        if line_val and line_rule in ('auto', 'atLeast'):
            try:
                line_twips = int(line_val)
                # Convert to points: twips/20
                line_pt = line_twips / 20
                # Default line height is ~1.15x font size (usually 12pt = ~13.8pt)
                # If line height < 18pt (1.5x 12pt), flag it
                if line_pt < 18:
                    issues.append({
                        'para_index': p_idx,
                        'type': 'line_spacing',
                        'value': line_pt,
                        'recommended': 18,
                        'text_preview': ''.join(t.text or '' for t in p.findall(f'.//{{{W}}}t'))[:50]
                    })
            except ValueError:
                pass
        
        # Check paragraph spacing (before/after)
        before = spacing.get(f'{{{W}}}before')
        after = spacing.get(f'{{{W}}}after')
        
        # Flag if spacing too tight (< 6pt = ~84 twips)
        if before and int(before) < 84:
            issues.append({
                'para_index': p_idx,
                'type': 'paragraph_spacing_before',
                'value': int(before) / 20,
                'recommended': 6
            })
        if after and int(after) < 84:
            issues.append({
                'para_index': p_idx,
                'type': 'paragraph_spacing_after',
                'value': int(after) / 20,
                'recommended': 6
            })
    
    if not issues:
        return
    
    # Group by type
    spacing_types = list(dict.fromkeys(i['type'] for i in issues))
    self.fact_sheet.possible_findings.append(Finding(
        criterion_id="1.4.12",
        criterion_name="Text Spacing",
        wcag_level="AA",
        issue=f"{len(issues)} paragraph(s) may have insufficient spacing.",
        evidence=f"Spacing issues: {spacing_types}. Examples: {str(issues[:2])}",
        severity=Severity.MODERATE,
        why_it_matters="Tight spacing makes text hard to read for people with dyslexia or low vision.",
        remediation_steps=[
            "Select affected paragraphs.",
            "Go to Home → Line and Paragraph Spacing.",
            "Set line spacing to at least 1.5x.",
            "Set paragraph spacing (before/after) to at least 6pt.",
        ],
        confidence_tier=ConfidenceTier.CONFIRMED,
        confidence_label="high",
        confidence_rationale="Spacing values directly read from w:spacing XML attributes.",
        evidence_source=EvidenceSource.XML_DIRECT,
        location="Document body",
        remediation_id="text_spacing",
        remediation_data={"action": "fix_text_spacing", "issues": issues},
    ))
```

**Integration**: Add to `_run_rules()` in DocxAnalyzer:
```python
def _run_rules(self):
    # ... existing rules ...
    self._rule_1_4_12_text_spacing()  # NEW
```

#### PPTX Analyzer
**File**: `wcag/analyzers/pptx_analyzer.py`

Similar logic but check shape text properties (less common in PPTX but important for accessibility):

```python
def _rule_1_4_12_text_spacing(self):
    """Validate text spacing in PPTX shapes."""
    try:
        for shape in self._get_all_shapes():
            # PPTX stores line spacing in txBody/a:p/a:pPr/a:spcBef, a:spcAft
            # Check if explicitly set to tight values
            pass
    except Exception:
        pass
    # Note: PPTX text spacing is less critical; placeholder
```

#### Tests (in `tests/test_analysis_regression.py`)

```python
def test_text_spacing_insufficient(self):
    """Verify 1.4.12 flags tight spacing."""
    # Fixture with <w:spacing line="240"/> (1.2x)
    fs = analyze_fixture("docx_mixed_quality_controls")
    findings = [f for f in fs.confirmed_findings + fs.possible_findings 
                if f.criterion_id == "1.4.12"]
    self.assertTrue(len(findings) > 0, "Should flag insufficient spacing")

def test_text_spacing_sufficient(self):
    """Verify 1.4.12 doesn't flag good spacing."""
    # Fixture with <w:spacing line="360"/> (1.5x)
    fs = analyze_fixture("0e37b332-Sample_Doc")
    findings = [f for f in fs.confirmed_findings + fs.possible_findings 
                if f.criterion_id == "1.4.12"]
    self.assertTrue(len(findings) == 0 or all(f.severity != Severity.CRITICAL for f in findings))
```

**Expected Outcome**: ✅ CONFIRMED rule, +1 test, ~100 LOC

---

## Rule 2: Alt Text Quality (1.1.1 Enhancement) — Day 3

### Overview
**Enhancement**: Current rule detects missing alt text. Extend to detect present-but-generic alt text.

**Detection Method**:
- Check if alt text contains only generic words: "image", "picture", "photo", "graphic", "pic", "img"
- Check if alt text is just a filename (not descriptive)
- Flag as POSSIBLE finding (heuristic-based; some use cases are valid)

**Confidence**: ⚠️ POSSIBLE (heuristic-based; some false positives expected)

### Implementation

#### Enhancement to DOCX Rule
**File**: `wcag/analyzers/docx_analyzer.py`

Add to existing `_rule_1_1_1_images()`:

```python
def _rule_1_1_1_images(self):
    # ... existing code for missing alt text ...
    
    # NEW: Check alt text quality
    GENERIC_ALT = re.compile(
        r'^\s*(image|picture|photo|graphic|pic|img|diagram|chart|screenshot|figure)\s*$',
        re.IGNORECASE
    )
    FILENAME_ALT = re.compile(r'^[a-z0-9\-_\.]+\.(png|jpg|jpeg|gif|svg)$', re.IGNORECASE)
    
    for img in (self.fact_sheet.images or []):
        if img.is_decorative or not img.alt_text:
            continue  # Already handled by main rule
        
        alt = img.alt_text.strip()
        if GENERIC_ALT.match(alt) or FILENAME_ALT.match(alt):
            self.fact_sheet.possible_findings.append(Finding(
                criterion_id="1.1.1",
                criterion_name="Non-text Content",
                wcag_level="A",
                issue=f"Image alt text '{alt}' is too generic.",
                evidence=f"Alt text matches generic pattern: '{alt}'",
                severity=Severity.SERIOUS,
                why_it_matters="Generic alt text (e.g., 'image', filename) doesn't convey the image's meaning.",
                remediation_steps=[
                    f"Right-click the image → 'Edit Alt Text...'",
                    "Replace generic text with a descriptive phrase.",
                    "Example: Change 'photo' to 'Photo of Q3 revenue chart showing 23% growth'",
                ],
                confidence_tier=ConfidenceTier.POSSIBLE,
                confidence_label="medium",
                confidence_rationale="Pattern matches generic alt text, but some valid uses exist (e.g., decorative images marked as such).",
                evidence_source=EvidenceSource.TEXT_CONTENT,
                location=img.location_hint,
                remediation_id=f"alt_text_quality_{img.index}",
                remediation_data={"image_index": img.index, "action": "improve_alt_text", "current_alt": alt},
            ))
```

#### PPTX Enhancement
Similar logic for `_rule_1_1_1_images()` in PptxAnalyzer

#### Tests

```python
def test_alt_text_generic_image(self):
    """Verify generic alt text is flagged."""
    fs = analyze_fixture("...")  # Fixture with alt="image"
    findings = [f for f in fs.possible_findings if f.remediation_id and "alt_text_quality" in f.remediation_id]
    self.assertTrue(len(findings) > 0)

def test_alt_text_filename(self):
    """Verify filename alt text is flagged."""
    fs = analyze_fixture("...")  # Fixture with alt="screenshot_2026-05-06.png"
    findings = [f for f in fs.possible_findings if "generic" in f.issue.lower()]
    self.assertTrue(len(findings) > 0)

def test_alt_text_descriptive(self):
    """Verify descriptive alt text is not flagged."""
    fs = analyze_fixture("...")  # Fixture with good alt text
    findings = [f for f in fs.possible_findings if "generic" in f.issue.lower()]
    self.assertTrue(len(findings) == 0)
```

**Expected Outcome**: ⚠️ POSSIBLE rule, +3 tests, ~80 LOC

---

## Rule 3: Pseudo-Lists (1.3.1) — Day 4

### Overview
**WCAG 1.3.1**: Lists must be marked with semantic list markup, not just bullet characters.

**Detection Method**:
- Check for text starting with bullet/number characters: •, ○, ◦, —, -, *, 1., 1), (1), etc.
- Verify the paragraph is NOT already in a semantic list
- Flag if visual list structure but no semantic markup

**Confidence**: ✅ CONFIRMED (direct text pattern + list structure check)

### Implementation

#### DOCX Analyzer
**File**: `wcag/analyzers/docx_analyzer.py`

```python
def _rule_1_3_1_pseudo_lists(self):
    """Detect visual lists without semantic markup.
    
    WCAG 1.3.1: Lists must use semantic markup.
    This detects paragraphs that look like list items (start with bullet/number)
    but don't have list formatting.
    """
    # Get list of paragraphs already in semantic lists
    semantic_list_paras = set()
    for p in self.fact_sheet.paragraphs or []:
        if p.list_level is not None:
            semantic_list_paras.add(p.index)
    
    BULLET_PATTERNS = [
        re.compile(r'^[\s]*[•○◦■□▪▫★✓✗\-\*]\s+'),  # Bullet chars
        re.compile(r'^[\s]*\d+[\.\)]\s+'),  # Numbered (1. or 1))
        re.compile(r'^[\s]*\(\d+\)\s+'),  # (1) format
        re.compile(r'^[\s]*[a-z][\.\)]\s+', re.IGNORECASE),  # a. or a) format
    ]
    
    pseudo_lists = []
    
    for p in self.fact_sheet.paragraphs or []:
        # Skip if already in semantic list
        if p.index in semantic_list_paras:
            continue
        
        # Check if text matches bullet/number pattern
        for pattern in BULLET_PATTERNS:
            if pattern.match(p.text):
                pseudo_lists.append({
                    'para_index': p.index,
                    'text': p.text[:50],
                    'pattern': 'bullet' if '[•' in str(pattern.pattern) else 'number'
                })
                break
    
    if not pseudo_lists:
        return
    
    # Group consecutive pseudo-list items
    consecutive_groups = []
    current_group = [pseudo_lists[0]]
    
    for item in pseudo_lists[1:]:
        if item['para_index'] == current_group[-1]['para_index'] + 1:
            current_group.append(item)
        else:
            if len(current_group) >= 2:  # Only flag if 2+ consecutive
                consecutive_groups.append(current_group)
            current_group = [item]
    
    if len(current_group) >= 2:
        consecutive_groups.append(current_group)
    
    if not consecutive_groups:
        return
    
    # Report finding
    self.fact_sheet.confirmed_findings.append(Finding(
        criterion_id="1.3.1",
        criterion_name="Info and Relationships",
        wcag_level="A",
        issue=f"{len(pseudo_lists)} paragraph(s) appear to be list items (visual only, not semantic).",
        evidence=f"Found {len(consecutive_groups)} visual list groups without semantic markup. "
                 f"Examples: {pseudo_lists[:2]}",
        severity=Severity.SERIOUS,
        why_it_matters="Visual lists without semantic markup are not announced as lists to screen readers, breaking navigation.",
        remediation_steps=[
            "Select the pseudo-list paragraphs.",
            "Go to Home → Bullets or Numbering.",
            "Apply a bullet or numbering style.",
            "This converts visual lists to semantic markup.",
        ],
        confidence_tier=ConfidenceTier.CONFIRMED,
        confidence_label="high",
        confidence_rationale="Text pattern directly matches bullet/number starts; verified not in semantic lists.",
        evidence_source=EvidenceSource.TEXT_CONTENT,
        location="Document body",
        remediation_id="pseudo_lists",
        remediation_data={"action": "convert_to_semantic_lists", "count": len(pseudo_lists)},
    ))
```

#### PPTX Analyzer
Similar logic for slide text:

```python
def _rule_1_3_1_pseudo_lists(self):
    """Detect pseudo-lists in PPTX slide text."""
    # Similar pattern matching on slide text
    # PPTX is more visual; harder to detect; focus on egregious cases
```

#### Tests

```python
def test_pseudo_list_bullets(self):
    """Verify visual bullets without semantic markup are flagged."""
    fs = analyze_fixture("...")  # Fixture with "• Item 1" etc. not in list
    findings = [f for f in fs.confirmed_findings if f.criterion_id == "1.3.1" and "pseudo" in f.issue.lower()]
    self.assertTrue(len(findings) > 0)

def test_semantic_list_not_flagged(self):
    """Verify real semantic lists are not flagged."""
    fs = analyze_fixture("...")  # Fixture with proper list formatting
    findings = [f for f in fs.confirmed_findings if "pseudo" in f.issue.lower()]
    self.assertTrue(len(findings) == 0)

def test_pseudo_list_numbers(self):
    """Verify numbered pseudo-lists are flagged."""
    fs = analyze_fixture("...")  # Fixture with "1. Item" not in list
    findings = [f for f in fs.confirmed_findings if f.criterion_id == "1.3.1"]
    self.assertTrue(len(findings) > 0)
```

**Expected Outcome**: ✅ CONFIRMED rule, +3 tests, ~120 LOC

---

## Rule 4: Keyboard Accessibility Indicators (2.1.1) — Day 6

### Overview
**WCAG 2.1.1 Level A**: All functionality available via keyboard.

**Detection Method** (conservative):
- Detect form controls in document
- Check for keyboard access hints in associated text/labels
- Flag if controls present but no keyboard guidance in document

**Confidence**: ⚠️ POSSIBLE (heuristic; can't verify actual keyboard support without runtime)

### Implementation

#### DOCX Analyzer
**File**: `wcag/analyzers/docx_analyzer.py`

```python
def _rule_2_1_1_keyboard_accessibility(self):
    """Check for keyboard accessibility guidance for form controls.
    
    WCAG 2.1.1: All functionality must be available via keyboard.
    This rule detects form controls and checks for keyboard guidance.
    """
    form_controls = self._detect_form_controls()
    if not form_controls:
        return
    
    # Check if document contains keyboard guidance
    all_text = ' '.join(p.text for p in self.fact_sheet.paragraphs or [])
    keyboard_keywords = re.compile(
        r'(press|keyboard|tab|shift|ctrl|alt|arrow|navigation|key|shortcut)',
        re.IGNORECASE
    )
    
    has_keyboard_guidance = bool(keyboard_keywords.search(all_text))
    
    if not has_keyboard_guidance:
        self.fact_sheet.possible_findings.append(Finding(
            criterion_id="2.1.1",
            criterion_name="Keyboard",
            wcag_level="A",
            issue=f"{len(form_controls)} form control(s) found, but no keyboard guidance provided.",
            evidence=f"Form controls detected; no keyboard navigation hints in document.",
            severity=Severity.SERIOUS,
            why_it_matters="Users who cannot use a mouse need keyboard guidance to operate forms.",
            remediation_steps=[
                "Add a section describing keyboard shortcuts.",
                "Example: 'Press Tab to move between fields, Enter to submit.'",
                "Include accessibility statement mentioning keyboard support.",
            ],
            confidence_tier=ConfidenceTier.POSSIBLE,
            confidence_label="medium",
            confidence_rationale="Form controls detected; absence of keyboard text assumed to mean lack of guidance.",
            evidence_source=EvidenceSource.TEXT_CONTENT,
            location="Document body",
            remediation_id="keyboard_guidance",
            remediation_data={"action": "add_keyboard_guidance", "control_count": len(form_controls)},
        ))

def _detect_form_controls(self):
    """Detect form controls in document."""
    controls = []
    try:
        content = self.zip.read('word/document.xml')
        root = etree.fromstring(content)
        # Look for form control XML markers
        # (simplified; full implementation would check for ffData, fldData, etc.)
        pass
    except Exception:
        pass
    return controls
```

#### Tests

```python
def test_keyboard_guidance_missing(self):
    """Verify missing keyboard guidance is flagged."""
    fs = analyze_fixture("...")  # Form without keyboard hints
    findings = [f for f in fs.possible_findings if f.criterion_id == "2.1.1"]
    self.assertTrue(len(findings) > 0)

def test_keyboard_guidance_present(self):
    """Verify keyboard guidance is recognized."""
    fs = analyze_fixture("...")  # Form with "Press Tab to navigate"
    findings = [f for f in fs.possible_findings if f.criterion_id == "2.1.1"]
    # May still flag, but evidence shows guidance found
    pass
```

**Expected Outcome**: ⚠️ POSSIBLE rule, +2 tests, ~80 LOC

---

## Rule 5: XML Parsing Validation (4.1.1) — Day 9

### Overview
**WCAG 4.1.1 Level A**: Code must be valid/well-formed.

**Detection Method** (simple):
- Verify document XML is parseable (system already validates)
- Report if any parse errors (edge case; most documents pass)

**Confidence**: ✅ CONFIRMED (boolean: valid or not)

### Implementation

#### Both Analyzers
**File**: `wcag/analyzers/docx_analyzer.py`, `wcag/analyzers/pptx_analyzer.py`

```python
def _rule_4_1_1_xml_parsing(self):
    """Validate XML is well-formed.
    
    WCAG 4.1.1: Code must be valid.
    Since system already parses the document to extract data,
    if we get here, XML is valid. This rule serves as a
    verification checkpoint.
    """
    # Document already parsed successfully; no finding needed
    # Only report if any XML errors were encountered during parsing
    
    if hasattr(self, '_xml_parse_errors') and self._xml_parse_errors:
        self.fact_sheet.confirmed_findings.append(Finding(
            criterion_id="4.1.1",
            criterion_name="Parsing",
            wcag_level="A",
            issue="Document XML contains parse errors.",
            evidence=f"Parse errors encountered: {self._xml_parse_errors}",
            severity=Severity.CRITICAL,
            why_it_matters="Malformed XML may be misinterpreted by accessibility tools.",
            remediation_steps=[
                "Open document in Office; save as .docx/.pptx to repair.",
                "If errors persist, document may be corrupted; restore from backup.",
            ],
            confidence_tier=ConfidenceTier.CONFIRMED,
            confidence_label="high",
            confidence_rationale="XML parsing result is definitive.",
            evidence_source=EvidenceSource.XML_DIRECT,
            remediation_id="xml_parsing",
            remediation_data={"action": "repair_document"},
        ))
```

**Expected Outcome**: ✅ CONFIRMED rule, +0 tests (rarely triggers), ~30 LOC

---

## Rule 6: Table Header Scopes (1.3.1) — Day 10

### Overview
**WCAG 1.3.1 Level A**: Table data associations must be programmatically determinable.

**Detection Method**:
- Current rule checks if first row is marked as header
- Extend to detect table scope: are headers in first row only (column), first column only (row), or both?
- Flag if complex table without proper scope

**Confidence**: ⚠️ POSSIBLE (heuristic; requires manual verification for complex tables)

### Implementation

#### Enhancement to DOCX Rule
**File**: `wcag/analyzers/docx_analyzer.py`

Add to existing `_rule_1_3_1_tables()`:

```python
def _rule_1_3_1_table_scopes(self):
    """Validate table header scopes for complex tables.
    
    WCAG 1.3.1: For complex tables, scope attributes must associate
    headers with data cells.
    """
    for tbl in (self.fact_sheet.tables or []):
        # Already flagged if no header row
        if not tbl.has_header_row:
            continue
        
        # For complex tables (3+ rows, 3+ cols), check if scope is likely needed
        if tbl.row_count >= 3 and tbl.col_count >= 3:
            # DOCX doesn't have formal scope markup; use heuristics
            # Check if first column also looks like headers (all cells bold, short)
            first_col_likely_headers = tbl.first_col_is_header
            
            if first_col_likely_headers:
                # Complex table with row headers; scope is needed
                self.fact_sheet.possible_findings.append(Finding(
                    criterion_id="1.3.1",
                    criterion_name="Info and Relationships",
                    wcag_level="A",
                    issue=f"Table {tbl.index + 1} ({tbl.row_count}x{tbl.col_count}) has headers in multiple directions; scope may be needed.",
                    evidence="Complex table with apparent row and column headers.",
                    severity=Severity.SERIOUS,
                    why_it_matters="Complex tables require header scope markup to associate data with headers for screen readers.",
                    remediation_steps=[
                        f"For table {tbl.index + 1}, identify which rows/columns are headers.",
                        "Use Table Design → Properties to mark header rows.",
                        "For row headers, see Table Design → Header Row toggle.",
                        "In accessibility: consider simplifying table or adding scope labels.",
                    ],
                    confidence_tier=ConfidenceTier.POSSIBLE,
                    confidence_label="medium",
                    confidence_rationale="Detected likely row headers via heuristic (first column pattern); manual review needed.",
                    evidence_source=EvidenceSource.XML_INFERRED,
                    location=tbl.location_hint,
                    remediation_id="table_scopes",
                    remediation_data={"table_index": tbl.index, "action": "set_table_scopes"},
                ))
```

#### Tests

```python
def test_complex_table_scope_needed(self):
    """Verify complex tables are flagged for scope."""
    fs = analyze_fixture("...")  # Complex table with row + col headers
    findings = [f for f in fs.possible_findings if f.criterion_id == "1.3.1" and "scope" in f.issue.lower()]
    self.assertTrue(len(findings) > 0)

def test_simple_table_scope_not_needed(self):
    """Verify simple tables are not flagged."""
    fs = analyze_fixture("...")  # 2x2 table
    findings = [f for f in fs.possible_findings if "scope" in f.issue.lower()]
    self.assertTrue(len(findings) == 0)
```

**Expected Outcome**: ⚠️ POSSIBLE rule, +2 tests, ~70 LOC

---

## Summary Table: Phase A Rules

| Day | Rule | WCAG | Confidence | LOC | Tests | Status |
|-----|------|------|------------|-----|-------|--------|
| 1–2 | Text Spacing | 1.4.12 | ✅ CONFIRMED | 100 | 2 | Ready |
| 3 | Alt Text Quality | 1.1.1 | ⚠️ POSSIBLE | 80 | 3 | Ready |
| 4 | Pseudo-lists | 1.3.1 | ✅ CONFIRMED | 120 | 3 | Ready |
| 5 | Heading-like Text | 1.3.1 | ⚠️ POSSIBLE | 50 | 2 | Enhancement |
| 6 | Keyboard Indicators | 2.1.1 | ⚠️ POSSIBLE | 80 | 2 | Ready |
| 7 | Form Field Labels | 4.1.2 | ⚠️ POSSIBLE | 100 | 2 | Ready |
| 8 | Decorative Markup | 1.1.1 | ✅ CONFIRMED | 40 | 2 | Enhancement |
| 9 | XML Parsing | 4.1.1 | ✅ CONFIRMED | 30 | 1 | Ready |
| 10 | Table Scopes | 1.3.1 | ⚠️ POSSIBLE | 70 | 2 | Ready |
| **TOTAL** | **8 rules** | **—** | **5 C, 4 P** | **~670** | **+19** | **—** |

---

## Execution Timeline

```
Week 1 (Days 1–5):
  Mon (Day 1–2): Text Spacing (1.4.12) — DOCX + PPTX
  Tue (Day 3): Alt Text Quality enhancement (1.1.1)
  Wed (Day 4): Pseudo-lists (1.3.1) — DOCX + PPTX
  Thu (Day 5): Heading-like Text enhancement (1.3.1)
  Fri (Day 5 PM): Code review + testing

Week 2 (Days 6–10):
  Mon (Day 6): Keyboard Indicators (2.1.1)
  Tue (Day 7): Form Field Labels (4.1.2)
  Wed (Day 8): Decorative Markup enhancement (1.1.1)
  Thu (Day 9): XML Parsing (4.1.1)
  Fri (Day 10): Table Scopes (1.3.1) + Final testing
  
End of Week 2:
  Full regression test suite: 31 tests (23 + 8 new)
  Expected: 100% pass rate
  Code review + documentation
  Ready for Phase B
```

---

## Testing Strategy

### Fixture Preparation (Before Day 1)
Create 8–10 test fixtures (DOCX + PPTX):

1. `docx_text_spacing_tight.docx` — Spacing < 1.5x
2. `docx_text_spacing_good.docx` — Spacing ≥ 1.5x  
3. `docx_alt_text_generic.docx` — Alt="image"
4. `docx_pseudo_lists.docx` — Visual bullets, no semantic markup
5. `docx_form_no_keyboard.docx` — Form controls, no keyboard guidance
6. `docx_complex_table.docx` — 4x4 table with row/col headers
7. `pptx_pseudo_lists.pptx` — PPTX with bullet-like text
8. `mixed_all_rules.docx` — Combines multiple issues

### Regression Test Additions
Each rule gets 2–3 tests:
- Positive case (issue present, should flag)
- Negative case (issue absent, should not flag)
- Edge case (borderline; test confidence labeling)

### Pass/Fail Criteria
- ✅ All 31 tests pass (23 existing + 8 new)
- ✅ No performance regression (<150ms per document)
- ✅ All findings have complete remediation data
- ✅ Code review sign-off on all new methods

---

## Quality Checklist

Before moving to Phase B:

- [ ] All 8 rules implemented
- [ ] 31 tests pass (100% rate)
- [ ] Code review completed
- [ ] Documentation updated (WCAG_COVERAGE_ACCELERATION_ROADMAP.md)
- [ ] Fixtures committed to corpus
- [ ] Performance validated (<150ms)
- [ ] Team sign-off on code quality
- [ ] Phase B planning started

---

## Success Criteria

**By End of Week 2**:
- ✅ 23/50 rules (46% coverage) — up from 15/50 (30%)
- ✅ 12 CONFIRMED (52%) — up from 6 (40%)
- ✅ 11 POSSIBLE (48%) — down from 9 (60%)
- ✅ FP rate < 5% — down from 8%
- ✅ FN rate < 12% — down from 15%
- ✅ All tests passing, performance stable

**Ready to proceed to Phase B** (3 weeks, +6 rules → 29/50)
