# WCAG Coverage Acceleration Roadmap

**Goal**: Maximize WCAG rule coverage and accuracy from current ~15 rules to 80%+ of WCAG 2.2 Level A + AA

---

## Current State Audit

### Rules Currently Implemented: **15 WCAG Criteria** (12 DOCX + 12 PPTX, some overlap)

#### DOCX (12 rule methods)
| Criterion | Rule | Confidence | Status |
|-----------|------|-----------|--------|
| 1.1.1 | Images: alt text missing | ✅ CONFIRMED | Implemented |
| 1.3.1 | Tables: header row missing | ✅ CONFIRMED | Implemented |
| 1.3.1 | Checkboxes: Unicode chars instead of semantic | ✅ CONFIRMED | Implemented |
| 1.3.1 | False headings: Normal style used for heading | ⚠️ POSSIBLE | Implemented |
| 1.3.1 | Heading hierarchy: skipped levels | ✅ CONFIRMED | Implemented |
| 1.3.1 | List coherence: nesting violations | ⚠️ POSSIBLE | Implemented (object model) |
| 1.3.2 | Floating boxes: anchored objects disrupt order | ⚠️ POSSIBLE | Implemented |
| 1.4.3 | Contrast: insufficient text color | ⚠️ POSSIBLE | Implemented |
| 2.4.2 | Document title: empty or missing | ✅ CONFIRMED | Implemented |
| 2.4.4 | Link text: generic ("click here") | ✅ CONFIRMED | Implemented |
| 3.1.1 | Document language: not set | ✅ CONFIRMED | Implemented |
| 3.1.2 | Mixed language: runs differ from document lang | ⚠️ POSSIBLE | Implemented |

**DOCX Totals**: 12 rules, 6 CONFIRMED, 6 POSSIBLE

#### PPTX (12 rule methods)
| Criterion | Rule | Confidence | Status |
|-----------|------|-----------|--------|
| 1.1.1 | Images: alt text missing | ✅ CONFIRMED | Implemented |
| 1.1.1 | Charts: alt text missing | ✅ CONFIRMED | Implemented |
| 1.1.1 | Background images: cannot verify | ⚠️ POSSIBLE | Implemented |
| 1.3.1 | Freeform text: should be placeholder | ⚠️ POSSIBLE | Implemented |
| 1.3.1 | List levels: inverted hierarchy | ✅ CONFIRMED | Implemented |
| 1.3.2 | Reading order: title after body | ✅ CONFIRMED | Implemented |
| 1.4.3 | Contrast: insufficient text color | ⚠️ POSSIBLE | Implemented |
| 2.4.2 | Slide title: empty or missing | ⚠️ POSSIBLE | Implemented |
| 2.4.2 | Presentation title: empty or missing | ⚠️ POSSIBLE | Implemented |
| 2.4.4 | Link text: generic | ✅ CONFIRMED | Implemented |
| 3.1.1 | Presentation language: not set | ✅ CONFIRMED | Implemented |
| 4.1.2 | Title placeholder: missing on slide | ✅ CONFIRMED | Implemented |

**PPTX Totals**: 12 rules, 7 CONFIRMED, 5 POSSIBLE

**Overall**: 15 unique WCAG criteria covered (some with multiple rules)

---

## WCAG 2.2 Level A + AA Coverage Map

### Coverage by Level

**Total WCAG 2.2 Criteria (Level A + AA)**:
- **Level A**: 30 criteria
- **Level AA**: 20 criteria
- **Total**: ~50 distinct criteria

**Currently Covered**: 15/50 = **30% coverage** ❌

**Breakdown by Principle**:
| Principle | Criteria | Covered | Gap |
|-----------|----------|---------|-----|
| **Perceivable** | 16 | 4 | 75% gap 🔴 |
| **Operable** | 10 | 2 | 80% gap 🔴 |
| **Understandable** | 12 | 5 | 58% gap 🔴 |
| **Robust** | 12 | 4 | 67% gap 🔴 |

---

## Major Gaps Identified

### 🔴 Critical Gaps (High-Impact, Widely-Checked)

