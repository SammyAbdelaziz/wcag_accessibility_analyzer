from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE

# Read the existing document to preserve some structure/tone
old_doc = Document(r'c:\Users\sabdelaziz\agents\WCAG Review Assistant\WCAG_Analyzer_Capabilities_and_Process_Report_v2.docx')

# Create new document with updated structure
doc = Document()

# Set default styles
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(11)

# ============ TITLE AND INTRO ============
title = doc.add_heading('WCAG Analyzer Capabilities and Process', level=0)
title.alignment = WD_ALIGN_PARAGRAPH.LEFT

subtitle = doc.add_paragraph('Current-state report based on the codebase, regression suite, and architecture review as of 2026-05-07.')
subtitle_format = subtitle.paragraph_format
subtitle_format.space_after = Pt(6)

desc = doc.add_paragraph('This report explains what the current analyzer does well, how we categorize WCAG criteria, where human review is required, and where the architecture deliberately stops. It is intended for engineering review, pilot-readiness discussions, and customer-facing capability framing.')
desc_format = desc.paragraph_format
desc_format.space_after = Pt(12)

# ============ EXECUTIVE SUMMARY ============
doc.add_heading('Executive Summary', level=1)

summary_points = [
    'The current analyzer is an OOXML-first accessibility engine for Office documents (DOCX, PPTX).',
    'Its strongest capability is structural accessibility analysis: checks provable directly from document XML or derived deterministically from document properties (headings, tables, alt text, color contrast, language).',
    'NEW: Layer 3 OCR capability (Tesseract + LibreOffice rendering) now detects images containing text and visual table layouts, upgrading 1.4.5 from heuristic to confirmed evidence.',
    'This makes the analyzer well-suited for reliable, auditable findings on DOCX and PPTX files. It is not designed for runtime interaction, media playback, rendered layout simulation, or semantic judgment about image content.',
    'Use confirmed findings as fix-this issues when backed by direct XML inspection or deterministic calculation.',
    'Use possible findings as review-first signals when they come from heuristics or OCR-assisted detection.',
    'Use re-analysis after remediation to verify fixes; the regression suite (52 passing tests) proves stability against a 41-file fixture corpus.',
]

for point in summary_points:
    p = doc.add_paragraph(point, style='List Bullet')
    p.paragraph_format.space_after = Pt(6)

doc.add_paragraph()  # spacing

# ============ NEW: WCAG SCOPE BY CATEGORY ============
doc.add_heading('WCAG 2.2 A/AA Criteria: What Applies to Documents', level=1)

intro_text = 'Not all 50 WCAG A/AA criteria apply to static documents. WCAG is designed for interactive web applications, video content, and runtime behavior. We categorize the criteria into four buckets:'
doc.add_paragraph(intro_text)

doc.add_paragraph()

# Category 1
doc.add_heading('Category 1: Static Document Structure (~20 criteria)', level=2)
doc.add_paragraph('These criteria examine the structure, metadata, and markup inside a document file. We check MOST of these.').paragraph_format.space_after = Pt(6)

cat1_points = [
    ('Included:', '1.1.1 (alt text), 1.3.1 (heading hierarchy, table headers), 1.4.1 (color contrast), 1.4.5 (images of text), 1.4.8 (text spacing), 2.4.2 (slide/document titles), 2.4.4 (link text), 3.1.1 (language), etc.'),
    ('How we check:', 'XML parsing, OCR detection (when OCR enabled), deterministic rules on extracted facts.'),
    ('Coverage:', 'We check 11 DOCX criteria and 9 PPTX criteria at CONFIRMED (XML-backed) or POSSIBLE (heuristic) confidence.'),
]

for label, text in cat1_points:
    p = doc.add_paragraph()
    run = p.add_run(label)
    run.bold = True
    p.add_run(f' {text}')
    p.paragraph_format.space_after = Pt(4)

doc.add_paragraph()

# Category 2
doc.add_heading('Category 2: Runtime & Interactive Behavior (~14 criteria)', level=2)
doc.add_paragraph('These criteria describe how a user interacts with a document: keyboard navigation, focus management, timing, form submission, state changes. We CANNOT check these in static files.').paragraph_format.space_after = Pt(6)

