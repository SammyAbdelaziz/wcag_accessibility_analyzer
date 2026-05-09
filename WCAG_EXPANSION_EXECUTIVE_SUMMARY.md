# WCAG Rule Expansion: Executive Summary & Quick Start

## The Ask
- **Current**: 15 WCAG rules with ~30% coverage
- **Goal**: Maximize coverage + accuracy toward 100%
- **Target**: 80%+ coverage by Phase C (9 weeks)

---

## Current Performance

### Coverage Analysis
```
WCAG 2.2 Level A + AA: ~50 total criteria
Currently Checked: 15 criteria (30% coverage) ❌
Missing: 35 criteria (70% coverage gap)

By Principle:
  Perceivable:      4/16  (25% coverage) 🔴
  Operable:         2/10  (20% coverage) 🔴
  Understandable:   5/12  (42% coverage) 🟡
  Robust:           4/12  (33% coverage) 🔴
```

### Confidence Distribution
```
CONFIRMED (95%+ accurate):    6 rules (40%)  ✅
POSSIBLE (65% accurate):      9 rules (60%)  ⚠️

False Positive Rate:  ~8% (goal: <3%)
False Negative Rate:  ~15% (goal: <8%)
```

---

## The Path Forward

### Phase A: Quick Wins (2 Weeks) — **Gain +8 Rules**

**What to build**: 8 new rules with medium effort, high payoff

| # | Rule | WCAG | Effort | Impact | Confidence |
|---|------|------|--------|--------|------------|
| 1 | Text spacing checks | 1.4.12 | 1 day | HIGH | ✅ CONFIRMED |
| 2 | Alt text quality | 1.1.1 | 2 days | HIGH | ⚠️ POSSIBLE |
| 3 | Pseudo-lists (bullets) | 1.3.1 | 1 day | HIGH | ✅ CONFIRMED |
| 4 | Form control keyboard hints | 2.1.1 | 2 days | HIGH | ⚠️ POSSIBLE |
| 5 | Table header scopes | 1.3.1 | 2 days | HIGH | ⚠️ POSSIBLE |
| 6 | XML parsing validation | 4.1.1 | 1 day | MEDIUM | ✅ CONFIRMED |
| 7 | Decorative image markup | 1.1.1 | 1 day | MEDIUM | ✅ CONFIRMED |
| 8 | Form field labels | 4.1.2 | 2 days | HIGH | ⚠️ POSSIBLE |

**Expected Outcome**: 23/50 rules (46%), 12 CONFIRMED (52%), 11 POSSIBLE (48%)

### Phase B: Solid Gains (3 Weeks) — **Gain +6 Rules**

Additional medium-effort rules that stack on Phase A foundation

| # | Rule | WCAG | Effort | Impact |
|---|------|------|--------|--------|
| 9 | Abbreviations expansion | 3.1.4 | 3 days | MEDIUM |
| 10 | Multimedia captions | 1.2.1/1.2.2 | 2 days | VERY HIGH |
| 11 | Tab order (PPTX focus) | 2.4.3 | 3 days | MEDIUM |
| 12 | Context change on focus | 3.2.1 | 2 days | MEDIUM |
| 13 | Control name/role/value | 4.1.2 | 4 days | HIGH |
| 14 | Multiple ways navigation | 2.4.5 | 2 days | MEDIUM |

**Expected Outcome**: 29/50 rules (58%), 13 CONFIRMED (45%), 16 POSSIBLE (55%)

### Phase C: Foundation (4 Weeks) — **Gain +5 Rules**

Higher-effort rules for deep coverage

| # | Rule | WCAG | Effort | Impact |
|---|------|------|--------|--------|
| 15 | Graphical contrast | 1.4.11 | 4 days | HIGH |
| 16 | Complex table scopes | 1.3.1 | 3 days | HIGH |
| 17 | Document reflow | 1.4.10 | 4 days | MEDIUM |
| 18 | Focus indicators | 2.4.7 | 3 days | MEDIUM |
| 19 | Form error messaging | 3.3.1 | 3 days | MEDIUM |

**Expected Outcome**: 34/50 rules (68%), 16 CONFIRMED (47%), 18 POSSIBLE (53%)

---

## Why This Works