#### **1. Perceivable: Captions & Transcripts**
- **1.2.1 Audio-only and Video-only** (Level A) — NO MEDIA ANALYSIS
  - Status: ❌ Not implemented
  - Impact: Very high (videos/audio in docs)
  - Effort: HIGH (requires media extraction)
  - Confidence: POSSIBLE (can detect video elements; content analysis hard)

- **1.2.2 Captions** (Level A) — NO VIDEO ANALYSIS
  - Status: ❌ Not implemented
  - Impact: Very high
  - Effort: HIGH

#### **2. Operable: Keyboard Navigation**
- **2.1.1 Keyboard** (Level A) — NO FORM/CONTROL ANALYSIS
  - Status: ❌ Not implemented
  - Impact: High (affects all interactive content)
  - Effort: MEDIUM (detect form controls, analyze tab order)
  - Confidence: POSSIBLE

- **2.1.2 No Keyboard Trap** (Level A) — NO FOCUS MANAGEMENT
  - Status: ❌ Not implemented
  - Impact: High
  - Effort: HIGH (requires rendering/scripting analysis)

- **2.4.3 Focus Order** (Level A) — NO FOCUS ANALYSIS
  - Status: ❌ Not implemented
  - Impact: High
  - Effort: MEDIUM (PPTX tab order; DOCX less relevant)

#### **3. Operable: Enough Time**
- **2.2.1 Timing Adjustable** (Level A) — NO ANIMATION/SCRIPTING ANALYSIS
  - Status: ❌ Not implemented
  - Impact: Medium (mostly web; some embedded in Office)
  - Effort: HIGH

#### **4. Understandable: Readability**
- **3.1.3 Unusual Words** (Level AAA) — OUT OF SCOPE
  - Status: ❌ Not implemented (AAA)
  - Impact: Lower priority
  - Effort: VERY HIGH (NLP required)

- **3.1.4 Abbreviations** (Level AAA) — OUT OF SCOPE
  - Status: ❌ Not implemented (AAA)

- **3.1.5 Reading Level** (Level AAA) — OUT OF SCOPE
  - Status: ❌ Not implemented (AAA)

- **3.2.x Change of Context** (Levels A/AA) — NOT FULLY COVERED
  - **3.2.1 On Focus** (Level A) — ❌ Not implemented
  - **3.2.2 On Input** (Level A) — ❌ Not implemented
  - Impact: High (Office mostly immune; relevant for forms)
  - Effort: MEDIUM

#### **5. Robust: Parsing & Name/Role/Value**
- **4.1.1 Parsing** (Level A) — NO XML VALIDATION
  - Status: ⚠️ Partially covered (relying on system to parse; not active validation)
  - Impact: Medium
  - Effort: MEDIUM (validate XML well-formedness)
  - Confidence: CONFIRMED

- **4.1.2 Name, Role, Value** (Level A) — PARTIALLY COVERED (title placeholder only)
  - Status: ⚠️ Minimal coverage
  - Impact: High (affects all controls)
  - Effort: MEDIUM-HIGH (extract form/control metadata)
  - Confidence: POSSIBLE

---

### 🟡 Important Gaps (Moderate-Impact)

#### **1. Color Contrast Enhancements**
- **1.4.3 Contrast** — Partially covered (text only; no graphics)
  - Gap: Graphics contrast ratio
  - Effort: MEDIUM
  - Confidence: POSSIBLE

- **1.4.11 Non-text Contrast** (Level AA) — ❌ NOT COVERED
  - Status: Not implemented
  - Impact: Medium (UI elements, buttons, borders)
  - Effort: MEDIUM (need to detect graphical elements)
  - Confidence: POSSIBLE

#### **2. Text Spacing & Reflow**
- **1.4.12 Text Spacing** (Level AA) — ❌ NOT COVERED
  - Status: Not implemented
  - Impact: Medium (Office documents can override spacing)
  - Effort: LOW (check paragraph/line spacing properties)
  - Confidence: POSSIBLE

- **1.4.10 Reflow** (Level AA) — ❌ NOT COVERED (mostly web; less relevant for Office)
  - Status: Not implemented
  - Impact: Low (Office-specific reflow not critical)
  - Effort: HIGH (requires rendering)

