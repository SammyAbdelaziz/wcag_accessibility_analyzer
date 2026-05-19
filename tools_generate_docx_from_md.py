from pathlib import Path
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_BREAK


def add_code_paragraph(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(10)


def render_markdown_to_docx(md_path: Path, out_path: Path, title: str) -> None:
    doc = Document()
    doc.add_heading(title, level=0)

    lines = md_path.read_text(encoding="utf-8").splitlines()
    in_code = False

    for raw in lines:
        line = raw.rstrip("\n")

        if line.strip().startswith("```"):
            in_code = not in_code
            continue

        if in_code:
            add_code_paragraph(doc, line)
            continue

        stripped = line.strip()
        if not stripped:
            doc.add_paragraph("")
            continue

        if stripped.startswith("### "):
            doc.add_heading(stripped[4:].strip(), level=3)
            continue
        if stripped.startswith("## "):
            doc.add_heading(stripped[3:].strip(), level=2)
            continue
        if stripped.startswith("# "):
            doc.add_heading(stripped[2:].strip(), level=1)
            continue

        if stripped.startswith("- "):
            doc.add_paragraph(stripped[2:].strip(), style="List Bullet")
            continue

        if stripped[0].isdigit() and ". " in stripped:
            prefix, body = stripped.split(". ", 1)
            if prefix.isdigit():
                doc.add_paragraph(body.strip(), style="List Number")
                continue

        # Keep markdown tables and pipes as plain text for fidelity.
        if "|" in stripped:
            p = doc.add_paragraph(stripped)
            p.runs[0].font.name = "Consolas"
            p.runs[0].font.size = Pt(10)
            continue

        # Light inline markdown cleanup for readability.
        cleaned = stripped.replace("**", "").replace("`", "")
        doc.add_paragraph(cleaned)

    doc.add_paragraph("")
    footer = doc.add_paragraph("Generated from repository-backed markdown source.")
    footer.runs[0].italic = True
    doc.save(out_path)


def main() -> None:
    root = Path(__file__).resolve().parent

    render_markdown_to_docx(
        root / "NICK_HANDOFF_RUNBOOK_v4_UPDATED.md",
        root / "NICK_HANDOFF_RUNBOOK_v4_UPDATED.docx",
        "WCAG Analyzer Deployment Runbook for Nick",
    )

    render_markdown_to_docx(
        root / "WCAG_ANALYZER_SECURITY_ARCHITECTURE_v1_0_1.md",
        root / "WCAG_ANALYZER_SECURITY_ARCHITECTURE_v1_0_1.docx",
        "WCAG Analyzer Security Architecture (v1.0.1-phase1)",
    )


if __name__ == "__main__":
    main()