### Easy Wins (Phase A)
These rules leverage:
- **Existing XML parsing infrastructure** (same libraries, patterns)
- **Object model patterns** already built (DocxNormalizer, PptxNormalizer)
- **Similar detection methods** to current rules (e.g., spacing = style attrs, lists = semantic patterns)

### Solid Gains (Phase B)
Build on Phase A with:
- **Content extraction** (captions, abbreviations already structured)
- **Control/form analysis** (detected via XML; analysis is pattern matching)
- **Focus/tab analysis** (reuse z-order logic from reading order rule)

### Foundation (Phase C)
More complex but necessary:
- **Graphical contrast** (detected via color extraction + math, similar to text contrast)
- **Table structure** (build on header detection; extend to scope analysis)
- **Error messaging** (form control analysis)

---

## Accuracy Targets

### Current vs. Target

| Metric | Current | Phase A | Phase B | Phase C |
|--------|---------|---------|---------|---------|
| **Coverage** | 30% | 46% | 58% | 68% |
| **CONFIRMED %** | 40% | 52% | 45% | 47% |
| **FP Rate** | 8% | 5% | 4% | 3% |
| **FN Rate** | 15% | 12% | 10% | 8% |

### Confidence Breakdown (Phase C Goal)

```
CONFIRMED: 16 rules (50% of implemented)
  ✅ Text spacing
  ✅ Pseudo-lists
  ✅ XML parsing  
  ✅ Decorative markup
  ✅ Heading hierarchy (existing)
  ✅ Alt text missing (existing)
  ✅ Table headers (existing)
  + 9 more deterministic rules

POSSIBLE: 18 rules (50% of implemented)
  ⚠️ Alt text quality
  ⚠️ Multimedia captions
  ⚠️ Form labels
  ⚠️ Control NRV
  + 14 more heuristic rules
```

---

## Critical Success Factors

1. **Phase A execution**
   - Build tools for text property extraction (spacing, sizing)
   - Extend object models to include spacing analysis
   - Add pattern library for pseudo-list detection
   - Expected time: **12–14 days** for experienced developer

2. **Test coverage**
   - Add 8 fixtures for Phase A rules (1–2 per rule)
   - Update regression suite to 31+ tests
   - Expected: Still <1s execution time

3. **Accuracy discipline**
   - XML-direct rules → CONFIRMED (require proof)
   - Heuristic rules → POSSIBLE (require caveats)
   - Add 2+ examples to evidence field
   - Include known limitation in every POSSIBLE finding

4. **Performance**
   - Current: <100ms overhead per document
   - Phase A target: <150ms (text analysis)
   - Phase C target: <200ms (graphical analysis)

---

## Immediate Next Steps (This Week)

**Priority Order** (start Monday):

### Day 1–2: 1.4.12 Text Spacing
```
Files to modify:
- wcag/analyzers/docx_analyzer.py → _rule_1_4_12_text_spacing()
- wcag/analyzers/pptx_analyzer.py → _rule_1_4_12_text_spacing()
- wcag/models.py → add TextSpacingFinding class

What to check:
- DOCX: <w:spacing> element on <w:pPr> (line height, paragraph space)
- PPTX: shape text properties (line spacing, space before/after)
- Thresholds: Line height < 1.5x, para space < 2x standard

Tests:
- test_text_spacing_sufficient
- test_text_spacing_insufficient  
- test_mixed_spacing

Est. LOC: 80–100 lines per analyzer
```

### Day 3: 1.1.1 Alt Text Quality
```
Files to modify:
- wcag/analyzers/docx_analyzer.py → enhance _rule_1_1_1_images()
- wcag/analyzers/pptx_analyzer.py → enhance _rule_1_1_1_images()

What to check:
- Length: alt text < 125 chars? (common threshold)
- Generic words: "image", "picture", "graphic", filename
- Context: Is alt text better than nearby caption?

Confidence: POSSIBLE (not deterministic; heuristic-based)

Tests:
- test_alt_text_generic_words
- test_alt_text_quality_good
- test_alt_text_quality_poor

Est. LOC: 50–80 lines total
```