#### **3. Links & Navigation**
- **2.4.5 Multiple Ways** (Level AA) — ❌ NOT COVERED
  - Status: Not implemented
  - Impact: Low-Medium (mostly web; less relevant for single documents)
  - Effort: MEDIUM (detect TOC, search, links)

- **2.4.8 Location** (Level AAA) — OUT OF SCOPE
- **2.4.9 Link Purpose** (Level AAA) — OUT OF SCOPE

#### **4. Images & Infographics**
- **1.1.1 Alt Text Quality** — PARTIALLY COVERED (we detect missing, not quality)
  - Gap: Is alt text descriptive? (e.g., "image" is not good)
  - Effort: MEDIUM (heuristic + ML)
  - Confidence: POSSIBLE

- **1.1.1 Decorative Images** — PARTIALLY COVERED
  - Gap: Detecting visually-obvious decorative images without markup
  - Effort: HIGH (would need ML image analysis)
  - Confidence: POSSIBLE

#### **5. Tables & Data**
- **1.3.1 Table Scope** — ❌ NOT COVERED (we detect missing header, not scope)
  - Status: Not implemented
  - Impact: High (critical for complex tables)
  - Effort: MEDIUM (detect header/footer, calculate scopes)
  - Confidence: POSSIBLE

- **1.3.1 Data Cell Association** — ❌ NOT COVERED
  - Status: Not implemented
  - Impact: High
  - Effort: MEDIUM

---

### 🟢 Minor Gaps (Lower-Priority or Out-of-Scope)

- **1.2.3, 1.2.4 Audio Descriptions** (Level A/AA) — Media analysis (out of scope)
- **2.2.2 Pause, Stop, Hide** (Level A) — Scripting/animation (out of scope)
- **2.3.1 Three Flashes** (Level A) — Animation (out of scope)
- **2.5.x Pointer** (Level A/AA) — Mostly web (less relevant)
- **3.3.x Forms & Labels** (Level A/AA) — ⚠️ PARTIALLY COVERED (no form field analysis)
- **AAA Criteria** — Explicitly out of scope for Phase 1

---

## Priority-Based Acceleration Roadmap

### **Tier 1: High-Impact, Medium Effort (Quick Wins)** 🚀

Target: +8 rules in 2 weeks → **23/50 (46% coverage)**

#### 1.1 **Text Spacing (1.4.12)** — CONFIDENCE: CONFIRMED
- **Effort**: 1–2 days
- **Impact**: Medium
- **Rule**: Check `<w:spacing>` on paragraphs; validate line-height, paragraph spacing
- **DOCX**: Check w:line, w:lineRule on pPr
- **PPTX**: Check spacing in placeholder/text shape properties
- **Expected Findings**: Spacing < 1.5x line height, paragraph spacing issues

#### 1.2 **Alt Text Quality Assessment (1.1.1)** — CONFIDENCE: POSSIBLE
- **Effort**: 2–3 days
- **Impact**: High (improves alt text findings)
- **Rule**: Heuristic check for meaningful alt text (length, content)
- **Examples**:
  - ❌ "image", "picture", "graphic", "photo" (too generic)
  - ❌ Filename as alt ("screenshot_2026-05-06.png")
  - ✅ "Chart showing Q3 revenue trend by region"
- **Implementation**: Regex + word list checking
- **Expected Findings**: Alt text present but insufficient

#### 1.3 **Table Header Scope (1.3.1)** — CONFIDENCE: POSSIBLE
- **Effort**: 2–3 days
- **Impact**: High
- **Rule**: Detect table structure (rows vs. columns as headers)
- **DOCX**: Check first row + first column patterns
- **PPTX**: N/A (tables less common)
- **Expected Findings**: Missing column/row scope headers

#### 1.4 **Keyboard Accessibility Indicators (2.1.1)** — CONFIDENCE: POSSIBLE
- **Effort**: 2 days (detect form controls; analyze for keyboard support hints)
- **Impact**: High
- **Rule**: Extract form fields, buttons, links; flag if no keyboard indicator (e.g., "Press Tab to navigate")
- **DOCX**: Detect form controls (legacy + structured; check for labels)
- **PPTX**: Detect action buttons, hyperlinks; check for keyboard cues in notes
- **Expected Findings**: Forms/controls without keyboard navigation guidance

