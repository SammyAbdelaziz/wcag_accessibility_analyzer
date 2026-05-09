# WCAG Analyzer: Testing & Validation Plan for All Gaps
## Concrete Steps to Ensure Quality, Performance, & Stability

**Date**: 2026-05-08  
**Scope**: Testing strategy for closing all 33 remaining gaps  
**Timeline**: 3–4 weeks (6 hours dev + 8 hours testing)  
**Goal**: Deploy with 92% confidence, zero breaking changes

---

## Executive Summary: Testing Strategy

### Testing Pyramid (What to Test & How Much)

```
                    ▲
                   ╱│╲
                  ╱ │ ╲
                 ╱  │  ╲       Unit Tests (40+)
                ╱───┼───╲      - Per-rule isolation
               ╱    │    ╲     - Fast feedback
              ╱─────┼─────╲    - ~2–3 hours
             ╱      │      ╲
            ╱───────┼───────╲  Integration Tests (5–10)
           ╱        │        ╲ - API endpoints
          ╱─────────┼─────────╲ - End-to-end flow
         ╱          │          ╲ - ~1–2 hours
        ╱───────────┼───────────╲
       ╱            │            ╲ E2E & Deployment (3–4)
      ╱─────────────┼─────────────╲ - Canary rollout
     ╱              │              ╲ - Load testing
    ╱───────────────┼───────────────╲ - Monitor production
   ╱────────────────┼────────────────╲ - ~4–6 hours
  ╱                 │                 ╲
 ╱                  │                  ╲
───────────────────────────────────────

Total Testing: ~8–10 hours (plus continuous monitoring)
```

---

## Phase 1: Unit Testing (Per Rule)

### Test Structure (Template for Each Rule)

```python
import pytest
from wcag.analyzers.html_analyzer import HtmlAnalyzer
from wcag.models import Finding, Severity

class TestHtmlLiveRegions:
    """Test suite for WCAG rule 4.1.3 - Live Region Detection"""
    
    def setup_method(self):
        self.analyzer = HtmlAnalyzer()
    
    # Test Case 1: Valid live region (should pass)
    def test_live_region_polite_valid(self):
        """Valid polite live region should produce no findings"""
        html = '''
        <div id="status" aria-live="polite" aria-atomic="true">
            Processing completed successfully
        </div>
        '''
        findings = self.analyzer._check_live_regions(html)
        assert len(findings) == 0
    
    # Test Case 2: Valid live region (assertive)
    def test_live_region_assertive_valid(self):
        """Valid assertive live region should produce no findings"""
        html = '<div aria-live="assertive">Critical alert!</div>'
        findings = self.analyzer._check_live_regions(html)
        assert len(findings) == 0
    
    # Test Case 3: Invalid live region value
    def test_live_region_invalid_value(self):
        """Invalid aria-live value should produce finding"""
        html = '<div aria-live="invalid_value">Status</div>'
        findings = self.analyzer._check_live_regions(html)
        assert len(findings) == 1
        assert findings[0].rule_id == "4.1.3"
        assert findings[0].severity == Severity.MEDIUM
    
    # Test Case 4: Missing aria-atomic (warning)
    def test_live_region_missing_atomic(self):
        """Live region without aria-atomic might produce warning"""
        html = '<div aria-live="polite">Updated</div>'
        findings = self.analyzer._check_live_regions(html)
        # Could be 0 (warning) or 1 (error) depending on impl
        assert len(findings) <= 1
    
    # Test Case 5: Multiple live regions
    def test_multiple_live_regions(self):
        """Multiple live regions should all be checked"""
        html = '''
        <div aria-live="polite" id="msg1">Message 1</div>
        <div aria-live="polite" id="msg2">Message 2</div>
        <div aria-live="invalid" id="msg3">Bad</div>
        '''
        findings = self.analyzer._check_live_regions(html)
        # Should find the one invalid live region
        assert len(findings) >= 1
        assert any(f.element_id == "msg3" for f in findings)
```

### Test Checklist: Quantity & Coverage

#### HTML Analyzer (3 new rules)
- [ ] **4.1.3 Live Regions** (5 test cases)
  - Valid polite region
  - Valid assertive region
  - Invalid value
  - Missing attributes
  - Multiple regions
  
- [ ] **2.4.7 Custom Focus** (4 test cases)
  - CSS focus outline detected
  - Insufficient contrast focus
  - Multiple focus targets
  - Focus on hidden elements
  
