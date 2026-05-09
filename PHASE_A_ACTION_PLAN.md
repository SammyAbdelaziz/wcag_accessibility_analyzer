# WCAG Rule Expansion: One-Page Action Plan

**Status**: Current 30% coverage (15 rules) → Goal 68% coverage (34 rules) in 9 weeks

---

## The Opportunity

**Right Now**:
- 15/50 WCAG rules checked (30%)
- 6 CONFIRMED (high-confidence), 9 POSSIBLE (medium-confidence)
- ~8% false positive rate (goal: <3%)
- ~15% false negative rate (goal: <8%)

**After Phase A** (2 weeks):
- 23/50 WCAG rules (46%) — +8 rules
- 12 CONFIRMED, 11 POSSIBLE (52% high-confidence)
- ~5% false positive rate
- ~12% false negative rate

**After Phase C** (9 weeks total):
- 34/50 WCAG rules (68%) — +19 rules
- 16 CONFIRMED, 18 POSSIBLE (50% high-confidence) ✅
- ~3% false positive rate ✅
- ~8% false negative rate ✅

---

## Phase A: Quick Wins (2 Weeks)

### 8 Rules to Implement

| # | Rule | WCAG | Effort | Day | Confidence |
|---|------|------|--------|-----|------------|
| 1 | Text Spacing | 1.4.12 | 1–2d | Mon–Tue | ✅ CONFIRMED |
| 2 | Alt Text Quality | 1.1.1 | 2d | Wed | ⚠️ POSSIBLE |
| 3 | Pseudo-lists | 1.3.1 | 1d | Thu | ✅ CONFIRMED |
| 4 | Keyboard Indicators | 2.1.1 | 2d | Fri | ⚠️ POSSIBLE |
| 5 | Form Field Labels | 4.1.2 | 2d | Mon (W2) | ⚠️ POSSIBLE |
| 6 | Table Header Scopes | 1.3.1 | 2d | Tue (W2) | ⚠️ POSSIBLE |
| 7 | XML Parsing | 4.1.1 | 1d | Wed (W2) | ✅ CONFIRMED |
| 8 | Decorative Markup | 1.1.1 | 1d | Thu (W2) | ✅ CONFIRMED |

**Total**: 80 hours development, 20 hours testing/review = 100 hours

**Files to Modify**:
- `wcag/analyzers/docx_analyzer.py` (add 8 rule methods)
- `wcag/analyzers/pptx_analyzer.py` (add 5 rule methods)
- `tests/test_analysis_regression.py` (add 16–19 tests)

**Expected**: 23/50 rules (46% coverage), 31 tests (100% passing)

---

## Phase B & C: Solid Gains + Foundation (7 Weeks)

### Phase B (3 Weeks): +6 Rules
- Multimedia captions (1.2.1, 1.2.2)
- Abbreviations (3.1.4)
- Focus order (2.4.3)
- Context changes (3.2.1)
- Control name/role/value (4.1.2 advanced)
- Multiple ways navigation (2.4.5)

**Target**: 29/50 (58%)

### Phase C (4 Weeks): +5 Rules
- Graphics contrast (1.4.11)
- Complex table scopes (1.3.1 advanced)
- Reflow (1.4.10)
- Focus indicators (2.4.7)
- Form error messaging (3.3.1)

**Target**: 34/50 (68%) ✅

---

## Key Success Factors

### 1. Leverage Existing Infrastructure
All Phase A rules reuse:
- ✅ XML parsing (lxml already loaded)
- ✅ Object model normalizers (DocxNormalizer exists)
- ✅ Finding schema (already standardized)
- ✅ Test patterns (21 existing tests as template)

### 2. Proven Patterns
Use 3 patterns consistently:
1. **XML-Direct** (1.4.12, 1.3.1 pseudo-lists, 4.1.1) → CONFIRMED
2. **Heuristic** (1.1.1 alt quality, 2.1.1 keyboard) → POSSIBLE
3. **Object Model** (existing; extend as needed) → CONFIRMED

### 3. Performance Stays <200ms/doc
- Text Spacing: ~10ms
- Alt Text Quality: ~5ms
- Pseudo-lists: ~8ms
- Other rules: <10ms each
- Margin: 50ms+ spare capacity

### 4. Test Coverage (No Regression)
- 8 new rules × 2–3 tests each = 16–24 tests
- Total: 23 existing + ~19 new = 42 tests
- Expected: <1s full suite execution

---

## Resources Required

### Development
- **Effort**: 80 hours Phase A (2 weeks), 260 hours B+C (7 weeks)
- **Team**: 1 experienced developer OR 2 developers working in parallel
- **Dependencies**: Python 3.10+, lxml, python-docx (existing), optionally python-pptx