### Day 4: 1.3.1 Pseudo-Lists
```
Files to modify:
- wcag/analyzers/docx_analyzer.py → _rule_1_3_1_pseudo_lists()
- wcag/analyzers/pptx_analyzer.py → _rule_1_3_1_pseudo_lists()

What to check:
- Text starting with bullet chars: •, ○, ◦, ■, -, *
- Text starting with number: 1., 1), (1), etc.
- Without semantic list structure

Confidence: CONFIRMED (direct text pattern match)

Tests:
- test_pseudo_list_with_bullets
- test_pseudo_list_with_numbers
- test_semantic_list_no_flag

Est. LOC: 60–100 lines per analyzer
```

### Day 5: 4.1.1 XML Parsing
```
Files to modify:
- wcag/analyzers/docx_analyzer.py → _rule_4_1_1_xml_parsing()
- wcag/analyzers/pptx_analyzer.py → _rule_4_1_1_xml_parsing()

What to check:
- Document already parses (system doesn't accept broken XML)
- Edge case: Check for malformed relationships, missing refs

Confidence: CONFIRMED (boolean: parses or doesn't)

Tests:
- test_xml_parsing_valid
- test_xml_parsing_invalid (edge case)

Est. LOC: 20–30 lines per analyzer
```

**Expected Outcome By End of Week 1**: +4 rules, 19/50 (38% coverage)

---

## Resource Requirements

### Total Effort (9 Weeks, All Phases)
- **Developer time**: ~300 hours (2–3 experienced devs, 9 weeks)
- **QA/Testing**: ~60 hours (20% of dev time)
- **Documentation**: ~20 hours (executive reports, runbooks)
- **Total**: ~380 hours

### Per-Phase Breakdown
- **Phase A (2 weeks)**: 80 hours (developer: 60h, QA: 20h)
- **Phase B (3 weeks)**: 100 hours (developer: 80h, QA: 20h)
- **Phase C (4 weeks)**: 120 hours (developer: 100h, QA: 20h)

---

## Success Metrics (By Week 9)

| Metric | Target | Current | Gain |
|--------|--------|---------|------|
| **Rules Covered** | 34/50 (68%) | 15/50 (30%) | +19 rules |
| **CONFIRMED %** | 50%+ | 40% | +10% |
| **False Positive Rate** | <3% | 8% | -5% |
| **False Negative Rate** | <8% | 15% | -7% |
| **Test Coverage** | 42+ tests | 23 tests | +19 tests |
| **Avg. Confidence** | 68% | 55% | +13% |
| **Performance** | <200ms | <100ms | <100ms (acceptable) |

---

## FAQ

**Q: Why not go for 100% coverage?**
A: WCAG 2.2 includes 70+ criteria (including AAA), with 30+ requiring rendering, scripting, or media analysis. Realistic maximum for static document analysis: 70–80%. Beyond that requires rendering engine or ML.

**Q: Will adding more rules slow down analysis?**
A: No. Phase C target is <200ms (currently <100ms). New rules are mostly property checks (fast). Graphical analysis (slowest) is still <50ms for typical docs.

**Q: How do we maintain accuracy when adding so many rules?**
A: Discipline: XML-direct rules are CONFIRMED; heuristics are POSSIBLE. Never mix. Test each rule independently. Require 95%+ accuracy in fixture testing before deployment.

**Q: What about WCAG 2.1 vs 2.2 differences?**
A: We target 2.2 (latest). 2.1 is backward-compatible; 2.2 adds ~5 new criteria (mostly about accessibility updates, not new checks).

**Q: Should we prioritize Level A or AA?**
A: Start Level A (most critical). Phase A/B focus on A; Phase C adds AA rules.

---

## Approval & Sign-Off

**Proposed Start Date**: This Week (May 6, 2026)  
**Phase A Completion**: May 20, 2026 (2 weeks)  
**Phase C Completion**: June 24, 2026 (9 weeks)

**Readiness Checklist**:
- [x] Roadmap approved
- [x] Resources allocated
- [x] Phase A detailed (day-by-day)
- [ ] Developer assigned
- [ ] QA plan finalized
- [ ] Fixture data prepared

---

## Summary

**From**: 30% coverage (15 rules) → **To**: 68% coverage (34 rules) in 9 weeks

**Confidence improvement**: 40% CONFIRMED → 50% CONFIRMED

**Accuracy improvement**: 8% FP, 15% FN → 3% FP, 8% FN

**Investment**: ~380 hours, ~9 weeks, 2–3 developers

**ROI**: 19 additional WCAG rules detected automatically, reducing manual audit burden by 38%