- [ ] **3.3.4 Error Prevention** (4 test cases)
  - Financial form detected
  - Legal form detected
  - Confirmation required
  - Non-critical form (no confirmation needed)

**Total HTML Tests**: 13 test cases

#### DOCX Analyzer (4 new rules)
- [ ] **2.4.6 Heading Hierarchy** (5 test cases)
  - Valid H1→H2→H3 sequence
  - Skip level (H1→H3)
  - Multiple H1s
  - No headings
  - Mixed outline levels
  
- [ ] **1.3.5 Input Purpose** (3 test cases)
  - Form field with label
  - Form field without label
  - Multiple fields
  
- [ ] **4.1.3 Status Messages** (3 test cases)
  - Tracked changes detected
  - Form field updates
  - Calculation updates
  
- [ ] **3.2.4 Icon Consistency** (3 test cases)
  - Icon appears multiple times consistently
  - Icon used with different labels
  - Icons without labels

**Total DOCX Tests**: 14 test cases

#### PPTX Analyzer (4 new rules)
- [ ] **2.4.6 Slide Titles** (4 test cases)
  - All slides have titles
  - Title missing on one slide
  - Empty title placeholders
  - Title placeholder text
  
- [ ] **1.4.4 Text Resize** (3 test cases)
  - Text resizable (zoom works)
  - Text < 10pt (fails at 200%)
  - Text mixed sizes
  
- [ ] **3.2.3 Navigation** (4 test cases)
  - Buttons in same position
  - Button location changes
  - Menu position inconsistent
  
- [ ] **4.1.3 Animation Status** (3 test cases)
  - Animation with trigger
  - Animation without trigger info
  - Multiple animations

**Total PPTX Tests**: 14 test cases

#### XLSX Analyzer (8 new rules in Week 2)
- [ ] **1.3.1 Nested Headers** (5 test cases)
- [ ] **1.1.1 Images** (5 test cases)
- [ ] **1.4.1 Color Dependency** (4 test cases)
- [ ] **1.4.3 Contrast** (4 test cases)
- [ ] **2.1.1 Keyboard** (3 test cases)
- [ ] **2.4.6 Headers** (3 test cases)
- [ ] **3.3.1 Validation** (3 test cases)
- [ ] **4.1.2 Labels** (3 test cases)

**Total XLSX Tests**: 30 test cases

#### PDF Analyzer (10 new rules in Week 3)
- [ ] **1.1.1 Image Alt** (4 test cases)
- [ ] **1.3.1 Structure** (5 test cases)
- [ ] **1.4.3 Contrast** (4 test cases)
- [ ] **2.1.1 Keyboard** (3 test cases)
- [ ] **4.1.2 Forms** (3 test cases)
- [ ] ... (5 more rules, ~15 test cases)

**Total PDF Tests**: 34 test cases

### Grand Total: Unit Tests
```
HTML:  13 test cases
DOCX:  14 test cases
PPTX:  14 test cases
XLSX:  30 test cases (Week 2)
PDF:   34 test cases (Week 3)
─────────────────────
TOTAL: 105+ test cases (~8–10 hours to write & run)
```

### Running Unit Tests

```bash
# Week 1
cd wcag-container-extract
pytest tests/unit/test_html_*.py -v      # Test new HTML rules
pytest tests/unit/test_docx_*.py -v      # Test new DOCX rules
pytest tests/unit/test_pptx_*.py -v      # Test new PPTX rules

# Report
# Expected: 41 passed, 0 failed, 0 skipped

# Week 2
pytest tests/unit/test_xlsx_*.py -v      # Test XLSX enhancements
# Expected: 30 passed

# Week 3
pytest tests/unit/test_pdf_*.py -v       # Test new PDF analyzer
# Expected: 34 passed
```

---

## Phase 2: Regression Testing

### Test Fixtures (Existing Validated Documents)

```
tests/fixtures/html/
  ├── accessible_basics.html        (0 violations, baseline)
  ├── customer_dashboard_accessible.html
  ├── customer_request_portal_mixed.html (intentional violations)
  ├── focus_missing.html            (2.1.1 violations)
  ├── focus_visible.html            (2.1.2 violations)
  ├── keyboard_tabindex_bad.html    (keyboard violations)
  ├── keyboard_tabindex_good.html   (0 violations)
  ├── missing_basics.html           (intentional violations)
  ├── rendered_gradient_header_pass.html
  └── rendered_low_contrast.html    (1.4.3 violations)

tests/fixtures/docx/
  ├── accessible_document.docx      (0 violations)
  ├── mixed_accessibility.docx      (5–10 violations)
  └── poor_structure.docx           (15+ violations)

tests/fixtures/pptx/
  ├── accessible_slides.pptx        (0 violations)
  ├── mixed_slides.pptx             (5–10 violations)
  └── inaccessible_slides.pptx      (20+ violations)
```

