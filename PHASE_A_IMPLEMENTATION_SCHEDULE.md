# Phase A Implementation: 8 Rules in 14 Days

**Goal**: 15 rules → 23 rules (30% → 46% coverage) by May 20, 2026

**Current Status**: Bugs fixed ✅, test suite running ✅, baseline established ✅

---

## Daily Schedule (May 13 - May 24)

### **Week 1: Foundation Rules (5 rules)**

**Day 1-2 (Mon-Tue): Rule 1.4.12 - Text Spacing**
- Lines: 100 LOC
- Effort: 8 hours
- Detection: Read `<w:spacing>` line-height, paragraph spacing in XML
- Tests: 3 (valid spacing, invalid spacing, mixed)
- Deliverable: docx_analyzer + pptx_analyzer methods

**Day 3 (Wed): Rule 1.1.1 Enhancement - Alt Text Quality**
- Lines: 80 LOC
- Effort: 4 hours
- Detection: Alt text length + generic word heuristics
- Tests: 3 (generic words, length check, good alt text)
- Deliverable: Enhanced alt text detection

**Day 4 (Thu): Rule 1.3.1 - Pseudo-lists**
- Lines: 120 LOC
- Effort: 6 hours
- Detection: Pattern match "• ", "- ", "1. " in Normal-styled paragraphs
- Tests: 4 (bullet lists, numbered, mixed, false positives)
- Deliverable: Both DOCX and PPTX detection

**Day 5 (Fri): Rule 2.1.1 - Keyboard Indicators**
- Lines: 80 LOC
- Effort: 5 hours
- Detection: Form control type + label text search for keyboard hints
- Tests: 2 (has keyboard label, missing keyboard label)
- Deliverable: docx_analyzer method

**Subtotal**: 5 rules, 380 LOC, 23 hours

---

### **Week 2: Advanced Rules (3 rules) + Testing (20 hours)**

**Day 6-7 (Mon-Tue): Rule 4.1.2 - Form Field Labels**
- Lines: 100 LOC
- Effort: 8 hours
- Detection: `<w:formControl>` + associated label via position/proximity
- Tests: 3 (labeled, unlabeled, implicit labels)
- Deliverable: docx_analyzer method

**Day 8 (Wed): Rule 1.3.1 - Table Header Scopes**
- Lines: 70 LOC
- Effort: 5 hours
- Detection: Table cell position + scope attribute analysis
- Tests: 2 (has scope, missing scope)
- Deliverable: Both DOCX and PPTX detection

**Day 9 (Thu): Rule 4.1.1 + Rule 1.1.1 - XML Validation + Decorative Markup**
- Lines: 70 LOC
- Effort: 4 hours
- Detection: XML well-formedness + decorative image marker
- Tests: 2 (valid XML, decorative markup)
- Deliverable: docx_analyzer methods

**Day 10-12 (Fri + Weekend): Full Test Suite & Integration**
- Write tests for all 8 rules
- Run comprehensive test suite on 41 fixtures
- Fix edge cases
- Effort: 20 hours
- Deliverable: 31 passing tests (23 existing + 8 new)

**Day 13-14 (Mon-Tue): Code Review & Documentation**
- Internal review of all 8 rule implementations
- Update analyzer docstring
- Document confidence levels and limitations
- Effort: 8 hours
- Deliverable: Production-ready code

**Subtotal**: 3 rules, 240 LOC, 45 hours

---

## Total Phase A Effort

| Metric | Value |
|--------|-------|
| **Rules** | 8 new rules |
| **Code** | ~620 LOC total |
| **Dev Time** | 68 hours |
| **Test Time** | 20 hours |
| **QA/Review Time** | 8 hours |
| **Total** | ~96 hours (2 developer-weeks) |
| **Expected Completion** | May 20, 2026 |

---

## Testing Strategy

### **Fixture-Based Testing**

Use your existing 41 test files:

```
For each rule:
  1. Identify 2-3 fixture files that trigger it
  2. Run analyzer, capture findings
  3. Manually verify correctness
  4. Add assertion to test suite
  5. Verify no regressions on other rules
```

### **Test Coverage Target**

| Rule | Test Cases | Fixture Files |
|------|-----------|---|
| 1.4.12 Text Spacing | 3 | 2-3 DOCX files |
| 1.1.1 Alt Quality | 3 | 3-4 files with images |
| 1.3.1 Pseudo-lists | 4 | 2-3 DOCX files |
| 2.1.1 Keyboard | 2 | 1-2 DOCX files |
| 4.1.2 Form Labels | 3 | 1-2 DOCX files |
| 1.3.1 Table Scopes | 2 | 1 DOCX file |
| 4.1.1 XML | 2 | 1-2 files (any) |
| 1.1.1 Decorative | 2 | 2-3 PPTX files |
| **Total** | **19 new tests** | **All 41 files** |