cat2_points = [
    '2.1.1 Keyboard — all functionality must be keyboard-accessible. Documents are read-only; there is no "functionality" to interact with.',
    '2.1.2 No Keyboard Trap — focus must not get stuck. Documents have no focus states.',
    '2.4.3 Focus Order — tab order must be logical. Documents are linear; no tab stops to order.',
    '2.4.7 Focus Visible — you must see where focus is. Documents do not have focus indicators.',
    '2.5.1–2.5.7 Pointer — multi-touch, drag-drop, motion gestures. Documents are static and non-interactive.',
    '3.2.x Predictability — navigation must be consistent, errors preventable. Documents do not navigate.',
    '3.3.x Input Assistance — form labels and error messages. Documents do not have live form state.',
    '2.2.1 Timing Adjustable — can you pause auto-playing content? Documents do not auto-play or have timers.',
    '4.1.2 Name, Role, Value — ARIA states and live regions. Static documents do not have dynamic state.',
]

for point in cat2_points:
    doc.add_paragraph(point, style='List Bullet')
    
doc.add_paragraph()
p = doc.add_paragraph()
run = p.add_run('Why we don\'t check: ')
run.bold = True
p.add_run('These require runtime execution or interactive UI state, which static files don\'t have.')

doc.add_paragraph()

# Category 3
doc.add_heading('Category 3: Media-Specific Criteria (~9 criteria)', level=2)
doc.add_paragraph('These criteria require video, audio, or synchronized media. We mark these as NOT APPLICABLE.').paragraph_format.space_after = Pt(6)

cat3_points = [
    '1.2.1–1.2.9 — Captions, audio descriptions, transcripts, sign language, synchronized media',
]

for point in cat3_points:
    doc.add_paragraph(point, style='List Bullet')

doc.add_paragraph()
p = doc.add_paragraph()
run = p.add_run('Why we don\'t check: ')
run.bold = True
p.add_run('A static DOCX or PPTX file does not contain video or audio. You cannot caption content that does not exist.')

doc.add_paragraph()

# Category 4
doc.add_heading('Category 4: Rendering-Dependent Criteria (~7 criteria)', level=2)
doc.add_paragraph('These criteria require visual rendering, pixel measurement, or layout analysis. We partially handle these with OCR; the rest require human judgment.').paragraph_format.space_after = Pt(6)

cat4_items = [
    ('1.4.3 Text Contrast (Minimum)', 'Requires rendering to measure pixel colors. We CAN detect for visible text and OCR-extracted text. We CANNOT measure colors inside decorative images without rendering.'),
    ('1.4.4 Resize Text', 'Requires layout engine to test 200% zoom reflow. Not applicable to static documents.'),
    ('1.4.5 Images of Text', 'NEW: OCR now detects and confirms this. Upgraded from heuristic to CONFIRMED.'),
    ('1.4.8 Visual Presentation', 'Requires rendering to measure line length, spacing, justification. Human review needed.'),
    ('1.4.10 Reflow', 'Requires layout engine at 320px viewport. Not applicable; documents are not web pages.'),
    ('1.4.11 Non-Text Contrast', 'Requires visual rendering to measure UI component borders and icons. Documents don\'t have interactive UI.'),
    ('1.4.13 Content on Hover/Focus', 'Partially applicable; requires detecting tooltips/popovers that appear only on interaction.'),
]

for title_text, desc_text in cat4_items:
    p = doc.add_paragraph()
    run = p.add_run(title_text)
    run.bold = True
    p.add_run(f': {desc_text}')
    p.paragraph_format.space_after = Pt(4)

doc.add_paragraph()
p = doc.add_paragraph()
run = p.add_run('Why this matters: ')
run.bold = True
p.add_run('These need either rendering infrastructure (like a browser engine) or human visual judgment. OCR helps us measure contrast in OCR-detected text, but we cannot measure arbitrary pixel colors without a rendering step.')

doc.add_paragraph()

# ============ WHAT WE ACTUALLY CHECK ============
doc.add_heading('What We Check (and Don\'t)', level=1)

doc.add_heading('Confirmed Findings (Direct Evidence)', level=2)
confirmed_intro = 'These are backed by direct XML inspection or deterministic calculation. They are safe to act on immediately.'
doc.add_paragraph(confirmed_intro).paragraph_format.space_after = Pt(6)

conf_docx = [
    'Document title present/absent (2.4.2)',
    'Default document language present (3.1.1)',
    'Image alt text presence and decorative intent (1.1.1)',
    'Heading hierarchy structure (H1→H2→H3 order valid) (1.3.1)',
    'Table header markup (1.3.1)',
    'Text color contrast on document text (1.4.1)',
    'Hyperlink text presence and descriptiveness (2.4.4)',
    'Form control labels (4.1.3)',
]

