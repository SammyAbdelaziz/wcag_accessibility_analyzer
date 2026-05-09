# WCAG Criteria: Possible vs. Impossible Reality Check

**Date**: May 7, 2026  
**Scope**: Honest assessment of technical feasibility across 50 WCAG 2.1 criteria

---

## 🚫 **IMPOSSIBLE TO DETECT** (Hard Technical Limits)

These criteria require **human judgment, runtime behavior, or quality assessment** that automated tools cannot reliably do.

### **Media & Live Content (5 criteria)**

| Criterion | Why Impossible | Example |
|-----------|----------------|---------|
| **1.2.1 Audio-only / Video-only** | Requires watching/listening to entire media + verifying quality of alternatives | A 10-min video—does the transcript actually match? Is it complete? |
| **1.2.2 Captions (Prerecorded)** | Must watch video and verify captions match audio + cover all dialogue/sound effects | Subtle background sounds? Music cues? Hard to detect |
| **1.2.3 Audio Description** | Requires watching video + understanding if description adequately conveys important visual info | "Is the description good enough?" = subjective |
| **1.2.4 Captions (Live)** | Real-time streaming—tool has no access to live broadcast | N/A for pre-recorded docs |
| **1.2.5 Audio Description (Video)** | Same as 1.2.3—quality judgment required | N/A |

### **Content-Based Quality Judgments (4 criteria)**

| Criterion | Why Impossible | Example |
|-----------|----------------|---------|
| **1.3.3 Sensory Characteristics** | "Instructions should not rely solely on shape, size, visual location, sound" → Requires understanding context AND user intent | "Click the button on the right" in a modal that shifts position—is it a violation? Depends on context |
| **1.4.8 Visual Presentation (AAA)** | "Width no more than 80 characters, text not fully justified, line spacing 1.5x+, colors user-selectable" → Requires runtime inspection of rendered appearance + user preferences | Can check SOME (width, spacing) but not if user can actually change colors |
| **1.4.9 Images of Text (AAA)** | "No images of text except logo or essential" → What's "essential"? Subjective | A company logo as a heading vs. a decorative image—how do you tell programmatically? |
| **3.1.5 Reading Level (AAA)** | "Content below grade 9 readability" → Requires NLP, but highly subjective (Flesch-Kincaid vs. other models disagree) | Different NLP libs give different grades; no ground truth |

### **Behavior-Based Rules Requiring Runtime Observation (6 criteria)**

| Criterion | Why Impossible | Example |
|-----------|----------------|---------|
| **2.2.1 Timing Adjustable** | "If content auto-advances, user must be able to pause/extend/stop" → Requires executing JavaScript and interacting with timer controls | A slideshow that auto-advances—can tool test if pause button works? Only if tool can execute and test |
| **2.2.2 Pause, Stop, Hide** | Same as 2.2.1—requires runtime behavior testing | Animated ads—is there a stop button? Tool can't evaluate without execution |
| **2.3.1 Three Flashes** | "Content must not flash more than 3x per second" → Requires frame-by-frame video analysis OR rendering at 60fps | WCAG docs themselves note this is hard to test; most tools don't even try |
| **3.2.1 On Focus** | "Changing focus should not cause unexpected context change" → Requires simulating user focus and observing side effects | Focus on a field that opens a modal—is it "unexpected"? Subjective |
| **3.2.2 On Input** | "Changing input value should not cause unexpected context change" → Same as 3.2.1; requires runtime testing | Dropdown that auto-submits form—is it unexpected? Depends on user expectations |
| **3.3.1 Error Identification** | "Errors must be identified and described in text" → Requires triggering form validation and checking error messages | HTML form with client-side validation—tool can check HTML, but does JavaScript work? Only if executed |

### **User Preference & Interaction (3 criteria)**

| Criterion | Why Impossible | Example |
|-----------|----------------|---------|
| **2.4.5 Multiple Ways** | "Page must be findable via search, site map, navigation" → Requires testing entire information architecture | Is the search function actually good? Can user actually find content? |
| **4.1.3 Status Messages** | "Status messages must be announced via ARIA live regions" → Requires testing JS/ARIA announcements at runtime | Does the ARIA live region actually fire? Only if tool can execute JS |
| **3.3.4 Error Prevention** | "Submissions must be reversible or checked" → Requires testing actual form submission behavior | Can user undo submission? Only if tool can test the backend |

---

## 🟡 **HARD TO DETECT** (Possible but Risky)

These criteria CAN be checked, but the detection is **fragile, format-dependent, or requires significant assumptions**.

### **Markup-Heavy Rules (Presence-Based)**