**Expected outcome**: 42 total tests, 100% passing, <1s execution

---

## Success Criteria

### **Coverage Metrics**
- [ ] 23/50 WCAG criteria detected (46%)
- [ ] DOCX coverage: 12 rules
- [ ] PPTX coverage: 12 rules
- [ ] Shared coverage: 6 rules (both formats)

### **Quality Metrics**
- [ ] 42 tests passing (100%)
- [ ] <150ms per document (performance stable)
- [ ] <5% false positive rate on test corpus
- [ ] All findings include remediation steps

### **Code Quality**
- [ ] All rules follow template pattern
- [ ] Docstrings document confidence level
- [ ] Graceful error handling (try/except)
- [ ] No external dependencies added

### **Documentation**
- [ ] WCAG_COVERAGE_ACCELERATION_ROADMAP updated
- [ ] Each rule documented with examples
- [ ] Test results published
- [ ] Release notes prepared

---

## Rule Implementation Order (Why This Sequence?)

### **Days 1-2: Text Spacing (1.4.12) - Warmup**
✅ Simplest rule (just read XML attributes)  
✅ High impact (affects readability)  
✅ No edge cases  
✅ Gets team in rhythm

### **Day 3: Alt Text Quality (1.1.1 Enhancement) - Pattern Matching**
✅ Builds on existing rule (no major refactor)  
✅ Introduces heuristics (text pattern matching)  
✅ Quick to test (existing fixtures)  
✅ Medium complexity

### **Day 4: Pseudo-lists (1.3.1) - Pattern + Style**
✅ Combines text patterns + style checking  
✅ Challenges: Differentiate pseudo-lists from bullet points  
✅ Both DOCX and PPTX have variants  
✅ Medium complexity

### **Day 5: Keyboard Indicators (2.1.1) - Text Search**
✅ Heuristic: Search label text for keyboard hints  
✅ Low accuracy rule (POSSIBLE confidence)  
✅ Still valuable for accessibility  
✅ Quick implementation

### **Days 6-7: Form Labels (4.1.2) - Structure Analysis**
✅ Requires understanding form control XML structure  
✅ Introduces positional/proximity logic  
✅ Higher complexity, good midway point  
✅ Both DOCX and PPTX variants

### **Day 8: Table Scopes (1.3.1) - Advanced Structure**
✅ Complex WCAG rule (row/col header detection)  
✅ Builds on existing table detection  
✅ High impact (tables are critical)  
✅ Both formats

### **Days 9: XML + Decorative - Quick Wins**
✅ XML validation = straightforward  
✅ Decorative markup = existing schema  
✅ Both are low-LOC, high-confidence  
✅ Good momentum for final push

### **Days 10-12: Testing + Integration**
✅ Comprehensive testing of all 8 rules  
✅ Edge case discovery + fixes  
✅ Performance validation  
✅ Final confidence check

---

## What We're NOT Doing (Out of Scope)

- ❌ Rendering/visual analysis
- ❌ ML-based image recognition
- ❌ Audio/video caption validation
- ❌ VBA macro parsing
- ❌ User interaction simulation

All 8 rules are **pure static analysis** (read XML, pattern match, validate structure).

---

## Deliverables by May 20

1. **Updated docx_analyzer.py**
   - 8 new `_rule_*` methods
   - Updated `_run_rules()` call list
   - Docstring updates

2. **Updated pptx_analyzer.py**
   - 5 new `_rule_*` methods (some rules shared with DOCX)
   - Parallel structure to DOCX
   - Consistent confidence tiers

3. **test_analysis_regression.py**
   - 19 new test methods
   - 42 total tests (23 existing + 19 new)
   - All passing

4. **test_results_comprehensive.json**
   - Results on all 41 fixtures
   - Rule coverage breakdown
   - Confidence distribution
   - No warnings/errors

5. **Documentation**
   - WCAG_COVERAGE_ACCELERATION_ROADMAP updated
   - Release notes (v0.2.0)
   - Known limitations documented

---

## Ready to Start Day 1?

**Rule 1.4.12 - Text Spacing (WCAG 2.2, Level AA)**

Shall I create the implementation skeleton now? Or do you want to review anything first?