### QA/Testing
- **Fixture prep**: 8–10 test documents (1–2 hours)
- **Test development**: ~20 hours (testing follows code)
- **Regression**: 2–3 hours per phase validation

### Documentation (Included in This Pack)
- ✅ WCAG Coverage Acceleration Roadmap
- ✅ Executive Summary
- ✅ Phase A Implementation Guide (detailed day-by-day)
- ✅ Phase A Developer Cheat Sheet (code templates)
- ✅ Visual Summary (charts, timelines)

---

## Decision: Should You Start Phase A?

### YES, if:
- ✅ You want 46% coverage in 2 weeks (realistic)
- ✅ Performance must stay <150ms (achievable)
- ✅ False positive rate must be <5% (target: 5%)
- ✅ You have 1–2 developers available
- ✅ You can follow the provided patterns

### MAYBE, if:
- ⚠️ You need 100% coverage (68% is maximum realistic for static analysis)
- ⚠️ You want all rules to be CONFIRMED (heuristics are necessary for 50% of rules)
- ⚠️ You have <60 hours available (Phase A needs 100 hours)

### NO, if:
- ❌ You need rendering/runtime analysis (outside scope)
- ❌ You need ML-based detection (future phase)
- ❌ You have 0 developers available

---

## Next Steps (This Week)

### Today (May 6)
1. **Review** this document + WCAG_EXPANSION_EXECUTIVE_SUMMARY.md
2. **Approve** Phase A scope (8 rules, 2 weeks)
3. **Allocate** 1–2 developers

### Tomorrow (May 7)
1. **Prepare** test fixtures (8 DOCX, 8 PPTX files)
2. **Review** PHASE_A_DEVELOPER_CHEAT_SHEET.md with assigned dev(s)
3. **Schedule** daily standups (15 min, same time each day)

### Monday, May 13 (Phase A Kick-Off)
1. **Day 1–2**: Text Spacing (1.4.12)
2. **Daily**: Code review + testing
3. **Week 2**: Remaining 7 rules + full test suite

### May 20 (Phase A Complete)
- 23/50 rules ✅
- 31 tests passing ✅
- <150ms performance ✅
- Ready for Phase B

---

## Success Metrics

| Metric | Target | Current |
|--------|--------|---------|
| **Rules Covered** | 23/50 (46%) | 15/50 (30%) |
| **CONFIRMED %** | 52% | 40% |
| **False Positive** | <5% | 8% |
| **False Negative** | <12% | 15% |
| **Tests Passing** | 31/31 | 23/23 |
| **Performance** | <150ms | <100ms |
| **Dev Time** | 80h | — |

---

## Files in This Package

| File | Purpose | Audience |
|------|---------|----------|
| **WCAG_COVERAGE_ACCELERATION_ROADMAP.md** | 3-phase strategy, all 19 rules | Decision makers |
| **WCAG_EXPANSION_EXECUTIVE_SUMMARY.md** | Business case, ROI, timeline | Leadership |
| **WCAG_COVERAGE_VISUAL_SUMMARY.md** | Charts, before/after, ROI analysis | Stakeholders |
| **PHASE_A_IMPLEMENTATION_GUIDE.md** | Day-by-day detailed tasks | Developers |
| **PHASE_A_DEVELOPER_CHEAT_SHEET.md** | Code templates, patterns, tips | Developers |
| **PHASE_A_ACTION_PLAN.md** | This file — quick reference | Everyone |

---

## Decision Required

**Question**: Approve Phase A (2 weeks, 80 hours, 23/50 coverage)?

**Options**:
1. ✅ **YES** — Start Monday, May 13 (or ASAP)
2. ⏸️ **LATER** — Schedule for June (give date)
3. ❌ **NO** — Don't proceed (give reason)

---

## Contact

- **Questions**: Review PHASE_A_IMPLEMENTATION_GUIDE.md (detailed breakdown)
- **Code help**: See PHASE_A_DEVELOPER_CHEAT_SHEET.md (templates + patterns)
- **Business case**: See WCAG_EXPANSION_EXECUTIVE_SUMMARY.md (ROI + timeline)
- **Roadmap**: See WCAG_COVERAGE_ACCELERATION_ROADMAP.md (all 3 phases)

---

## Summary

**From**: 30% coverage (15 rules), 8% FP rate  
**To** (9 weeks): 68% coverage (34 rules), 3% FP rate  
**Phase A** (2 weeks): 46% coverage (23 rules), 5% FP rate  

**Investment**: ~300 hours total (80h Phase A)  
**ROI**: 19 additional WCAG rules, reducing manual audit burden by 38%  
**Risk**: LOW (leverages existing code, proven patterns)  
**Timeline**: Ready in 9 weeks, Phase A complete May 20  

---

**Status**: ✅ Ready to execute  
**Recommendation**: START PHASE A (2 weeks, quick wins, low risk)