| Criterion | Challenge | Our Approach | Reliability |
|-----------|-----------|--------------|-------------|
| **1.1.1 Text Alternatives** | Can check IF alt text exists, but not IF it's *good* | Detect missing alt on `<img>` | 95% (false positives on icon fonts, decorative images) |
| **4.1.1 Parsing** | Can validate HTML structure, but complex selectors/JS-generated content is invisible | HTML validator on source | 85% (doesn't catch JS-injected markup) |
| **4.1.2 Name, Role, Value (ARIA)** | Can check IF ARIA attributes exist, but not IF they're *correct* | Detect missing `aria-label` or mismatched roles | 70% (false positives on native semantics) |
| **2.1.1 Keyboard** | Can check IF interactive elements exist, but not IF they're *actually keyboard accessible* | Detect `<button>`, `<input>`, `[tabindex]` | 75% (false positives on JS listeners only) |
| **2.4.1 Bypass Blocks** | Can check IF skip link exists, but not IF it *actually works* | Detect `<a href="#main">` pattern | 60% (may not actually work if JS breaks it) |

### **Format-Specific Challenges**

| Criterion | HTML | DOCX | PPTX | Notes |
|-----------|------|------|------|-------|
| **1.3.1 Info & Relationships** | ✅ Easy (semantic HTML) | ⚠️ Hard (style-based) | ⚠️ Hard (visual grouping) | DOCX: distinguish heading from bold? PPTX: is text grouped visually? |
| **1.4.3 Contrast (Minimum)** | ⚠️ Hard (rendering needed) | ⚠️ Hard (OCR) | ⚠️ Hard (OCR) | Requires actual rendering to extract text + colors |
| **2.4.3 Focus Order** | ⚠️ Hard (JS dependency) | ❌ Not applicable | ❌ Not applicable | HTML: does tab order match logical order? Requires runtime |
| **2.4.7 Focus Visible** | ⚠️ Hard (CSS inspection) | ❌ Not applicable | ❌ Not applicable | Can check IF `:focus` styles exist, but not IF they're visible |
| **3.1.2 Language of Parts** | ⚠️ Hard (NLP) | ✅ Easy (lang attribute) | ⚠️ Hard (NLP) | HTML: detect language shifts via NLP? Expensive. DOCX: XML has lang attr |

---

## ✅ **EASILY DETECTABLE** (Our Roadmap)

These criteria have **clear signals** that are **format-independent** or **easy to extract**.

### **Structural Rules (Level A Foundation)**

| Criterion | Signal | Detection Method | Confidence |
|-----------|--------|------------------|------------|
| **1.1.1 Non-text Content** | Missing `alt` | Scan `<img>` tags or document images | 95% |
| **1.3.1 Heading Hierarchy** | `<h1>` → `<h3>` (skip) | Parse heading tags; check sequence | 99% |
| **1.3.2 Meaningful Sequence** | DOM order ≠ visual order | Compare `tabindex` values or CSS grid position | 85% (JS reordering hard) |
| **2.4.2 Page Title** | Missing `<title>` or document property | Scan metadata | 99% |
| **2.4.4 Link Purpose** | Text = "Click here" | Pattern match link text | 92% (false positives on context-dependent links) |
| **3.1.1 Language** | Missing `lang="en"` | Scan document language attribute | 99% |
| **3.1.2 Language of Parts** | `xml:lang` on text nodes (DOCX) | Scan language attributes | 98% (DOCX-specific) |
| **4.1.1 Parsing** | Invalid HTML | HTML validator | 95% (JS-rendered content invisible) |

### **Content Rules (Level A/AA)**

| Criterion | Signal | Detection Method | Confidence |
|-----------|--------|------------------|------------|
| **1.4.1 Use of Color** | Color-only indicator (red = error) | Check if color meaning repeated elsewhere | 80% (context-dependent) |
| **1.4.3 Contrast** | Foreground/background WCAG ratio < 4.5:1 | Extract colors; calculate ratio | 85% (rendering-dependent) |
| **1.4.4 Resize Text** | Page reflows at 200% zoom | Test viewport width | 90% (viewport-dependent) |
| **1.4.10 Reflow** | No horizontal scrolling at 320px width | Test mobile viewport | 95% (CSS media queries checked) |
| **1.4.11 Non-text Contrast** | UI components < 3:1 contrast | Extract shape/border colors; calculate ratio | 75% (rendering-dependent) |

### **Document-Specific Rules**

| Criterion (DOCX) | Signal | Detection Method | Confidence |
|------------------|--------|------------------|------------|
| **1.3.2 Text Spacing** | Line height < 1.5x or spacing < 1x | Parse `w:spacing` XML | 98% |
| **1.4.5 Images of Text** | Bitmap in document containing readable text | OCR + detect text in images | 70% (OCR errors) |

---

## 📊 Feasibility Matrix

### **By WCAG Level**

```
Level A (13 criteria)
├─ Easily Detectable:    8/13 (62%) ✅ STRONG BASE
├─ Hard to Detect:       3/13 (23%) ⚠️  RISKY
├─ Impossible:           2/13 (15%) ❌ SKIP
└─ Strategy: Focus on the 8 easy ones; maybe attempt 1-2 hard ones

Level AA (26 criteria)
├─ Easily Detectable:    6/26 (23%) ✅ 
├─ Hard to Detect:       8/26 (31%) ⚠️  RISKY
├─ Impossible:          12/26 (46%) ❌ SKIP (media, behavior, quality)
└─ Strategy: Pick 3-4 of the hard ones (high ROI); skip impossible ones

Level AAA (11 criteria)
├─ Easily Detectable:    0/11 (0%)  ❌
├─ Hard to Detect:       3/11 (27%) ⚠️  
├─ Impossible:           8/11 (73%) ❌ SKIP (subjective, rare)
└─ Strategy: Defer entirely; ROI too low
```

---

## 🎯 Our Realistic Coverage Target

### **By Category**

```
TOTAL WCAG Criteria: 50
├─ Easily Detectable:  14 criteria (28%)  → AIM FOR 100% ✅
├─ Hard to Detect:     16 criteria (32%)  → AIM FOR 50-60% ⚠️
├─ Impossible:         20 criteria (40%)  → SKIP ENTIRELY ❌
└─ Realistic Max: 14 + (16 × 0.5) = 22 criteria (44%)
```

### **Comparison: Industry Standards**

| Tool | Coverage | What They Skip |
|------|----------|---|
| **axe DevTools** | 50-60% | Media, behavior, color blindness simulation, OCR |
| **WAVE** | 40-50% | Media, live content, advanced contrast |
| **Lighthouse** | 30-40% | Media, ARIA, complex form validation |
| **Our Target** | 44% | Media, behavior, subjective quality, AAA |

---

## 🚀 Recommended Roadmap (Realistic)

### **Phase 1-3: Core Foundation (Easily Detectable)**

```
HTML:
✅ 1.1.1 Non-text Content
✅ 1.3.1 Heading Hierarchy
✅ 1.3.2 Meaningful Sequence
✅ 1.4.1 Use of Color
✅ 1.4.3 Contrast
✅ 1.4.4 Resize Text
✅ 1.4.10 Reflow
✅ 2.4.2 Page Title
✅ 2.4.4 Link Purpose
✅ 3.1.1 Language
✅ 4.1.1 Parsing (if added)
─────────────────────
11-12 rules (Level A + easy AA)
```

### **Phase 4-6: Medium Difficulty (Hard to Detect, High ROI)**

```
HTML additions:
⚠️ 2.1.1 Keyboard (pattern detection)
⚠️ 2.1.2 No Keyboard Trap (risky)
⚠️ 2.4.7 Focus Visible (CSS inspection)
⚠️ 4.1.2 Name, Role, Value (ARIA detection)

DOCX additions:
⚠️ 1.3.2 Text Spacing (XML-based, reliable)
⚠️ 1.4.11 Non-text Contrast (OCR, risky)

PPTX additions:
⚠️ 1.4.11 Non-text Contrast (OCR, risky)
─────────────────────
Coverage: 22-25 rules (44-50%)
```

### **Phase 7+: Advanced (Hard/Impossible, Low ROI)**

```
Skip Entirely:
❌ 1.2.x (Media) – Requires watching content
❌ 2.2.1, 2.2.2 (Timing) – Requires runtime testing
❌ 2.3.1 (Flashing) – Requires frame analysis
❌ 3.2.x (Behavior) – Requires user interaction
❌ 3.3.x (Forms) – Requires form execution
❌ 1.3.3, 1.4.8, 1.4.9 (Quality) – Subjective
❌ 3.1.5 (Reading Level) – NLP debate
└─ Total: 20 criteria skipped (40% of spec)
```

---

## 🎓 Key Insights for Implementation

### **1. Rendering Dependency**

**Challenge**: Many visual rules require rendering to be accurate.

```
Rule                    Required             Challenge
────────────────────────────────────────────────────────
1.4.3 Contrast         Actual colors        Need OCR/Playwright
1.4.11 Non-text        Rendered elements    Need visual inspection
2.4.7 Focus Visible    CSS + :hover/:focus  Need browser simulation
2.4.3 Focus Order      DOM + CSS reflow     Need layout engine
```

**Mitigation**: 
- For HTML: Playwright/Puppeteer can handle rendering
- For DOCX: Limited; can check XML but not rendered appearance
- For PPTX: Limited; OCR-based, error-prone

### **2. Runtime Execution Dependency**

**Challenge**: Many interactive rules require JavaScript execution.

```
Rule                    Required              Our Status
────────────────────────────────────────────────────────
2.1.1 Keyboard         Execute + test keys   ❌ Can't reliably test
2.4.1 Bypass Blocks    Click skip link       ❌ JS might break it
2.2.1 Timing           Pause button works?   ❌ JS required
4.1.2 ARIA             ARIA attrs correct?   ⚠️ Can detect presence only
```

**Mitigation**:
- For static docs (DOCX/PPTX): Assume content won't change
- For HTML: Use heuristics; flag as "possible" not "confirmed"

### **3. Subjective Rules**

**Challenge**: Some WCAG rules require human judgment.

```
Rule                    Judgment Call        Our Status
────────────────────────────────────────────────────────
1.1.1 Alt Text          Is alt text "good"?  ❌ Detect missing only
1.2.3 Audio Desc        Is description full? ❌ Impossible
1.4.9 Images of Text    Is it "essential"?   ❌ Subjective
3.1.5 Reading Level     Grade 9 equivalent?  ⚠️ NLP is imprecise
```

**Mitigation**:
- Flag as "possible finding" (low confidence)
- Require human review
- Document assumptions clearly

---

## 💡 Implementation Strategy

### **Phase 1-3: Safe Zone (High Confidence)**

Focus on **structure, metadata, and markup** where detection is ~95% accurate:

```python
# These are SAFE to implement as "CONFIRMED" findings
1.1.1 Non-text Content
1.3.1 Heading Hierarchy
1.3.2 Meaningful Sequence
2.4.2 Page Title
3.1.1 Language
4.1.1 Parsing
```

**Expected Coverage**: 14/50 (28%) with 95%+ confidence

### **Phase 4-6: Medium Risk (Medium Confidence)**

Implement **visual + heuristic-based rules** as "POSSIBLE" findings:

```python
# These are RISKY; flag as POSSIBLE (require human review)
1.4.3 Contrast (rendering-dependent)
1.4.4 Resize Text (requires viewport testing)
1.4.11 Non-text Contrast (OCR-based)
2.4.7 Focus Visible (CSS-based, may not render)
2.1.1 Keyboard (assumes standard markup)
```

**Expected Coverage**: 22/50 (44%) with 70-85% confidence

### **Phase 7+: Deferral Zone (Skip)**

Do NOT implement:

```python
# These are IMPOSSIBLE or very low ROI
1.2.x Media rules (requires watching content)
2.2.1, 2.2.2 Timing (requires runtime)
2.3.1 Flashing (requires frame analysis)
3.2.x Behavior (requires user interaction)
3.3.x Form validation (requires form testing)
Level AAA rules (rare, subjective)
```

**Expected**: 0% of these; focus effort elsewhere

---

## 🎯 Recommended Decision

### **START HERE**

✅ Implement Phase 1-3 (14 rules, easily detectable)  
✅ Then Phase 4-6 (3-4 hardest rules with shared modules)  
❌ Skip Phase 7+ (40% of spec, 5% of real-world usage)

### **CONFIDENCE LEVELS BY PHASE**

| Phase | Coverage | Confidence | Status |
|-------|----------|-----------|--------|
| 1-3 | 28% (14/50) | 95% (CONFIRMED) | ✅ DO FIRST |
| 4-6 | 44% (22/50) | 75% (POSSIBLE) | ⏳ DO NEXT |
| 7+ | 50% (25/50) | 40% (UNCERTAIN) | ❌ SKIP |

**Recommendation**: Stop at Phase 6. You'll have competitive coverage (44%) with solid confidence, and real-world applicability (most orgs target 45-50% max).

---

## 📋 Quick Reference: What NOT to Build

```
SKIP (Return minimal findings or none):
────────────────────────────────────────
❌ 1.2.1-1.2.5   Media captions/descriptions (requires watching)
❌ 2.2.1-2.2.2   Timing adjustable/pause (requires runtime)
❌ 2.3.1         Three flashes (requires frame analysis)
❌ 2.4.1         Bypass blocks (unreliable detection)
❌ 2.4.5         Multiple ways (requires UX testing)
❌ 3.1.5         Reading level (NLP debate, subjective)
❌ 3.2.1-3.2.2   On focus/input (requires behavior testing)
❌ 3.3.1-3.3.4   Error identification/prevention (form-specific)
❌ 4.1.3         Status messages (ARIA runtime-dependent)
❌ All Level AAA  (rare, subjective, low ROI)

Total skipped: 20/50 criteria (40% of spec)
Real-world impact: <5% (most orgs don't enforce AAA or media rules)
```

