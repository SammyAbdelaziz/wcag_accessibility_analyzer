from pathlib import Path
from docx import Document
from docx.enum.text import WD_BREAK

# NOTE:
# This script generates an addendum-based version.
# Canonical single-document rewrite is produced by:
#   rewrite_unified_analyzer_report_docx.py
# Output:
#   docs/WCAG_Analyzer_Capabilities_and_Process_Report_May11_2026_UNIFIED.docx


SOURCE = Path("docs/WCAG_Analyzer_Capabilities_and_Process_Report.docx")
OUT = Path("docs/WCAG_Analyzer_Capabilities_and_Process_Report_Gilead_Expanded_May11_2026.docx")


def _detect_styles(doc: Document):
    heading_style = None
    body_style = None
    list_style = None
    number_style = None

    for p in doc.paragraphs:
        txt = (p.text or "").strip()
        if not txt:
            continue
        s = p.style
        sname = s.name if s else ""
        if heading_style is None and "Executive Summary" in txt:
            heading_style = s
        if body_style is None and sname == "NO_STYLE":
            body_style = s
        if list_style is None and sname == "List Paragraph":
            list_style = s
        if number_style is None and sname == "List Number":
            number_style = s

    return {
        "heading": heading_style,
        "body": body_style,
        "list": list_style,
        "number": number_style,
    }


def add_heading(doc: Document, text: str, styles):
    p = doc.add_paragraph(text)
    if styles.get("heading") is not None:
        p.style = styles["heading"]
    return p


def add_body(doc: Document, text: str, styles):
    p = doc.add_paragraph(text)
    if styles.get("body") is not None:
        p.style = styles["body"]
    return p


def add_bullets(doc: Document, items, styles):
    for item in items:
        p = doc.add_paragraph(item)
        if styles.get("list") is not None:
            p.style = styles["list"]


def add_numbered(doc: Document, items, styles):
    for item in items:
        p = doc.add_paragraph(item)
        if styles.get("number") is not None:
            p.style = styles["number"]


def add_metric_table(doc: Document):
    source_table_style = None
    if doc.tables and doc.tables[0].style is not None:
        source_table_style = doc.tables[0].style

    table = doc.add_table(rows=1, cols=3)
    if source_table_style is not None:
        table.style = source_table_style

    hdr = table.rows[0].cells
    hdr[0].text = "Metric"
    hdr[1].text = "Current (May 11, 2026)"
    hdr[2].text = "Source"

    rows = [
        ("Analysis formats", "DOCX, PPTX, HTML, PDF, XLSX", "function_app.py"),
        ("Remediation formats", "DOCX, PPTX", "function_app.py"),
        ("Regression suite", "435 tests passing (0 failures)", "last_regression.txt"),
        (
            "Criteria expansion",
            "Coverage matrix tracks up to 45 criteria in current reporting",
            "coverage_report_updated.py + project docs",
        ),
        (
            "Rule inventory growth",
            "132 rule methods detected across analyzer modules",
            "wcag/analyzers/*_analyzer.py",
        ),
        (
            "Runtime model",
            "Lazy per-format analyzer loading",
            "function_app.py",
        ),
    ]

    for metric, value, source in rows:
        cells = table.add_row().cells
        cells[0].text = metric
        cells[1].text = value
        cells[2].text = source


def main():
    if not SOURCE.exists():
        raise FileNotFoundError(f"Source file not found: {SOURCE}")

    doc = Document(str(SOURCE))
    styles = _detect_styles(doc)

    # Add a clear addendum page that preserves original content and style intent.
    p = doc.add_paragraph()
    p.add_run().add_break(WD_BREAK.PAGE)

    add_heading(doc, "May 11, 2026 Expansion Addendum", styles)
    add_body(
        doc,
        "This addendum expands the original capabilities overview with the latest production-state metrics, "
        "coverage growth, and operating policy updates. It supersedes older statements that limited analysis "
        "to DOCX/PPTX-only scope.",
        styles,
    )

    add_heading(doc, "What Changed Since the Original Version", styles)
    add_numbered(
        doc,
        [
            "Expanded analysis from Office-first scope to 5 formats: DOCX, PPTX, HTML, PDF, XLSX.",
            "Scaled regression coverage from earlier pilot scale to 435 passing automated tests.",
            "Added dedicated PDF and XLSX analyzer paths into production routing.",
            "Expanded HTML criteria depth and runtime-oriented checks in the analyzer layer.",
            "Maintained confidence-tier model: deterministic findings as fix-now, heuristic findings as review-first.",
        ],
        styles,
    )

    add_heading(doc, "Updated Capability Snapshot", styles)
    add_metric_table(doc)

    add_heading(doc, "Criteria and Rule Growth Perspective", styles)
    add_body(
        doc,
        "The original document described a narrower rule surface. The current analyzer now reflects significantly "
        "broader criteria coverage and a larger implemented rule inventory across all supported formats.",
        styles,
    )
    add_bullets(
        doc,
        [
            "Criteria-wise: current reporting tracks coverage up to 45 criteria in the active matrix.",
            "Rule-wise: analyzer modules now contain 132 rule methods across DOCX, PPTX, HTML, PDF, and XLSX analyzers.",
            "Format-wise: production analysis endpoint accepts .pptx, .docx, .html, .pdf, and .xlsx inputs.",
            "Remediation-wise: deterministic auto-remediation remains intentionally constrained to DOCX and PPTX.",
        ],
        styles,
    )

    add_heading(doc, "Cost Positioning: Analysis Should Stay Free", styles)
    add_body(
        doc,
        "The delivery policy remains that analysis logic is free at the script level. The customer pays only for "
        "infrastructure/runtime hosting (container and related platform usage), not per-file paid analysis APIs "
        "for core checks.",
        styles,
    )
    add_bullets(
        doc,
        [
            "Implemented path: local parsing + deterministic rules + open-source libraries.",
            "Not required for current core analysis: paid per-call external scoring APIs.",
            "Deferred by design: features that introduce variable per-document cost without immediate ROI.",
        ],
        styles,
    )

    add_heading(doc, "Why Some Items Were Deferred", styles)
    add_numbered(
        doc,
        [
            "Deep browser journey simulation across complex app states is high implementation and maintenance effort.",
            "Cloud-heavy semantic interpretation layers can introduce recurring per-request cost.",
            "Always-on rendered visual diff infrastructure increases operational complexity and spend.",
            "Some checks remain human-judgment dominant and do not currently justify full automation cost.",
        ],
        styles,
    )

    add_heading(doc, "Recommended Execution Focus", styles)
    add_bullets(
        doc,
        [
            "Primary focus now: remediation quality, throughput, and re-analysis closure loops.",
            "Add new analysis rules selectively when tied to a customer-critical acceptance criterion.",
            "Keep deterministic, high-confidence checks as the default automated remediation queue.",
            "Treat heuristic findings as review-first and preserve traceable evidence for auditors.",
        ],
        styles,
    )

    add_heading(doc, "Updated Closing Note", styles)
    add_body(
        doc,
        "The original report remains directionally correct about architecture and confidence model. This expansion "
        "documents the material progress since then: broader format support, larger criteria/rule coverage, stronger "
        "regression backing, and a clear free-analysis policy at the script layer.",
        styles,
    )

    doc.save(str(OUT))


if __name__ == "__main__":
    main()
