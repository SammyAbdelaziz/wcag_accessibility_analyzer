# WCAG Coverage Reality (Demo Slide)

## Where We Are Today
- Live analyzer now supports: DOCX, PPTX, HTML, PDF, XLSX
- Implemented in code: 45 WCAG criteria
- Coverage math:
  - 45/86 of full WCAG 2.2 (A+AA+AAA) = 52%
  - 45/56 of WCAG 2.2 A/AA = 80%
  - 45/51 of practical A/AA (excluding time-based media 1.2.x) = 88%

## Comparison: Our Analyzer vs Microsoft Accessibility Tools
- Microsoft Office Accessibility Checker (Word/PowerPoint/Excel):
  - Strong in-editor guidance for authors while they edit
  - Great for manual authoring workflows
  - Not designed as a JSON-first backend API for orchestration
- Our analyzer:
  - API-first, evidence-backed findings, confidence tiers, remediation IDs
  - Better for Copilot orchestration, automation, batch processing, and re-analysis loops
  - Includes cross-format backend consistency and remediation workflow alignment
- Positioning:
  - These are complementary, not mutually exclusive
  - Office checker helps authoring; our analyzer helps scalable automation and remediation tracking

## What Is Not Fully Covered Yet
- Technically coverable next:
  - 2.4.12, 2.4.13 (advanced focus appearance)
  - 2.5.1 (complex pointer gestures)
  - 3.3.3, 3.3.4 (error suggestion/prevention depth)
- Partially automatable + often human-in-loop:
  - 1.2.1-1.2.5 (media: captions, transcripts, audio description)

## Why Not Implemented Yet
- Prioritized highest-frequency, deterministic document checks first
- Kept latency and deployment complexity low for production readiness
- Needed stronger fixture sets for advanced interaction/media scenarios

## Practical Analysis Cutoff (Recommendation)
- Cutoff decision: Shift primary investment to remediation now
- Why this is reasonable now:
  - Practical A/AA coverage is already high for your target workflow
  - Remaining gaps are mostly high-complexity runtime/media checks with lower near-term ROI
  - Additional browser interaction harness work increases engineering complexity substantially
- Continue analysis only for targeted, high-ROI increments:
  - Add one or two missing criteria only if a customer use case requires them immediately

## Business Value of Next Phase
- Better assurance for dynamic web app interactions
- Better compliance confidence for form-heavy and touch-heavy workflows
- Better support for media-rich experiences

## Reliability Statement
- High confidence for implemented rules and supported formats
- Confirmed findings are fix-now; possible findings are review-first

## Format Risk Framing (What May Be Missed)
- DOCX/PPTX: Low miss risk for structural/metadata checks; medium miss risk for semantic quality and visual-context edge cases
- HTML: Low-to-medium miss risk for static and many rendered checks; higher for deep dynamic interaction journeys
- PDF/XLSX: Currently functional and routed in production; medium miss risk for advanced/complex document patterns
- Rule of thumb for demos: "High confidence on deterministic structure checks, review-first on heuristic/semantic checks"

---

## Speaker Notes (60-90 seconds)
- "We are strong on practical A/AA checks users hit most: structure, titles, language, alt text, contrast, links, and form naming."
- "On strict WCAG math we are 52% of all criteria, but that includes AAA and media-heavy criteria that are not typical for document-first automation."
- "For A/AA, we are at 80%; for practical A/AA excluding time-based media, we are at 88%."
- "Remaining gaps are mostly advanced runtime behavior and media checks, which are technically feasible but higher complexity and lower near-term ROI."
- "Our recommendation is to pivot to remediation now and only add targeted analysis criteria when tied to concrete client scenarios."

---

## A, AA, AAA (Simple Explanation)
- A: Minimum accessibility baseline (must-have blockers)
- AA: Strong standard used by most organizations and regulations
- AAA: Highest, most stringent level; excellent target, but often not required across all content

### What "AAA" Means in Practice
- AAA is not "better A"; it is a stricter layer on top of A and AA
- Many AAA criteria are difficult to satisfy universally for all pages/content
- Most real-world compliance programs target AA; AAA is applied selectively where feasible
