"""
Generate the Gilead Accessibility Ally Overview v3 (Phase 1, Client-Ready).

What changed vs v2:
- Adds a "Where the code lives" section right after Phase Framing, linking to
  the public MIT-licensed POC repo.
- Adds a "POC status and decommissioning" section before the Summary so the
  client knows the analyzer is a POC and how it will be retired or replatformed.
- All v2 content (reviewer comments addressed, feedback model, confidentiality,
  what the agent won't do) is preserved.
"""
from datetime import date
import os
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


ACCENT = RGBColor(0x1F, 0x4E, 0x79)
REPO_URL = "https://github.com/SammyAbdelaziz/wcag_accessibility_analyzer"
DIAGRAM_PATH = os.path.join(os.path.dirname(__file__), "..", "assets", "wcag_process_flow.png")


def set_base_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)


def add_title(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(22)
    r.font.color.rgb = ACCENT


def add_subtitle(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    r = p.add_run(text)
    r.italic = True
    r.font.size = Pt(10)


def add_h1(doc, text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(16)
    r.font.color.rgb = ACCENT


def add_h2(doc, text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(13)
    r.font.color.rgb = ACCENT


def add_mixed(doc, parts, style=None):
    p = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    for text, bold in parts:
        r = p.add_run(text)
        r.bold = bold


def add_bullet(doc, parts):
    add_mixed(doc, parts, style="List Bullet")


def add_sub_bullet(doc, parts):
    add_mixed(doc, parts, style="List Bullet 2")


def add_para(doc, parts):
    add_mixed(doc, parts)


def add_callout(doc, label, body_parts):
    p = doc.add_paragraph()
    pre = p.add_run(f"{label}  ")
    pre.bold = True
    pre.font.color.rgb = ACCENT
    for text, bold in body_parts:
        r = p.add_run(text)
        r.bold = bold


def add_hr(doc):
    doc.add_paragraph("")


def _set_cell_shading(cell, hex_color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def add_table(doc, headers, rows, header_fill="1F4E79", first_col_bold=True):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Light Grid Accent 1"
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        run.bold = True
        run.font.size = Pt(10.5)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        _set_cell_shading(cell, header_fill)
    for ri, row in enumerate(rows, start=1):
        for ci, val in enumerate(row):
            cell = table.rows[ri].cells[ci]
            cell.text = ""
            run = cell.paragraphs[0].add_run(val)
            run.font.size = Pt(10)
            if first_col_bold and ci == 0:
                run.bold = True
    doc.add_paragraph()


def add_diagram(doc, image_path, width_inches=6.3, caption=None):
    if not os.path.exists(image_path):
        add_para(doc, [(f"[diagram missing: {image_path}]", True)])
        return
    p = doc.add_paragraph()
    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    run = p.add_run()
    run.add_picture(image_path, width=Inches(width_inches))
    if caption:
        cap = doc.add_paragraph()
        cap.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        cr = cap.add_run(caption)
        cr.italic = True
        cr.font.size = Pt(9)


def build(output_path):
    doc = Document()
    set_base_styles(doc)

    add_title(doc, "Gilead Accessibility Ally")
    add_subtitle(doc, "Phase 1 Overview - Capabilities, Boundaries, and Client Confidence Brief")
    add_subtitle(doc, f"Date: {date.today().isoformat()}  |  Audience: Gilead Stakeholders")

    # --- Phase framing ---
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

    # --- NEW: Where the code lives ---
    add_h1(doc, "Where the Code Lives")
    add_para(doc, [
        ("The analyzer is published as a ", False),
        ("public, MIT-licensed working proof point", True),
        (". The pipeline runs end-to-end against real DOCX, PPTX, HTML, PDF, and XLSX content "
         "and returns evidence-backed findings today. Gilead's security and engineering teams "
         "can review the source, security posture, and deployment guidance before any environment "
         "is provisioned.", False),
    ])
    add_bullet(doc, [
        ("Public repo: ", True),
        (REPO_URL, False),
    ])
    add_bullet(doc, [
        ("What \"proof point\" means here: ", True),
        ("the capability works end-to-end. To move from evaluation footprint to a hardened, "
         "supported service, deploy it behind an ", False),
        ("authentication layer", True),
        (", add ", False),
        ("private networking", True),
        (" where required, and route it through Gilead's standard engineering channels for "
         "ownership and patching.", False),
    ])
    add_bullet(doc, [
        ("Recommended starting reads in the repo: ", True),
        ("README.md, SECURITY.md, docs/capabilities.md, docs/data-handling.md, docs/turning-it-off.md.", False),
    ])
    add_callout(doc, "Why this matters:", [
        ("Gilead's security and engineering teams can ", False),
        ("read the code first and deploy on their own terms", True),
        (", under Gilead's security policies. No opaque handoff, no surprise dependencies.", False),
    ])

    # --- Process Flow Diagram ---
    add_h1(doc, "How It Works (Process Flow)")
    add_para(doc, [
        ("Below is the end-to-end request path. Layers 1 and 2 always run; Layer 3 (OCR) "
         "runs automatically only when it is likely to add signal, or when explicitly forced on.", False),
    ])
    add_diagram(
        doc,
        DIAGRAM_PATH,
        width_inches=6.0,
        caption="Figure 1. WCAG Analyzer process flow — three-layer pipeline, single JSON contract.",
    )

    # --- Capability Matrix ---
    add_h1(doc, "Capability Matrix")
    add_para(doc, [
        ("Roughly ", False),
        ("45 WCAG 2.2 criteria", True),
        (" are implemented across the five supported formats. The matrix below is a high-impact "
         "sample, organized by criterion and format.", False),
    ])
    add_table(
        doc,
        headers=["WCAG Criterion", "What It Checks", "DOCX", "PPTX", "HTML", "PDF", "XLSX"],
        rows=[
            ["1.1.1 Non-text content", "Alt text presence + obvious-quality boundary", "Yes", "Yes", "Yes", "Yes", "Yes"],
            ["1.3.1 Info & relationships", "Headings, table structure, list semantics", "Yes", "Yes", "Yes", "Yes (tagged)", "Yes"],
            ["1.3.2 Meaningful sequence", "Reading order / tab order", "Yes", "Yes", "Yes", "Yes (tagged)", "—"],
            ["1.4.1 Use of color", "Color-only meaning signals", "Yes", "Yes", "Yes", "—", "—"],
            ["1.4.3 Contrast (minimum)", "Text vs background luminance, theme-resolved", "Yes", "Yes", "Yes", "—", "—"],
            ["1.4.5 Images of text", "OCR-detected text inside images", "Yes (OCR)", "Yes (OCR)", "Yes", "—", "—"],
            ["2.4.2 Page titled", "Title metadata present / non-default", "Yes", "Yes (slide)", "Yes", "Yes", "Yes (sheet)"],
            ["2.4.4 Link purpose", "\"Click here\", URL-as-text, ambiguous links", "Yes", "Yes", "Yes", "Yes", "Yes"],
            ["2.4.6 Headings & labels", "Descriptive, non-empty, hierarchy gaps", "Yes", "Yes", "Yes", "Yes", "—"],
            ["3.1.1 Language of page", "Doc-level language attribute set", "Yes", "Yes", "Yes", "Yes", "—"],
            ["3.3.2 Labels or instructions", "Form control labelling", "—", "—", "Yes", "—", "—"],
            ["4.1.2 Name, role, value", "ARIA / accessible name on interactive elements", "—", "—", "Yes", "—", "—"],
        ],
    )
    add_para(doc, [("Legend: ", True), ("\"Yes\" = implemented; \"—\" = not applicable or out of scope for that format.", False)])
    add_bullet(doc, [
        ("Coverage math: ", True),
        ("45 / 86 of full WCAG 2.2 (A + AA + AAA) ≈ 52%; 45 / 56 of WCAG 2.2 A/AA ≈ 80%; "
         "45 / 51 of practical A/AA (excluding 1.2.x time-based media) ≈ 88%.", False),
    ])
    add_bullet(doc, [
        ("Confidence tiers: ", True),
        ("every finding is marked ", False),
        ("Confirmed", True),
        (" (direct XML/DOM/object-model evidence — safe to auto-fix) or ", False),
        ("Possible", True),
        (" (heuristic or OCR-derived — review first).", False),
    ])

    # --- Competitive Positioning ---
    add_h1(doc, "Competitive Positioning")
    add_para(doc, [
        ("This analyzer is ", False),
        ("not", True),
        (" trying to replace the Microsoft Accessibility Checker or browser-based tools like axe/WAVE. "
         "It targets a different job: automation and orchestration through a JSON-first API.", False),
    ])
    add_table(
        doc,
        headers=["Concern", "Microsoft Accessibility Checker", "Browser tools (axe / WAVE)", "WCAG Analyzer (this)"],
        rows=[
            ["Primary surface", "In-editor (Word, PowerPoint, Excel)", "Live web page in a browser", "HTTP API"],
            ["Best for", "Authors fixing as they write", "Front-end engineers inspecting a page", "Automation, Copilot agents, batch, CI"],
            ["Output", "UI panel + plain text", "DOM-annotated UI report", "Structured JSON FactSheet"],
            ["Confidence tiers", "No", "No", "Yes — confirmed vs possible"],
            ["Cross-format coverage", "Office formats only", "HTML only", "DOCX, PPTX, HTML, PDF, XLSX"],
            ["Programmatic remediation", "Manual fixes in-app", "None", "Deterministic DOCX/PPTX fixes"],
            ["Copilot/agent orchestration", "Not available", "Not available", "First-class (JSON, /api endpoints)"],
            ["Author-in-the-loop guidance", "Strong", "n/a", "Out of scope (delegated to agent UX)"],
        ],
    )
    add_h2(doc, "Where the WCAG Analyzer earns its keep")
    add_bullet(doc, [
        ("Automation surface: ", True),
        ("anything that needs to call a service and get JSON back — Copilot Studio, Power Automate, "
         "CI gates, batch jobs over a SharePoint library — has no equivalent in the Office checker.", False),
    ])
    add_bullet(doc, [
        ("Cross-format consistency: ", True),
        ("same finding model and remediation references across all five formats. Compliance teams "
         "reviewing mixed deliverables get one schema, not five.", False),
    ])
    add_bullet(doc, [
        ("Confidence tiers: ", True),
        ("downstream consumers can apply policy by tier (auto-fix confirmed, route possible to "
         "human review) instead of treating everything as pass/fail.", False),
    ])
    add_bullet(doc, [
        ("Deterministic remediation: ", True),
        ("DOCX and PPTX fixes touch the object model directly — predictable, auditable, reversible. "
         "Not an LLM rewriting files.", False),
    ])
    add_callout(doc, "Where the Office checker still wins:", [
        ("In-editor authoring guidance for individual authors at write-time. These are ", False),
        ("complementary", True),
        (": the Office checker helps the human author while editing; the WCAG Analyzer covers "
         "everything that happens after — at scale.", False),
    ])

    # --- Core Value Proposition ---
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
    add_callout(doc, "Reviewer note addressed:", [
        ("This section now makes the ", False),
        ("Phase 1 inclusion scope", True),
        (" explicit and ties value directly to ", False),
        ("Teams + Microsoft 365 usage", True),
        (".", False),
    ])

    # --- Where employees use it ---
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

    # --- Two-Step Architecture ---
    add_h1(doc, "Two-Step Architecture")

    add_h2(doc, "1. Knowledge Retrieval (Accessibility Guidance Layer)")
    add_bullet(doc, [
        ("Pulls curated content from Gilead SharePoint (Disability Inclusion Learning and related approved sources).", False),
    ])
    add_bullet(doc, [("Educates employees on:", False)])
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
        ("AI-assisted analyzer for ", False),
        ("DOCX, PPTX, HTML, PDF, and XLSX accessibility validation", True),
        (" (expanded from the original DOCX/PPTX-only scope).", False),
    ])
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

    # --- Feedback model ---
    add_h1(doc, "Feedback Collection (Phase 1)")
    add_para(doc, [("Yes - feedback is collected directly through the agent and the underlying telemetry stack:", False)])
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

    # --- What it will NOT do ---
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

    # --- Confidentiality ---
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

    # --- Business Impact ---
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

    # --- Path to production + decommissioning ---
    add_h1(doc, "Path to Production and Decommissioning")
    add_para(doc, [
        ("Phase 1 ships as a ", False),
        ("working proof point", True),
        (". The capability is demonstrated end-to-end; what changes between evaluation and "
         "a supported production service is the ", False),
        ("controls around it", True),
        (", not the analyzer itself.", False),
    ])
    add_bullet(doc, [
        ("To productionize (recommended): ", True),
        ("add an ", False),
        ("authentication layer", True),
        (" in front of the API, add ", False),
        ("private networking", True),
        (" where Gilead policy requires it, assign on-call ownership, and adopt a patching "
         "cadence. Then promote through Gilead's standard engineering channels.", False),
    ])
    add_bullet(doc, [
        ("Time-boxed evaluation: ", True),
        ("The Phase 1 footprint is intended for an explicit evaluation window. Agree on the end "
         "date with Gilead stakeholders so the next step (productionize or retire) has a clear trigger.", False),
    ])
    add_bullet(doc, [
        ("Clean retirement, four levels of \"off\": ", True),
        ("disable ingress, scale to zero, delete the Container App, or delete the resource group. "
         "Detailed steps live in the repo at ", False),
        ("docs/turning-it-off.md", True),
        (".", False),
    ])
    add_callout(doc, "Recommended:", [
        ("Treat the Phase 1 footprint as a ", False),
        ("decision-quality evaluation", True),
        (". Use it to confirm value, then take the result through Gilead's normal intake so it can "
         "be deployed and supported as a real internal service with the security controls Gilead expects.", False),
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
        ("ready for Phase 1 evaluation", True),
        (": it delivers ", False),
        ("trusted accessibility guidance and evidence-based document analysis", True),
        (" inside Teams and Microsoft 365, with ", False),
        ("clear boundaries, a confidentiality safeguard, a working feedback loop, and a documented path to production", True),
        (". The source code is public and MIT-licensed so Gilead can review and deploy on its own terms. "
         "Phase 1 proves the capability works; productionizing is a matter of adding the standard "
         "controls Gilead expects (auth, private networking, on-call ownership) and promoting through "
         "Gilead's normal engineering intake. Phase 2 will extend remediation and feedback aggregation.", False),
    ])

    add_hr(doc)
    add_para(doc, [("Prepared By: AI Engineering Team", False)])
    add_para(doc, [(f"Report Date: {date.today().isoformat()}", False)])

    doc.save(output_path)


if __name__ == "__main__":
    out = "Gilead_Accessibility_Ally_Overview_v3b_Phase1_ClientReady.docx"
    build(out)
    print(f"Created: {out}")