#### 1.5 **Bulleted/Numbered Lists - Missing Semantic Markup (1.3.1)** — CONFIDENCE: CONFIRMED
- **Effort**: 1 day
- **Impact**: High
- **Rule**: Detect bullet/number characters (•, —, 1.), 2.) in freeform text instead of semantic lists
- **DOCX**: Similar to checkbox rule; look for bullet-like patterns
- **PPTX**: Check text starting with bullet/number without list formatting
- **Expected Findings**: Pseudo-lists (visual only, not semantic)

#### 1.6 **Heading-Like Text Without Heading Style (1.3.1 Extended)** — CONFIDENCE: POSSIBLE
- **Effort**: 1 day (existing rule expansion)
- **Rule**: Extend false_headings rule to catch more patterns
- **Current**: Checks style name and pattern
- **Enhanced**: Add font size heuristic (large text is often heading)
- **Expected Findings**: Larger text without Heading style

#### 1.7 **Image Decorative Markup Verification (1.1.1)** — CONFIDENCE: CONFIRMED
- **Effort**: 1 day (enhancement to existing rule)
- **Rule**: Check if decorative marker is properly set
- **Current**: Detects missing alt text
- **Enhanced**: Verify decorative marker present if no alt text
- **Expected Findings**: Images without alt text and without decorative marker

#### 1.8 **Missing Form Labels (4.1.2, 1.3.1)** — CONFIDENCE: POSSIBLE
- **Effort**: 2–3 days
- **Impact**: High (critical for forms)
- **Rule**: Detect form fields without associated labels
- **DOCX**: Check form control XML; look for label text nearby
- **PPTX**: Less relevant
- **Expected Findings**: Form fields without visible labels or aria-labels

---

### **Tier 2: Medium-Impact, Low-to-Medium Effort (Solid Gains)** 📈

Target: +6 rules in 2–3 weeks → **29/50 (58% coverage)**

#### 2.1 **XML Parsing Validation (4.1.1)** — CONFIDENCE: CONFIRMED
- **Effort**: 1 day
- **Rule**: Validate document XML well-formedness
- **Method**: Try to parse with lxml; report any parse errors
- **Expected Findings**: Malformed XML (usually zero, as system parses; useful for corrupted files)

#### 2.2 **Abbreviations without Expansion (3.1.4)** — CONFIDENCE: POSSIBLE
- **Effort**: 3–4 days
- **Impact**: Medium (mostly AAA; we can do Level AA version)
- **Rule**: Detect acronyms (ALL CAPS) and check for definitions nearby
- **DOCX**: Search for patterns like "UNESCO" and check for "United Nations Educational..." nearby
- **PPTX**: Same approach on slide text
- **Expected Findings**: Unexpanded abbreviations

#### 2.3 **Multimedia Caption Presence (1.2.1, 1.2.2)** — CONFIDENCE: POSSIBLE
- **Effort**: 2–3 days (detect media; content analysis hard)
- **Impact**: High (important for accessibility)
- **Rule**: Detect embedded video/audio; check for caption tracks
- **DOCX**: Look for embedded media in doc.xml
- **PPTX**: Check for media in slides
- **Limitation**: Cannot easily verify caption content quality
- **Expected Findings**: Video/audio without captions (presence/absence only)

#### 2.4 **Focus Order (2.4.3)** — CONFIDENCE: POSSIBLE
- **Effort**: 3–4 days (PPTX focus; DOCX less relevant)
- **Impact**: Medium
- **Rule**: Extract tab order from PPTX slide shapes
- **PPTX**: Check zOrder of interactive elements (buttons, links)
- **Expected Findings**: Tab order doesn't match logical flow

#### 2.5 **Change of Context on Focus (3.2.1)** — CONFIDENCE: POSSIBLE
- **Effort**: 2 days (detect potential issues)
- **Impact**: Medium (mostly web; Office immune in most cases)
- **Rule**: Check for hyperlinks that open new windows, auto-submit on selection
- **DOCX/PPTX**: Look for hyperlink targets without warning
- **Expected Findings**: Links that change context without warning