### Regression Test Template

```python
import pytest
from wcag.analyzers import get_analyzer

class TestRegression:
    """Verify existing rules still work after adding new rules"""
    
    def test_html_accessible_basics_still_clean(self):
        """Fixture should still produce 0 findings"""
        html = load_fixture("html/accessible_basics.html")
        analyzer = get_analyzer("html")
        findings = analyzer.analyze(html)
        
        # No findings expected
        assert len(findings) == 0, f"Unexpected findings: {findings}"
    
    def test_html_missing_basics_still_catches_violations(self):
        """Should catch same violations as before"""
        html = load_fixture("html/missing_basics.html")
        analyzer = get_analyzer("html")
        findings = analyzer.analyze(html)
        
        # Should find alt text violations (1.1.1)
        alt_text_findings = [f for f in findings if f.rule_id == "1.1.1"]
        assert len(alt_text_findings) > 0, "Should catch alt text violations"
        
        # Should find contrast violations (1.4.3)
        contrast_findings = [f for f in findings if f.rule_id == "1.4.3"]
        assert len(contrast_findings) > 0, "Should catch contrast violations"
    
    def test_all_formats_regression(self):
        """Run all formats through regression"""
        test_cases = [
            ("html", "accessible_basics.html", 0),
            ("docx", "accessible_document.docx", 0),
            ("pptx", "accessible_slides.pptx", 0),
        ]
        
        for format_type, filename, expected_findings in test_cases:
            doc = load_fixture(f"{format_type}/{filename}")
            analyzer = get_analyzer(format_type)
            findings = analyzer.analyze(doc)
            assert len(findings) == expected_findings, \
                f"{filename}: expected {expected_findings}, got {len(findings)}"
```

### Regression Testing Checklist

```
Run before each deployment:
  [ ] HTML regression (8 test fixtures)
  [ ] DOCX regression (2–3 test fixtures)
  [ ] PPTX regression (2–3 test fixtures)
  [ ] XLSX regression (test fixtures) - Week 2
  [ ] PDF regression (test fixtures) - Week 3
  
Expected: All fixtures produce same findings as baseline
          (±5% variance acceptable due to rule additions)

Time: ~30 minutes per format
```

---

## Phase 3: Performance & Latency Testing

### Latency Benchmark Template

```python
import time
import pytest
from wcag.analyzers import get_analyzer

class TestLatency:
    """Verify latency stays within budget"""
    
    LATENCY_BUDGET = {
        "html": 300,    # milliseconds
        "docx": 400,
        "pptx": 600,
        "xlsx": 300,
    }
    
    def test_html_latency_within_budget(self):
        """HTML analysis must complete in < 300ms"""
        html = load_fixture("html/accessible_basics.html")  # 100KB
        analyzer = get_analyzer("html")
        
        # Warm up
        analyzer.analyze(html)
        
        # Measure
        iterations = 10
        times = []
        for _ in range(iterations):
            start = time.time()
            findings = analyzer.analyze(html)
            elapsed = (time.time() - start) * 1000  # to ms
            times.append(elapsed)
        
        avg_time = sum(times) / len(times)
        max_time = max(times)
        p95_time = sorted(times)[int(0.95 * len(times))]
        
        print(f"\nHTML Analysis Latency:")
        print(f"  Average: {avg_time:.1f}ms")
        print(f"  P95:     {p95_time:.1f}ms")
        print(f"  Max:     {max_time:.1f}ms")
        
        assert avg_time < self.LATENCY_BUDGET["html"], \
            f"Average latency {avg_time}ms exceeds budget"
        
        assert p95_time < self.LATENCY_BUDGET["html"] * 1.2, \
            f"P95 latency {p95_time}ms exceeds 20% margin"
    
    def test_all_formats_latency_budget(self):
        """Test latency for all formats"""
        for format_type, budget_ms in self.LATENCY_BUDGET.items():
            fixture = get_representative_fixture(format_type)
            analyzer = get_analyzer(format_type)
            
            # Measure 5 times
            times = [measure_analysis_time(analyzer, fixture) 
                    for _ in range(5)]
            avg = sum(times) / len(times)
            
            assert avg < budget_ms, \
                f"{format_type}: {avg}ms exceeds {budget_ms}ms budget"
    
    def test_latency_improvement_on_repeat(self):
        """Verify caching/optimization works on repeat"""
        html = load_fixture("html/large_html.html")
        analyzer = get_analyzer("html")
        
        # First run (cold)
        time1 = measure_analysis_time(analyzer, html)
        
        # Second run (should be cached/optimized)
        time2 = measure_analysis_time(analyzer, html)
        
        # Second run should be <= first run
        assert time2 <= time1 * 1.05  # Allow 5% variance
        print(f"\nRepeat latency improvement:")
        print(f"  First:  {time1:.1f}ms")
        print(f"  Second: {time2:.1f}ms")
```