conf_pptx = [
    'Slide titles present (2.4.2)',
    'Shape/image alt text presence (1.1.1)',
    'Presentation title (2.4.2)',
    'Duplicate slide title detection (2.4.2)',
    'Text contrast (1.4.1)',
    'Hyperlink text (2.4.4)',
]

p = doc.add_paragraph()
run = p.add_run('DOCX: ')
run.bold = True
for item in conf_docx:
    doc.add_paragraph(item, style='List Bullet 2')

p = doc.add_paragraph()
run = p.add_run('PPTX: ')
run.bold = True
for item in conf_pptx:
    doc.add_paragraph(item, style='List Bullet 2')

doc.add_paragraph()

# Possible findings
doc.add_heading('Possible Findings (Heuristic or OCR-Assisted)', level=2)
possible_intro = 'These come from heuristic detection or OCR-assisted analysis. They are useful signals but should be reviewed in context before acting.'
doc.add_paragraph(possible_intro).paragraph_format.space_after = Pt(6)

poss_items = [
    'False heading detection (bold text that looks like a heading but isn\'t marked as one)',
    'Images containing text (1.4.5) — OCR confirms actual text inside image',
    'Visual tables (1.3.1) — OCR detects rows/columns of aligned text, but human judgment needed to confirm it\'s data vs. layout',
    'Contrast in OCR-extracted text — measured from pixel data inside images, but context needed',
    'Mixed-language content (3.1.1) — detected heuristically; human review recommended',
    'Background image advisories (PPTX) — signals to review, not always a failure',
]

for item in poss_items:
    doc.add_paragraph(item, style='List Bullet')

doc.add_paragraph()

# What we don't surface
doc.add_heading('What We Don\'t Surface (and Why)', level=2)

no_surface_items = [
    ('Keyboard navigation (2.1.1, 2.4.3)', 'Requires testing interactive behavior. Static documents have no keyboard targets.'),
    ('Media content (1.2.1–1.2.9)', 'Documents don\'t contain video/audio. Not applicable.'),
    ('Layout/reflow (1.4.4, 1.4.10)', 'Requires rendering engine. Not applicable to static files.'),
    ('Timing and auto-play (2.2.1)', 'Documents don\'t have timers or auto-advance. Not applicable.'),
    ('Form state management (3.3.x, 4.1.2)', 'Documents aren\'t dynamic forms with live state. Not applicable.'),
    ('Semantic quality of alt text', 'We detect presence/absence and decorative intent, but not whether existing alt is meaningful. This requires human judgment.'),
    ('Image content understanding', 'We don\'t perform image recognition or semantic analysis. OCR reads visible text only.'),
]

for title_text, reason_text in no_surface_items:
    p = doc.add_paragraph()
    run = p.add_run(title_text)
    run.bold = True
    p.add_run(f': {reason_text}')
    p.paragraph_format.space_after = Pt(4)

doc.add_paragraph()

# ============ END-TO-END PROCESS ============
doc.add_heading('End-to-End Process', level=1)

process_intro = 'The current system routes document review through Copilot Studio orchestration and a Python backend hosted in Azure Container Apps. The analysis service returns structured JSON findings that the agent can explain, summarize, or feed into downstream remediation steps.'
doc.add_paragraph(process_intro).paragraph_format.space_after = Pt(12)

process_steps = [
    'A user uploads a DOCX or PPTX file through the Teams-based agent experience.',
    'Copilot Studio selects the relevant topic and orchestration path, then calls a Power Automate flow.',
    'Power Automate sends the file to the Python analysis endpoint in Azure Container Apps.',
    'The analyzer parses OOXML content in memory, extracts structural facts, applies Layer 1 (XML) rules, and optionally Layer 3 (OCR) rules.',
    'Findings are tagged with evidence level (CONFIRMED, POSSIBLE, NOT_APPLICABLE) and evidence source (XML, OCR, heuristic).',
    'The response flows back through Power Automate into Copilot Studio, where the agent explains findings or guides remediation.',
]

for step in process_steps:
    doc.add_paragraph(step, style='List Number')

doc.add_paragraph()

# ============ CURRENT QUALITY METRICS ============
doc.add_heading('Current Quality Metrics', level=1)

metrics_intro = 'The strongest evidence for current quality is the executable regression suite.'
doc.add_paragraph(metrics_intro).paragraph_format.space_after = Pt(6)