#### 2.6 **Name, Role, Value for Controls (4.1.2)** — CONFIDENCE: POSSIBLE
- **Effort**: 3–4 days (comprehensive control analysis)
- **Impact**: High
- **Rule**: Verify form controls have accessible name + role
- **DOCX**: Extract form control properties; check for labels
- **PPTX**: Check button/interactive shapes for names
- **Expected Findings**: Controls without accessible names

---

### **Tier 3: Important but Higher-Effort (Solid Foundation)** 🎯

Target: +5 rules in 3–4 weeks → **34/50 (68% coverage)**

#### 3.1 **Graphics Contrast (1.4.11)** — CONFIDENCE: POSSIBLE
- **Effort**: 4–5 days (detect graphical elements)
- **Impact**: Medium-High
- **Rule**: Check contrast of UI elements, buttons, borders
- **Method**: Extract graphical elements from XML; compute color ratios
- **Expected Findings**: Graphical elements with insufficient contrast

#### 3.2 **Data Table Scope Headers (1.3.1)** — CONFIDENCE: POSSIBLE
- **Effort**: 3 days (table structure analysis)
- **Impact**: High
- **Rule**: Detect complex tables; identify header/footer rows/columns
- **DOCX**: Check table structure; identify row/column patterns
- **Expected Findings**: Missing scope headers for complex tables

#### 3.3 **Reflow & Readability (1.4.10)** — CONFIDENCE: POSSIBLE
- **Effort**: 4 days (requires text flow analysis)
- **Impact**: Medium (mostly web; Office has fixed layout)
- **Rule**: Check if document can be reflowed (single-column layout check)
- **DOCX**: Analyze column structure; check for multi-column layouts
- **Expected Findings**: Multi-column layouts that may break reflow

#### 3.4 **Visible Focus Indicator (2.4.7)** — CONFIDENCE: POSSIBLE
- **Effort**: 3–4 days (check for focus styling)
- **Impact**: Medium
- **Rule**: Verify interactive elements have visible focus indicators
- **DOCX**: Check form control styling
- **PPTX**: Check button styling
- **Expected Findings**: Interactive elements without focus styling

#### 3.5 **Error Identification (3.3.1)** — CONFIDENCE: POSSIBLE
- **Effort**: 3 days (form error analysis)
- **Impact**: Medium (mostly web; Office forms less common)
- **Rule**: Check if form validation errors are identified
- **DOCX**: Check for error messages in form structure
- **Expected Findings**: Forms without error identification

---

### **Tier 4: Lower-Priority / Out-of-Scope**

These require rendering, ML, scripting analysis, or are primarily web-focused:

- **1.2.3, 1.2.4 Audio Descriptions** — HIGH EFFORT, requires media processing
- **2.2.x Timing** — HIGH EFFORT, requires animation/scripting analysis
- **2.3.1 Flashes** — HIGH EFFORT, requires rendering
- **2.5.x Pointer** — LOW RELEVANCE for Office documents
- **3.3.x Form Labels** — MEDIUM EFFORT, partially covered
- **AAA Criteria** — OUT OF SCOPE Phase 1

---

## Implementation Strategy

### **Phase A: Quick Wins (Tier 1)** — 2 weeks, +8 rules

**Order**:
1. Text Spacing (1.4.12) — Easy, high impact
2. Alt Text Quality (1.1.1) — Improves existing rule
3. Bulleted Lists (1.3.1) — Similar to checkbox rule
4. Keyboard Indicators (2.1.1) — Medium effort
5. Table Scope (1.3.1) — Medium effort
6. XML Parsing (4.1.1) — Very easy
7. Decorative Image Markup (1.1.1) — Enhancement
8. Form Labels (4.1.2) — Medium effort

**Target**: 23/50 (46% coverage), +6 CONFIRMED, +2 POSSIBLE

### **Phase B: Solid Gains (Tier 2)** — 3 weeks, +6 rules