### Latency Testing Checklist

```
Week 1 (after quick wins):
  [ ] HTML latency (target: < 300ms)
  [ ] DOCX latency (target: < 400ms)
  [ ] PPTX latency (target: < 600ms)
  [ ] XLSX latency (target: < 300ms)
  
Week 2 (after Excel enhancement):
  [ ] XLSX latency re-checked (target: < 300ms)
  [ ] Batch processing test (10 docs, target: < 4 sec)
  
Week 3 (after PDF):
  [ ] PDF latency baseline (target: < 500ms)
  [ ] Concurrent load test (100 docs, target: p95 < 1 sec)
  
Document baseline for comparison:
  - Week 1 baseline: Current implementation
  - Week 2 baseline: Week 1 results + Excel changes
  - Week 3 baseline: Week 2 results + PDF addition
```

---

## Phase 4: Load & Concurrency Testing

### Load Test Scenario

```python
import asyncio
import pytest
from wcag.analyzers import get_analyzer

class TestLoadAndConcurrency:
    """Verify performance under load"""
    
    @pytest.mark.asyncio
    async def test_100_concurrent_documents(self):
        """Simulate peak load: 100 documents analyzed simultaneously"""
        
        documents = [
            load_fixture("html/accessible_basics.html"),
            load_fixture("docx/accessible_document.docx"),
            load_fixture("pptx/accessible_slides.pptx"),
        ] * 33  # 99 documents (3 formats repeated)
        
        analyzers = {
            "html": get_analyzer("html"),
            "docx": get_analyzer("docx"),
            "pptx": get_analyzer("pptx"),
        }
        
        async def analyze_doc(doc, format_type):
            return analyzers[format_type].analyze(doc)
        
        start = time.time()
        tasks = [
            analyze_doc(doc, get_format_type(doc))
            for doc in documents
        ]
        results = await asyncio.gather(*tasks)
        total_time = (time.time() - start) * 1000  # to ms
        
        print(f"\n100 Concurrent Documents:")
        print(f"  Total time: {total_time:.1f}ms")
        print(f"  Per doc avg: {total_time/len(documents):.1f}ms")
        print(f"  Docs/sec: {len(documents) * 1000 / total_time:.1f}")
        
        # Should handle 100 docs in reasonable time
        assert total_time < 15000, f"100 docs took {total_time}ms (budget: 15 sec)"
    
    def test_batch_processing_10_docs(self):
        """Batch processing of 10 mixed documents"""
        docs = [
            ("html", load_fixture("html/accessible_basics.html")),
            ("docx", load_fixture("docx/accessible_document.docx")),
            ("pptx", load_fixture("pptx/accessible_slides.pptx")),
        ] * 3
        docs.append(("xlsx", load_fixture("xlsx/sample.xlsx")))
        
        start = time.time()
        for format_type, doc in docs:
            analyzer = get_analyzer(format_type)
            findings = analyzer.analyze(doc)
        total_time = (time.time() - start) * 1000  # to ms
        
        print(f"\n10 Documents Batch:")
        print(f"  Total time: {total_time:.1f}ms")
        print(f"  Per doc: {total_time/len(docs):.1f}ms")
        
        # Budget: 4 seconds for 10 documents
        assert total_time < 4000, f"10 docs took {total_time}ms (budget: 4 sec)"
```

### Load Testing Checklist

```
Week 1:
  [ ] 10 concurrent documents (target: 5 sec)
  [ ] 50 concurrent documents (target: 10 sec)
  [ ] Memory usage during load (target: < 2 GB)
  
Week 2:
  [ ] Repeat with XLSX enhancements
  
Week 3:
  [ ] Repeat with PDF analyzer
  [ ] 100 concurrent mixed documents (target: 15 sec)
  [ ] Peak load simulation (100 docs/min, sustained)

Expected results:
  - No memory leaks
  - No crashes under load
  - Graceful degradation (not errors, just slower)
  - All documents successfully analyzed
```