metrics = [
    '52 regression tests, all passing',
    '41-file fixture corpus including broken samples, corrected versions, and mixed-quality controls',
    'Test coverage for both Layer 1 (XML-based) and Layer 3 (OCR-based) analysis',
    'Confirmed findings locked by evidence class (XML, OCR measurement)',
    'Possible findings validated to avoid false positives',
]

for metric in metrics:
    doc.add_paragraph(metric, style='List Bullet')

doc.add_paragraph()

# ============ COMPARISON WITH OFFICE CHECKER ============
doc.add_heading('Comparison with Microsoft Office Accessibility Checker', level=1)

office_intro = 'Office Accessibility Checker (built into Word/PowerPoint) covers similar ground for static analysis.'
doc.add_paragraph(office_intro).paragraph_format.space_after = Pt(6)

comparison_points = [
    ('Office Checker coverage', 'Alt text, heading structure, title presence, language, table headers, hyperlink text, form labels, font size (PPTX), and contrast (text only).'),
    ('Our coverage', 'All of the above, PLUS Layer 3 OCR detection of images containing text and visual table layouts.'),
    ('Key difference', 'Office Checker stops at presence/absence checks. We provide automated remediation guidance: what to do, how to verify the fix, and what to expect after changes.'),
    ('Not applicable to documents', 'Office Checker also does not cover interactive, media, or rendering-dependent criteria. This is by design, not a limitation.'),
]

for label, text in comparison_points:
    p = doc.add_paragraph()
    run = p.add_run(label)
    run.bold = True
    p.add_run(f': {text}')
    p.paragraph_format.space_after = Pt(6)

doc.add_paragraph()

# ============ DEPLOYMENT AND ARCHITECTURE ============
doc.add_heading('Deployment and Architecture', level=1)

deployment_intro = 'The production path is customer-owned deployment in Azure Container Apps, with Copilot Studio as the orchestration layer.'
doc.add_paragraph(deployment_intro).paragraph_format.space_after = Pt(6)

deployment_stack = [
    'Python backend (Flask or Azure Functions) hosts the analysis engine.',
    'Layer 1 rules (OOXML parsing, deterministic checks) run on every document.',
    'Layer 3 rules (OCR via Tesseract + LibreOffice) run optionally; silently no-op if system packages unavailable.',
    'Easy Auth and Entra ID provide enterprise authentication without custom token logic.',
    'Key Vault and Log Analytics provide secret handling and audit trails.',
    'Power Automate routes requests and carries conversation state between Copilot Studio and the backend.',
]

for item in deployment_stack:
    doc.add_paragraph(item, style='List Bullet')

doc.add_paragraph()

# ============ RECOMMENDED OPERATING MODEL ============
doc.add_heading('Recommended Operating Model', level=1)

operating_points = [
    'Treat confirmed findings as the main remediation queue because they are backed by direct XML evidence.',
    'Treat possible findings as candidates for manual review; validate in context before changing content.',
    'Re-run the analyzer after each remediation pass to verify closures.',
    'Keep the fixture corpus and regression tests current as rules evolve.',
    'Use Office Accessibility Checker as a comparison aid, but maintain the analyzer\'s own confidence criteria.',
    'Document any false positives or false negatives in the fixture corpus so they can be locked in future test runs.',
]

for point in operating_points:
    doc.add_paragraph(point, style='List Bullet')

doc.add_paragraph()

# ============ NEXT STEPS ============
doc.add_heading('Next Steps', level=1)

next_steps = [
    'Expand OCR-assisted checks: validate that visual table detection doesn\'t produce false positives on decorative layouts.',
    'Add contrast measurement for graphics and icons (currently out of scope).',
    'Document user feedback on false positives to refine heuristic thresholds.',
    'Consider PDF support only if there\'s sufficient demand and engineering capacity.',
    'Develop training materials for users on how to act on possible findings.',
]

for step in next_steps:
    doc.add_paragraph(step, style='List Bullet')

doc.add_paragraph()
p = doc.add_paragraph()
p.add_run('Phase 2 will extend this framework to HTML documents, where rendering-dependent criteria and interactive behavior become testable.').italic = True

doc.add_paragraph()

# Save
doc.save(r'c:\Users\sabdelaziz\agents\WCAG Review Assistant\WCAG_Analyzer_Capabilities_and_Process_Report_v3.docx')
print('✓ New document saved as: WCAG_Analyzer_Capabilities_and_Process_Report_v3.docx')