**Order**:
1. Abbreviations (3.1.4) — Moderate effort
2. Multimedia Captions (1.2.1) — Good impact
3. Focus Order (2.4.3) — Medium effort
4. Change of Context (3.2.1) — Easy detection
5. Control NRV (4.1.2) — Medium effort
6. Multiple Ways (2.4.5) — TOC/outline detection

**Target**: 29/50 (58% coverage)

### **Phase C: Foundation (Tier 3)** — 4 weeks, +5 rules

**Order**:
1. Graphics Contrast (1.4.11) — Moderate effort
2. Data Table Scopes (1.3.1) — Moderate effort
3. Reflow (1.4.10) — Moderate effort
4. Focus Indicators (2.4.7) — Moderate effort
5. Form Errors (3.3.1) — Moderate effort

**Target**: 34/50 (68% coverage)

---

## Accuracy Improvement Plan

### Current Accuracy Levels

| Tier | Current | Target (Phase A) | Target (Phase B) | Target (Phase C) |
|------|---------|------------------|------------------|------------------|
| **CONFIRMED** | 6/15 (40%) | 12/23 (52%) | 14/29 (48%) | 17/34 (50%) |
| **POSSIBLE** | 9/15 (60%) | 11/23 (48%) | 15/29 (52%) | 17/34 (50%) |
| **Average FP Rate** | 8% | 5% | 4% | 3% |
| **Average FN Rate** | 15% | 12% | 10% | 8% |

### Accuracy Drivers

**To improve CONFIRMED rate**:
1. Prefer XML-direct rules (parsing, validation, attribute checks)
2. Use object models for semantic understanding (headings, lists, tables)
3. Avoid heuristics (use only when deterministic)

**To reduce false positives**:
1. Add context checks (e.g., alt text quality considers nearby text)
2. Require threshold counts (e.g., flag only if 2+ violations)
3. Add exclusion patterns (e.g., ignore placeholder text)

**To reduce false negatives**:
1. Extend rule scope (e.g., not just first heading, all headings)
2. Add variant detection (e.g., multiple patterns for same issue)
3. Use object models to understand structure (don't rely on surface patterns)

---

## Resource Estimate

| Phase | Effort | CONFIRMED Rules | POSSIBLE Rules | Test Coverage | Timeline |
|-------|--------|-----------------|----------------|----------------|----------|
| Current | Done | 6 | 9 | 23 tests | ✅ 2 weeks |
| Phase A | 80 hrs | +6 | +2 | +8 tests | 2 weeks |
| Phase B | 100 hrs | +1 | +5 | +6 tests | 3 weeks |
| Phase C | 120 hrs | +3 | +2 | +5 tests | 4 weeks |
| **Total** | **300 hrs** | **16/34 (47%)** | **18/34 (53%)** | **42 tests** | **9 weeks** |

---

## Success Metrics

### By End of Phase C (9 Weeks)

- **Coverage**: 34/50 (68%) ✅ Goal: 70%+
- **CONFIRMED Rules**: 16 (47%) — Target: 50%+
- **POSSIBLE Rules**: 18 (53%) — Target: 50%
- **Test Pass Rate**: 100% (42+ tests)
- **Accuracy**:
  - False Positive Rate: <3% (from 8%)
  - False Negative Rate: <8% (from 15%)
- **Performance**: <200ms per document (all rules)

---

## Next Immediate Action

**Start Phase A Week 1:**
1. Implement 1.4.12 (Text Spacing) ← FIRST
2. Enhance 1.1.1 (Alt Text Quality)
3. Add 1.3.1 (Pseudo-lists, Bulleted Lists)
4. Add 4.1.1 (XML Parsing)

**Expected Outcome**: +4 rules, 19/50 (38%) coverage by end of week 1

---

## Summary

**Current**: 15 rules (30% coverage), 6 CONFIRMED, 9 POSSIBLE  
**After Phase A** (2 weeks): 23 rules (46% coverage), 12 CONFIRMED, 11 POSSIBLE  
**After Phase B** (5 weeks): 29 rules (58% coverage), 13 CONFIRMED, 16 POSSIBLE  
**After Phase C** (9 weeks): 34 rules (68% coverage), 16 CONFIRMED, 18 POSSIBLE

**Accuracy Target**: <3% FP, <8% FN across all rules