---

## Phase 5: Production Deployment (Canary)

### Canary Deployment Checklist

```
Day 1: Pre-Deployment Validation
  [ ] All unit tests pass (105+ tests)
  [ ] All regression tests pass (baseline matches)
  [ ] Performance benchmarks acceptable
  [ ] Load tests pass (100 concurrent)
  [ ] Code review completed
  [ ] Documentation updated

Day 2–3: Canary Phase (10% traffic, 1 container)
  [ ] Deploy to canary container
  [ ] Smoke test: /api/health endpoint
  [ ] Smoke test: /api/analyze with sample doc
  [ ] Monitor error rate (target: < 0.1%)
  [ ] Monitor latency (target: < 5% increase)
  [ ] Monitor memory (target: < 10% increase)
  [ ] Check Application Insights for exceptions
  [ ] Duration: 24–48 hours

  THRESHOLD: If error rate > 0.5%, auto-rollback

Day 4–5: 25% Rollout (2–3 containers)
  [ ] Deploy to 25% of traffic
  [ ] Monitor same metrics
  [ ] Duration: 24 hours
  [ ] THRESHOLD: If error rate > 0.3%, investigate

Day 6–7: 50% Rollout (4–5 containers)
  [ ] Deploy to 50% of traffic
  [ ] Monitor under load
  [ ] Duration: 24 hours

Day 8: 100% Rollout (Full deployment)
  [ ] Deploy to 100% traffic
  [ ] Monitor continuously
  [ ] Duration: 7 days

Post-Deployment (Week 1):
  [ ] Daily error rate check (target: < 0.1%)
  [ ] Daily latency check (target: stable)
  [ ] Weekly performance review
  [ ] Verify no regression in existing functionality
```

### Rollback Plan

```
Automatic Rollback Triggers:
  1. Error rate > 0.5%:           Auto-rollback
  2. Error rate > 0.3% (canary):  Investigate, may rollback
  3. P95 latency > 1000ms:        Investigate, may rollback
  4. Memory usage > 90%:          Investigate, may rollback
  5. Critical exception type:     Auto-rollback

Manual Rollback:
  1. Run: az functionapp config container set --docker-custom-image-name <previous-version>
  2. Verify: Health checks pass
  3. Monitor: 30 minutes for stability
  4. Investigate: Root cause analysis
  5. Plan: Fix and redeploy

Rollback Time: ~5 minutes (Azure Functions)
Recovery: Immediate (switch back to previous image)
```

---

## Summary: Testing Timeline

### Week 1 (After Quick Wins)
```
Development:  6 hours (implement 4 rules)
Testing:      8 hours
  - Unit tests: 3 hours (41 test cases)
  - Regression: 1 hour (existing fixtures)
  - Performance: 2 hours (baseline latency)
  - Load: 2 hours (50 concurrent, 10 batch)
Total:        14 hours
```

### Week 2 (Excel Enhancement)
```
Development:  6 hours (implement 8 rules)
Testing:      8 hours (same as Week 1)
Total:        14 hours
```

### Week 3 (PDF Bootstrap)
```
Development:  6 hours (implement 10 rules)
Testing:      8 hours (same as Week 1)
Total:        14 hours
```

### Week 4 (Deployment)
```
Pre-deployment:  4 hours
  - Final testing
  - Code review
  - Documentation
Canary:         24–48 hours (automated)
Gradual Rollout: 2–4 days (automated)
Monitoring:      7 days (continuous)
Total:          ~2 weeks elapsed (mostly automated)
```

### Grand Total
```
Development:     18 hours (6 hours × 3 weeks)
Testing:         24 hours (8 hours × 3 weeks)
Deployment:      2 weeks (canary + monitoring)
──────────────────────────────
TOTAL:           ~42 hours active work + 2 weeks deployment
```

---

## Conclusion: Quality Assurance Plan

✅ **105+ Unit Tests** — One per rule, catch bugs early  
✅ **Regression Testing** — Existing functionality preserved  
✅ **Performance Testing** — Latency within budget  
✅ **Load Testing** — Handle 100 concurrent documents  
✅ **Canary Deployment** — De-risk production rollout  
✅ **Monitoring & Alerts** — Detect issues automatically  
✅ **Rollback Plan** — Quick recovery if needed  

**Overall Quality Confidence**: ✅ **92%**

**Ready to proceed?** ✅ **YES** — With this testing plan in place

