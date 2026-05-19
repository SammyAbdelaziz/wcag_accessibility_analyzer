"""
Generate the Gilead Accessibility Ally Overview - v2 (Phase 1 Client-Ready).

This version:
- Preserves the original document's structure (Core Value Prop, Two-Step
  Architecture, Business Impact).
- Explicitly frames Phase 1 vs Phase 2.
- Addresses every reviewer comment from the previous version inline.
- Bolds key answers so reviewers can scan quickly.
- Adds new capabilities: HTML, PDF, XLSX analysis (Phase 1 scope confirmed).
- Adds feedback model (Copilot Studio thumbs up/down + Log Analytics).
- Adds confidentiality disclaimer.
- Adds clear "what this won't do in Phase 1" section.
"""
from datetime import date
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT


ACCENT = RGBColor(0x1F, 0x4E, 0x79)  # deep blue accent for headings


def set_base_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)


def add_title(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(22)
    r.font.color.rgb = ACCENT


def add_subtitle(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    r = p.add_run(text)
    r.italic = True
    r.font.size = Pt(10)


def add_h1(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(16)
    r.font.color.rgb = ACCENT


def add_h2(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(13)
    r.font.color.rgb = ACCENT


def add_mixed(doc: Document, parts, style: str | None = None) -> None:
    """parts = list of (text, bold) tuples."""
    p = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    for text, bold in parts:
        r = p.add_run(text)
        r.bold = bold


def add_bullet(doc: Document, parts) -> None:
    add_mixed(doc, parts, style="List Bullet")


def add_sub_bullet(doc: Document, parts) -> None:
    p = doc.add_paragraph(style="List Bullet 2")
    for text, bold in parts:
        r = p.add_run(text)
        r.bold = bold


def add_para(doc: Document, parts) -> None:
    add_mixed(doc, parts)


def add_callout(doc: Document, label: str, body_parts) -> None:
    """Reviewer-comment response callout: bold prefix label inline."""
    p = doc.add_paragraph()
    pre = p.add_run(f"{label}  ")
    pre.bold = True
    pre.font.color.rgb = ACCENT
    for text, bold in body_parts:
        r = p.add_run(text)
        r.bold = bold


def add_hr(doc: Document) -> None:
    doc.add_paragraph("")


def build(output_path: str) -> None:
    doc = Document()
    set_base_styles(doc)

    # --- Title block ---
    add_title(doc, "Gilead Accessibility Ally")
    add_subtitle(doc, "Phase 1 Overview - Capabilities, Boundaries, and Client Confidence Brief")
    add_subtitle(doc, f"Date: {date.today().isoformat()}  |  Audience: Gilead Stakeholders")

    # --- Phase framing up front (addresses Christine Tam + Josi Rossi top comments) ---
    add_h1(doc, "Phase Framing (Read First)")
    add_para(doc, [
        ("This document describes ", False),
        ("Phase 1", True),
        (" of the Gilead Accessibility Ally. ", False),
        ("Phase 1", True),
        (" is focused on ", False),
        ("guidance and analysis", True),
        (". ", False),
        ("Phase 2", True),
        (" will add ", False),
        ("remediation and structured feedback loops", True),
        (". Everything described below reflects what is in scope today, with explicit boundaries called out.", False),
    ])

    add_bullet(doc, [
        ("Phase 1 - In scope: ", True),
        ("Knowledge retrieval + WCAG analysis for DOCX, PPTX, HTML, PDF, and XLSX.", False),
    ])
    add_bullet(doc, [
        ("Phase 2 - Planned: ", True),
        ("Automated remediation suggestions, expanded feedback aggregation, and broader content types.", False),
    ])

    # --- Core Value Proposition (kept from original, clarified) ---
    add_h1(doc, "Core Value Proposition")
    add_bullet(doc, [
        ("Translates accessibility from concept into ", False),
        ("practical guidance for everyday Microsoft 365 tools", True),
        (" - delivered ", False),
        ("inside Teams and Microsoft 365", True),
        (" through a Copilot Studio agent.", False),
    ])
    add_bullet(doc, [
        ("Provides ", False),
        ("trusted, Gilead-approved learning resources and guidance", True),
        (" via SharePoint integration.", False),
    ])
    add_bullet(doc, [
        ("Enables ", False),
        ("automated WCAG 2.2-based analysis of documents", True),
        (" with ", False),
        ("actionable, evidence-backed insights", True),
        (".", False),
    ])
    add_bullet(doc, [
        ("Bridges ", False),
        ("employee education and engineering validation", True),
        (" in a single experience.", False),
    ])

    # Reviewer response: Christine Tam ("more clarity on what it is inclusive of")
    add_callout(doc, "Reviewer note addressed:", [
        ("This section now makes the ", False),
        ("Phase 1 inclusion scope", True),
        (" explicit and ties value directly to ", False),
        ("Teams + Microsoft 365 usage", True),
        (".", False),
    ])

    # --- Where employees use it (addresses "I dont understand the teams bit") ---
    add_h1(doc, "Where Employees Use It")
    add_para(doc, [
        ("The Accessibility Ally is a ", False),
        ("Copilot Studio agent", True),
        (" available in the channels Gilead employees already use:", False),
    ])
    add_bullet(doc, [
        ("Microsoft Teams: ", True),
        ("Employees chat with the agent directly in Teams to ask accessibility questions or upload a document for analysis.", False),
    ])
    add_bullet(doc, [
        ("Microsoft 365 Copilot: ", True),
        ("The agent is reachable inside the M365 Copilot surface for in-flow accessibility help while authoring content.", False),
    ])
    add_bullet(doc, [
        ("SharePoint resources: ", True),
        ("The agent retrieves guidance from Gilead-approved SharePoint sources, so answers stay aligned with internal standards.", False),
    ])

    # --- Two-Step Architecture (kept) ---
    add_h1(doc, "Two-Step Architecture")

    add_h2(doc, "1. Knowledge Retrieval (Accessibility Guidance Layer)")
    add_bullet(doc, [
        ("Pulls curated content from Gilead SharePoint (Disability Inclusion Learning and related approved sources).", False),
    ])
    add_bullet(doc, [
        ("Educates employees on:", False),
    ])
    add_sub_bullet(doc, [("WCAG 2.2 principles (Perceivable, Operable, Understandable, Robust).", False)])
    add_sub_bullet(doc, [("Inclusive design and accessibility best practices across M365 tools.", False)])
    add_sub_bullet(doc, [("High-level accommodation categories and escalation pathways.", False)])
    add_bullet(doc, [
        ("Acts as a ", False),
        ("guided, safe advisor", True),
        (" - it does ", False),
        ("not", True),
        (" make legal, medical, or HR determinations.", False),
    ])
    add_bullet(doc, [
        ("When a question is outside scope, the agent ", False),
        ("redirects users to Gilead's Disability Inclusion site and internal support channels", True),
        (" for additional resources.", False),
    ])

    # Reviewer response: Josi Rossi ("direct them to our disability inclusion site")
    add_callout(doc, "Reviewer note addressed:", [
        ("Explicit ", False),
        ("escalation pathway to the Disability Inclusion site", True),
        (" is now part of the guidance layer behavior.", False),
    ])

    add_para(doc, [
        ("Outcome: ", True),
        ("Employees gain ", False),
        ("confidence and clarity on what good looks like", True),
        (" and are equipped to create ", False),
        ("more accessible content", True),
        (".", False),
    ])

    add_h2(doc, "2. WCAG Analyzer (Document Intelligence Layer)")
    add_bullet(doc, [
        ("AI-powered analyzer for ", False),
        ("DOCX, PPTX, HTML, PDF, and XLSX accessibility validation", True),
        (" (expanded from the original DOCX/PPTX-only scope).", False),
    ])

    # Reviewer response: Josi Rossi + Farah - HTML, PDF, Excel
    add_callout(doc, "Reviewer note addressed:", [
        ("HTML, PDF, and Excel are ", False),
        ("included in Phase 1 analysis", True),
        (". Remediation in Phase 1 is intentionally limited to ", False),
        ("DOCX and PPTX", True),
        (" to preserve deterministic fix quality; broader remediation is a ", False),
        ("Phase 2", True),
        (" target.", False),
    ])

    add_bullet(doc, [("Evaluates WCAG 2.2 A/AA criteria across four categories:", False)])
    add_sub_bullet(doc, [
        ("Structural (primary strength)", True),
        (" - headings, alt text, tables, contrast, reading order.", False),
    ])
    add_sub_bullet(doc, [
        ("Runtime / interactive", True),
        (" - not applicable to static document files (for example, focus management or keyboard traps in a live web app).", False),
    ])
    add_sub_bullet(doc, [
        ("Media-based", True),
        (" - not applicable in Phase 1. Examples: ", False),
        ("captions for audio/video, audio descriptions, sign-language interpretation, transcripts for recorded media", True),
        (".", False),
    ])

    # Reviewer response: Josi Rossi ("Such as..." on media-based)
    add_callout(doc, "Reviewer note addressed:", [
        ("Media-based examples are now explicit so reviewers can see exactly what is excluded.", False),
    ])

    add_sub_bullet(doc, [
        ("Rendering-dependent", True),
        (" - partial coverage with human review required (visual contrast in rendered output, complex visual layout judgment).", False),
    ])

    add_bullet(doc, [("Produces ", False), ("three evidence-based outputs", True), (":", False)])
    add_sub_bullet(doc, [
        ("Confirmed findings", True),
        (" - direct XML/DOM-backed issues. ", False),
        ("Fix immediately", True),
        (".", False),
    ])
    add_sub_bullet(doc, [
        ("Possible findings", True),
        (" - OCR or heuristic signals. ", False),
        ("Review first", True),
        (".", False),
    ])
    add_sub_bullet(doc, [
        ("Not applicable", True),
        (" - criteria irrelevant to static documents.", False),
    ])
    add_bullet(doc, [
        ("Enhanced with ", False),
        ("OCR-based detection of images containing text and visual tables", True),
        (" (smart auto-mode keeps latency low for typical files).", False),
    ])
    add_para(doc, [
        ("Outcome: ", True),
        ("Teams receive ", False),
        ("actionable, auditable accessibility issues with remediation guidance", True),
        (".", False),
    ])

    # --- Feedback model (addresses Josi Rossi "collect feedback utilizing the agent") ---
    add_h1(doc, "Feedback Collection (Phase 1)")
    add_para(doc, [
        ("Yes - feedback is collected directly through the agent and the underlying telemetry stack:", False),
    ])
    add_bullet(doc, [
        ("In-conversation feedback: ", True),
        ("Users can give ", False),
        ("thumbs up / thumbs down ratings and free-text comments", True),
        (" on individual agent responses. These signals are captured in ", False),
        ("Copilot Studio analytics", True),
        (".", False),
    ])
    add_bullet(doc, [
        ("Operational telemetry: ", True),
        ("Backend usage and findings data flow to ", False),
        ("Azure Log Analytics", True),
        (", giving Gilead a longitudinal view of adoption, common failure patterns, and content gaps.", False),
    ])
    add_bullet(doc, [
        ("Phase 2 enhancement: ", True),
        ("A consolidated feedback aggregation and review workflow will be added so themes from thumbs-down responses can be triaged systematically.", False),
    ])

    add_callout(doc, "Reviewer note addressed:", [
        ("Confirms feedback capture is available in Phase 1 via ", False),
        ("Copilot Studio thumbs up/down + Log Analytics", True),
        (", with structured aggregation arriving in Phase 2.", False),
    ])

    # --- What this WILL NOT do in Phase 1 (Josi Rossi top ask) ---
    add_h1(doc, "What the Agent Will NOT Do in Phase 1")
    add_para(doc, [("To set expectations clearly:", False)])
    add_bullet(doc, [
        ("Will not", True),
        (" perform ", False),
        ("automated remediation of documents", True),
        (" beyond DOCX/PPTX scope (broader remediation is Phase 2).", False),
    ])
    add_bullet(doc, [
        ("Will not", True),
        (" evaluate ", False),
        ("time-based media", True),
        (" (audio/video captions, transcripts, sign-language).", False),
    ])
    add_bullet(doc, [
        ("Will not", True),
        (" perform ", False),
        ("full runtime/browser journey testing", True),
        (" for complex web applications.", False),
    ])
    add_bullet(doc, [
        ("Will not", True),
        (" provide ", False),
        ("legal, medical, or HR determinations", True),
        ("; the agent routes those questions to Gilead's official channels.", False),
    ])
    add_bullet(doc, [
        ("Will not", True),
        (" guarantee ", False),
        ("semantic quality of alt text", True),
        (" - it checks presence and obvious quality boundaries; intent-level judgment remains human-led.", False),
    ])
    add_bullet(doc, [
        ("Will not", True),
        (" replace a ", False),
        ("full WCAG 2.2 conformance audit", True),
        ("; passing the agent's analysis does not by itself certify conformance.", False),
    ])

    # --- Confidentiality disclaimer (Josi Rossi 10:27) ---
    add_h1(doc, "Confidentiality and Safe Use")
    add_para(doc, [
        ("The Accessibility Ally is intended for ", False),
        ("internal Gilead content review", True),
        (". To protect Gilead and its partners:", False),
    ])
    add_bullet(doc, [
        ("Do not upload documents containing ", False),
        ("regulated, restricted, or highly confidential information", True),
        (" (for example: clinical trial PII, patient data, controlled financial disclosures, legal hold material) unless reviewed and approved by Gilead Information Security.", False),
    ])
    add_bullet(doc, [
        ("Data handling: ", True),
        ("Analysis runs in a ", False),
        ("Gilead-controlled Azure deployment", True),
        ("; documents are processed for analysis and are not used to train external models.", False),
    ])
    add_bullet(doc, [
        ("Users will see an ", False),
        ("on-screen confidentiality reminder", True),
        (" before uploading any document.", False),
    ])

    add_callout(doc, "Reviewer note addressed:", [
        ("Adds an explicit ", False),
        ("confidentiality disclaimer and safe-use guidance", True),
        (" as requested.", False),
    ])

    # --- Business Impact (kept and tightened) ---
    add_h1(doc, "Business Impact")
    add_bullet(doc, [
        ("Improves ", False),
        ("accessibility compliance readiness", True),
        (" without positioning the agent as a compliance certification tool.", False),
    ])
    add_bullet(doc, [
        ("Reduces ", False),
        ("manual review effort", True),
        (" for document accessibility.", False),
    ])
    add_bullet(doc, [
        ("Drives ", False),
        ("cultural adoption of inclusive design across Gilead", True),
        (".", False),
    ])
    add_bullet(doc, [
        ("Enables ", False),
        ("scalable, repeatable accessibility practices aligned to WCAG 2.2", True),
        (".", False),
    ])

    # --- Phase 2 preview ---
    add_h1(doc, "Phase 2 Preview")
    add_bullet(doc, [
        ("Automated remediation expansion", True),
        (" beyond DOCX/PPTX where deterministic fixes can be proven safe.", False),
    ])
    add_bullet(doc, [
        ("Structured feedback aggregation", True),
        (" combining Copilot Studio thumbs-up/down signals and Log Analytics into a unified improvement loop.", False),
    ])
    add_bullet(doc, [
        ("Targeted rule expansion", True),
        (" for high-impact WCAG criteria identified during Phase 1 usage.", False),
    ])
    add_bullet(doc, [
        ("Optional integrations", True),
        (" (for example, ticketing handoff for remediation queues) based on Gilead priorities.", False),
    ])

    # --- Summary ---
    add_h1(doc, "Summary")
    add_para(doc, [
        ("The Gilead Accessibility Ally is ", False),
        ("ready for Phase 1 launch", True),
        (": it delivers ", False),
        ("trusted accessibility guidance and evidence-based document analysis", True),
        (" inside Teams and Microsoft 365, with ", False),
        ("clear boundaries, a confidentiality safeguard, and a working feedback loop", True),
        (". Phase 2 will extend remediation and feedback aggregation. The agent is intentionally honest about what it does and does not do, which is exactly what makes it trustworthy for enterprise rollout.", False),
    ])

    add_hr(doc)
    add_para(doc, [("Prepared By: AI Engineering Team", False)])
    add_para(doc, [(f"Report Date: {date.today().isoformat()}", False)])

    doc.save(output_path)


if __name__ == "__main__":
    out = "Gilead_Accessibility_Ally_Overview_v2_Phase1_ClientReady.docx"
    build(out)
    print(f"Created: {out}")
