"""Unit tests for the newly added DOCX and PPTX remediator handlers.

Covers:
    - DOCX: fix_heading_hierarchy
    - DOCX: remove_empty_paras_use_spacing
    - DOCX: remove_spacing_paras_use_formatting
    - DOCX: increase_font_size
    - DOCX: improve_text_spacing
    - DOCX: set_content_control_titles
    - PPTX: fix_contrast
    - PPTX: fix_link_text
    - PPTX: increase_font_size
    - Shared: adjust_color_for_contrast (utils helper)

Each test constructs a minimal in-memory document via python-docx /
python-pptx, builds a synthetic Finding with the remediation_data shape the
analyzer would emit, runs the remediator, and asserts the output bytes
actually carry the expected XML mutation. The remediator returns a fresh ZIP
so we inspect that, not the source bytes.
"""

import io
import unittest
import zipfile

from docx import Document
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from lxml import etree

from wcag.models import (
    Finding,
    Severity,
    ConfidenceTier,
    EvidenceSource,
)
from wcag.remediators.docx_remediator import DocxRemediator
from wcag.remediators.pptx_remediator import PptxRemediator
from wcag.common.utils import (
    adjust_color_for_contrast,
    hex_luminance,
    contrast_ratio,
)


W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"


def _make_finding(
    *,
    criterion_id: str,
    remediation_id: str,
    data: dict,
) -> Finding:
    """Build a minimal Finding object — only fields the remediator reads."""
    return Finding(
        criterion_id=criterion_id,
        criterion_name="Test",
        wcag_level="A",
        issue="synthetic test finding",
        evidence=None,
        severity=Severity.MODERATE,
        why_it_matters="test",
        remediation_steps=["test"],
        confidence_tier=ConfidenceTier.CONFIRMED,
        confidence_label="high",
        confidence_rationale="test fixture",
        evidence_source=EvidenceSource.XML_DIRECT,
        remediation_id=remediation_id,
        remediation_data=data,
    )


def _docx_bytes_to_document_xml(buf: bytes) -> etree._Element:
    """Open a DOCX byte stream and return the parsed word/document.xml root."""
    with zipfile.ZipFile(io.BytesIO(buf), "r") as z:
        return etree.fromstring(z.read("word/document.xml"))


def _docx_body_paras(root: etree._Element) -> list:
    body = root.find(f"{{{W_NS}}}body")
    return [c for c in body if c.tag == f"{{{W_NS}}}p"]


def _para_text(p: etree._Element) -> str:
    return "".join((t.text or "") for t in p.findall(f".//{{{W_NS}}}t"))


def _para_pStyle(p: etree._Element) -> str:
    pPr = p.find(f"{{{W_NS}}}pPr")
    if pPr is None:
        return ""
    pStyle = pPr.find(f"{{{W_NS}}}pStyle")
    if pStyle is None:
        return ""
    return pStyle.get(f"{{{W_NS}}}val", "")


# =============================================================================
# Shared utility: adjust_color_for_contrast
# =============================================================================

class TestAdjustColorForContrast(unittest.TestCase):
    def test_returns_none_when_already_passes(self):
        # Black on white is 21:1 — already meets any sane target.
        self.assertIsNone(adjust_color_for_contrast("000000", "FFFFFF", 4.5))

    def test_darkens_light_grey_on_white(self):
        # Light grey #BBBBBB on white fails 4.5:1; helper should darken.
        result = adjust_color_for_contrast("BBBBBB", "FFFFFF", 4.5)
        self.assertIsNotNone(result)
        ratio = contrast_ratio(hex_luminance(result), hex_luminance("FFFFFF"))
        self.assertGreaterEqual(ratio, 4.5)

    def test_lightens_dark_grey_on_black(self):
        # Dark grey on black should be pushed lighter.
        result = adjust_color_for_contrast("555555", "000000", 4.5)
        self.assertIsNotNone(result)
        ratio = contrast_ratio(hex_luminance(result), hex_luminance("000000"))
        self.assertGreaterEqual(ratio, 4.5)

    def test_invalid_hex_returns_none(self):
        self.assertIsNone(adjust_color_for_contrast("zzzzzz", "FFFFFF", 4.5))


# =============================================================================
# DOCX: fix_heading_hierarchy
# =============================================================================

class TestDocxFixHeadingHierarchy(unittest.TestCase):
    def _make_doc(self) -> bytes:
        doc = Document()
        doc.add_paragraph("Intro")                      # 0 — body
        doc.add_paragraph("Should be H1", style="Heading 3")  # 1 — wrong level
        doc.add_paragraph("Body text")                  # 2
        buf = io.BytesIO()
        doc.save(buf)
        return buf.getvalue()

    def test_promotes_to_expected_level(self):
        docx_bytes = self._make_doc()
        finding = _make_finding(
            criterion_id="1.3.1",
            remediation_id="heading_violation_1",
            data={
                "action": "fix_heading_hierarchy",
                "violations": [
                    {"paragraph_index": 1, "current_level": 3, "expected_level": 1},
                ],
            },
        )
        remediator = DocxRemediator(docx_bytes)
        result = remediator.apply([finding])

        self.assertIn("heading_violation_1", result.applied_remediations)
        self.assertEqual(result.errors, [])

        root = _docx_bytes_to_document_xml(result.file_bytes)
        paras = _docx_body_paras(root)
        self.assertEqual(_para_pStyle(paras[1]), "Heading 1")

    def test_out_of_range_paragraph_raises(self):
        docx_bytes = self._make_doc()
        finding = _make_finding(
            criterion_id="1.3.1",
            remediation_id="bad_index",
            data={
                "action": "fix_heading_hierarchy",
                "violations": [
                    {"paragraph_index": 999, "current_level": 3, "expected_level": 1},
                ],
            },
        )
        result = DocxRemediator(docx_bytes).apply([finding])
        # Errors list captures the failure; remediation goes neither applied nor skipped.
        self.assertTrue(any("bad_index" in e for e in result.errors))


# =============================================================================
# DOCX: remove_empty_paras_use_spacing / remove_spacing_paras_use_formatting
# =============================================================================

class TestDocxRemoveParagraphs(unittest.TestCase):
    def _make_doc_with_blanks(self) -> bytes:
        doc = Document()
        doc.add_paragraph("Real content one.")  # 0
        doc.add_paragraph("")                   # 1 — empty
        doc.add_paragraph("   ")                # 2 — whitespace-only
        doc.add_paragraph("Real content two.")  # 3
        doc.add_paragraph("")                   # 4 — empty
        buf = io.BytesIO()
        doc.save(buf)
        return buf.getvalue()

    def test_removes_empty_paragraphs(self):
        docx_bytes = self._make_doc_with_blanks()
        finding = _make_finding(
            criterion_id="1.3.2",
            remediation_id="empty_paras_1",
            data={
                "action": "remove_empty_paras_use_spacing",
                "empty_para_count": 2,
                "paragraph_indices": [1, 4],
            },
        )
        result = DocxRemediator(docx_bytes).apply([finding])
        self.assertIn("empty_paras_1", result.applied_remediations)
        self.assertEqual(result.errors, [])

        root = _docx_bytes_to_document_xml(result.file_bytes)
        paras = _docx_body_paras(root)
        texts = [_para_text(p) for p in paras]
        self.assertEqual(
            texts,
            ["Real content one.", "   ", "Real content two."],
        )

    def test_removes_whitespace_paragraphs(self):
        docx_bytes = self._make_doc_with_blanks()
        finding = _make_finding(
            criterion_id="1.3.2",
            remediation_id="spacing_paras_1",
            data={
                "action": "remove_spacing_paras_use_formatting",
                "spacing_para_count": 1,
                "paragraph_indices": [2],
            },
        )
        result = DocxRemediator(docx_bytes).apply([finding])
        self.assertIn("spacing_paras_1", result.applied_remediations)

        root = _docx_bytes_to_document_xml(result.file_bytes)
        paras = _docx_body_paras(root)
        texts = [_para_text(p) for p in paras]
        # Paragraph 2 (whitespace) is gone; the others stay including the empties.
        self.assertEqual(
            texts,
            ["Real content one.", "", "Real content two.", ""],
        )

    def test_refuses_to_delete_paragraph_with_visible_text(self):
        """Safety net: stale analyzer data must never wipe real content."""
        docx_bytes = self._make_doc_with_blanks()
        finding = _make_finding(
            criterion_id="1.3.2",
            remediation_id="stale_indices",
            data={
                "action": "remove_empty_paras_use_spacing",
                "empty_para_count": 1,
                "paragraph_indices": [0],  # Real content — must NOT be deleted.
            },
        )
        result = DocxRemediator(docx_bytes).apply([finding])
        # Nothing actually removable → skipped, not applied, no error.
        self.assertIn("stale_indices", result.skipped_remediations)
        self.assertNotIn("stale_indices", result.applied_remediations)

        root = _docx_bytes_to_document_xml(result.file_bytes)
        paras = _docx_body_paras(root)
        self.assertEqual(_para_text(paras[0]), "Real content one.")

    def test_empty_indices_list_is_skipped(self):
        docx_bytes = self._make_doc_with_blanks()
        finding = _make_finding(
            criterion_id="1.3.2",
            remediation_id="no_targets",
            data={
                "action": "remove_empty_paras_use_spacing",
                "paragraph_indices": [],
            },
        )
        result = DocxRemediator(docx_bytes).apply([finding])
        self.assertIn("no_targets", result.skipped_remediations)


# =============================================================================
# PPTX: fix_contrast
# =============================================================================

class TestPptxFixContrast(unittest.TestCase):
    def _make_pres_with_low_contrast_text(self) -> tuple[bytes, str]:
        """Build a one-slide PPTX with a text box that has a light grey font.

        Returns ``(bytes, shape_name)`` — the name is what the analyzer would
        emit in ``remediation_data['shapes']``.
        """
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[5])  # title-only layout
        tb = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1))
        tf = tb.text_frame
        tf.text = "Low contrast text"
        run = tf.paragraphs[0].runs[0]
        run.font.size = Pt(12)
        # #BBBBBB on white fails 4.5:1.
        run.font.color.rgb = RGBColor(0xBB, 0xBB, 0xBB)
        shape_name = tb.name
        buf = io.BytesIO()
        prs.save(buf)
        return buf.getvalue(), shape_name

    def _read_slide1(self, pptx_bytes: bytes) -> etree._Element:
        with zipfile.ZipFile(io.BytesIO(pptx_bytes), "r") as z:
            return etree.fromstring(z.read("ppt/slides/slide1.xml"))

    def _first_srgbclr_val(self, slide_root: etree._Element, shape_name: str) -> str:
        for sp in slide_root.findall(f".//{{{P_NS}}}sp"):
            cNvPr = sp.find(f".//{{{P_NS}}}cNvPr")
            if cNvPr is None or cNvPr.get("name") != shape_name:
                continue
            srgb = sp.find(f".//{{{A_NS}}}srgbClr")
            if srgb is not None:
                return (srgb.get("val") or "").upper()
        return ""

    def test_darkens_low_contrast_text(self):
        pptx_bytes, shape_name = self._make_pres_with_low_contrast_text()

        # Sanity: starting color is BBBBBB and contrast is too low.
        before = self._first_srgbclr_val(self._read_slide1(pptx_bytes), shape_name)
        self.assertEqual(before, "BBBBBB")

        finding = _make_finding(
            criterion_id="1.4.3",
            remediation_id="slide1_contrast",
            data={
                "action": "fix_contrast",
                "slide": 1,
                "shapes": [shape_name],
            },
        )
        result = PptxRemediator(pptx_bytes).apply([finding])
        self.assertIn("slide1_contrast", result.applied_remediations)
        self.assertEqual(result.errors, [])

        after_root = self._read_slide1(result.file_bytes)
        after = self._first_srgbclr_val(after_root, shape_name)
        self.assertNotEqual(after, "")
        self.assertNotEqual(after, "BBBBBB")
        ratio = contrast_ratio(hex_luminance(after), hex_luminance("FFFFFF"))
        self.assertGreaterEqual(ratio, 4.5)

    def test_already_compliant_color_is_skipped(self):
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[5])
        tb = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1))
        tb.text_frame.text = "Already dark"
        run = tb.text_frame.paragraphs[0].runs[0]
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(0x00, 0x00, 0x00)  # 21:1 against white.
        shape_name = tb.name
        buf = io.BytesIO()
        prs.save(buf)
        pptx_bytes = buf.getvalue()

        finding = _make_finding(
            criterion_id="1.4.3",
            remediation_id="already_ok",
            data={
                "action": "fix_contrast",
                "slide": 1,
                "shapes": [shape_name],
            },
        )
        result = PptxRemediator(pptx_bytes).apply([finding])
        # Nothing to change → goes to skipped, not applied.
        self.assertIn("already_ok", result.skipped_remediations)
        self.assertNotIn("already_ok", result.applied_remediations)

# =============================================================================
# DOCX: increase_font_size
# =============================================================================

class TestDocxIncreaseFontSize(unittest.TestCase):
    def _make_doc_with_small_text(self) -> bytes:
        from docx.shared import Pt
        doc = Document()
        # Paragraph 0 — normal size, must NOT be touched.
        p0 = doc.add_paragraph()
        r0 = p0.add_run("Normal sized text")
        r0.font.size = Pt(14)
        # Paragraph 1 — explicitly tiny, MUST be bumped.
        p1 = doc.add_paragraph()
        r1 = p1.add_run("Tiny text")
        r1.font.size = Pt(7)
        # Paragraph 2 — no explicit size, MUST be left alone (style inheritance).
        doc.add_paragraph("Default-style paragraph")
        buf = io.BytesIO()
        doc.save(buf)
        return buf.getvalue()

    def _sz_for_para(self, root: etree._Element, idx: int) -> int:
        paras = _docx_body_paras(root)
        r = paras[idx].find(f"{{{W_NS}}}r")
        if r is None:
            return -1
        rPr = r.find(f"{{{W_NS}}}rPr")
        if rPr is None:
            return -1
        sz = rPr.find(f"{{{W_NS}}}sz")
        if sz is None:
            return -1
        return int(sz.get(f"{{{W_NS}}}val") or "0")

    def test_bumps_tiny_text_to_target(self):
        docx_bytes = self._make_doc_with_small_text()
        finding = _make_finding(
            criterion_id="1.4.4",
            remediation_id="bump_tiny",
            data={
                "action": "increase_font_size",
                "min_size": 11,
                "paragraph_indices": [1],
            },
        )
        result = DocxRemediator(docx_bytes).apply([finding])
        self.assertIn("bump_tiny", result.applied_remediations)
        self.assertEqual(result.errors, [])

        root = _docx_bytes_to_document_xml(result.file_bytes)
        # Paragraph 1's run should now be 22 half-points (= 11pt).
        self.assertEqual(self._sz_for_para(root, 1), 22)
        # Paragraph 0 (already 14pt = 28) untouched.
        self.assertEqual(self._sz_for_para(root, 0), 28)

    def test_does_not_create_sz_on_inherited_runs(self):
        docx_bytes = self._make_doc_with_small_text()
        finding = _make_finding(
            criterion_id="1.4.4",
            remediation_id="leave_inherited",
            data={
                "action": "increase_font_size",
                "min_size": 11,
                "paragraph_indices": [2],
            },
        )
        result = DocxRemediator(docx_bytes).apply([finding])
        # Nothing to bump → skipped, no XML mutation.
        self.assertIn("leave_inherited", result.skipped_remediations)
        root = _docx_bytes_to_document_xml(result.file_bytes)
        self.assertEqual(self._sz_for_para(root, 2), -1)

    def test_respects_target_pt_override(self):
        docx_bytes = self._make_doc_with_small_text()
        finding = _make_finding(
            criterion_id="1.4.4",
            remediation_id="custom_target",
            data={
                "action": "increase_font_size",
                "min_size": 11,
                "target_pt": 14,
                "paragraph_indices": [1],
            },
        )
        result = DocxRemediator(docx_bytes).apply([finding])
        self.assertIn("custom_target", result.applied_remediations)
        root = _docx_bytes_to_document_xml(result.file_bytes)
        # 14pt → 28 half-points.
        self.assertEqual(self._sz_for_para(root, 1), 28)


# =============================================================================
# PPTX: fix_link_text
# =============================================================================

class TestPptxFixLinkText(unittest.TestCase):
    def _make_pres_with_bad_link(self) -> bytes:
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[5])
        tb = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(5), Inches(1))
        tf = tb.text_frame
        tf.text = "click here"
        run = tf.paragraphs[0].runs[0]
        # Add a hyperlink to the run — python-pptx wires a:hlinkClick correctly.
        run.hyperlink.address = "https://example.com/q3-report.pdf"
        buf = io.BytesIO()
        prs.save(buf)
        return buf.getvalue()

    def _link_run_text(self, pptx_bytes: bytes) -> str:
        with zipfile.ZipFile(io.BytesIO(pptx_bytes), "r") as z:
            slide_root = etree.fromstring(z.read("ppt/slides/slide1.xml"))
        for r in slide_root.findall(f".//{{{A_NS}}}r"):
            rPr = r.find(f"{{{A_NS}}}rPr")
            if rPr is None or rPr.find(f"{{{A_NS}}}hlinkClick") is None:
                continue
            t = r.find(f"{{{A_NS}}}t")
            if t is not None:
                return t.text or ""
        return ""

    def test_replaces_generic_link_text(self):
        pptx_bytes = self._make_pres_with_bad_link()
        self.assertEqual(self._link_run_text(pptx_bytes), "click here")

        finding = _make_finding(
            criterion_id="2.4.4",
            remediation_id="fix_link_1",
            data={
                "action": "fix_link_text",
                "slide": 1,
                "current_text": "click here",
                "new_text": "Download the Q3 report (PDF)",
            },
        )
        result = PptxRemediator(pptx_bytes).apply([finding])
        self.assertIn("fix_link_1", result.applied_remediations)
        self.assertEqual(result.errors, [])
        self.assertEqual(
            self._link_run_text(result.file_bytes),
            "Download the Q3 report (PDF)",
        )

    def test_missing_new_text_is_skipped(self):
        pptx_bytes = self._make_pres_with_bad_link()
        finding = _make_finding(
            criterion_id="2.4.4",
            remediation_id="needs_input",
            data={
                "action": "fix_link_text",
                "slide": 1,
                "current_text": "click here",
                # No new_text override.
            },
        )
        result = PptxRemediator(pptx_bytes).apply([finding])
        self.assertIn("needs_input", result.skipped_remediations)
        self.assertEqual(self._link_run_text(result.file_bytes), "click here")

    def test_nonmatching_current_text_is_skipped(self):
        pptx_bytes = self._make_pres_with_bad_link()
        finding = _make_finding(
            criterion_id="2.4.4",
            remediation_id="wrong_text",
            data={
                "action": "fix_link_text",
                "slide": 1,
                "current_text": "this is not the link",
                "new_text": "Should never be written",
            },
        )
        result = PptxRemediator(pptx_bytes).apply([finding])
        # No run matched → skipped, original text intact.
        self.assertIn("wrong_text", result.skipped_remediations)
        self.assertEqual(self._link_run_text(result.file_bytes), "click here")


# =============================================================================
# PPTX: increase_font_size
# =============================================================================

class TestPptxIncreaseFontSize(unittest.TestCase):
    def _make_pres_with_tiny_text(self) -> tuple[bytes, str, str]:
        """Two textboxes: one tiny on the named target, one normal on a
        separate shape. Returns (bytes, target_shape_name, untouched_name).
        """
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[5])

        target = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1))
        target.text_frame.text = "Very small caption"
        target.text_frame.paragraphs[0].runs[0].font.size = Pt(7)

        other = slide.shapes.add_textbox(Inches(1), Inches(3), Inches(4), Inches(1))
        other.text_frame.text = "Already big"
        other.text_frame.paragraphs[0].runs[0].font.size = Pt(7)

        buf = io.BytesIO()
        prs.save(buf)
        return buf.getvalue(), target.name, other.name

    def _sz_for_shape(self, pptx_bytes: bytes, shape_name: str) -> int:
        with zipfile.ZipFile(io.BytesIO(pptx_bytes), "r") as z:
            slide_root = etree.fromstring(z.read("ppt/slides/slide1.xml"))
        for sp in slide_root.findall(f".//{{{P_NS}}}sp"):
            cNvPr = sp.find(f".//{{{P_NS}}}cNvPr")
            if cNvPr is None or cNvPr.get("name") != shape_name:
                continue
            for r in sp.findall(f".//{{{A_NS}}}r"):
                rPr = r.find(f"{{{A_NS}}}rPr")
                if rPr is None:
                    continue
                sz = rPr.get("sz")
                if sz:
                    return int(sz)
        return -1

    def test_bumps_only_named_shapes(self):
        pptx_bytes, target_name, other_name = self._make_pres_with_tiny_text()
        # Sanity: both start at 7pt = sz=700.
        self.assertEqual(self._sz_for_shape(pptx_bytes, target_name), 700)
        self.assertEqual(self._sz_for_shape(pptx_bytes, other_name), 700)

        finding = _make_finding(
            criterion_id="1.4.4",
            remediation_id="bump_pptx",
            data={
                "action": "increase_font_size",
                "slide": 1,
                "threshold_pt": 8,
                "affected_shapes": [target_name],
            },
        )
        result = PptxRemediator(pptx_bytes).apply([finding])
        self.assertIn("bump_pptx", result.applied_remediations)
        self.assertEqual(result.errors, [])

        # Target bumped to default target (max(12, threshold=8) = 12pt = sz=1200).
        self.assertEqual(self._sz_for_shape(result.file_bytes, target_name), 1200)
        # Other shape left at original 700 — scope respected.
        self.assertEqual(self._sz_for_shape(result.file_bytes, other_name), 700)

    def test_target_pt_override(self):
        pptx_bytes, target_name, _ = self._make_pres_with_tiny_text()
        finding = _make_finding(
            criterion_id="1.4.4",
            remediation_id="bump_to_14",
            data={
                "action": "increase_font_size",
                "slide": 1,
                "threshold_pt": 8,
                "target_pt": 14,
                "affected_shapes": [target_name],
            },
        )
        result = PptxRemediator(pptx_bytes).apply([finding])
        self.assertIn("bump_to_14", result.applied_remediations)
        self.assertEqual(self._sz_for_shape(result.file_bytes, target_name), 1400)

    def test_no_runs_below_threshold_skipped(self):
        pptx_bytes, target_name, _ = self._make_pres_with_tiny_text()
        finding = _make_finding(
            criterion_id="1.4.4",
            remediation_id="nothing_to_bump",
            data={
                "action": "increase_font_size",
                "slide": 1,
                "threshold_pt": 6,  # 7pt text is ABOVE threshold → no change.
                "affected_shapes": [target_name],
            },
        )
        result = PptxRemediator(pptx_bytes).apply([finding])
        self.assertIn("nothing_to_bump", result.skipped_remediations)
        self.assertEqual(self._sz_for_shape(result.file_bytes, target_name), 700)

# =============================================================================
# DOCX: improve_text_spacing
# =============================================================================

class TestDocxImproveTextSpacing(unittest.TestCase):
    def _make_doc_with_tight_spacing(self) -> bytes:
        """Build a doc with one paragraph that has explicit tight line spacing
        and one with negative letter spacing. Both must be loosened by the
        handler.
        """
        doc = Document()
        # Paragraph 0 — tight line spacing (single-line, lineRule=auto, line=240).
        p0 = doc.add_paragraph("Tightly spaced paragraph")
        pPr0 = p0._p.get_or_add_pPr()
        spacing0 = etree.SubElement(pPr0, f"{{{W_NS}}}spacing")
        spacing0.set(f"{{{W_NS}}}line", "240")
        spacing0.set(f"{{{W_NS}}}lineRule", "auto")

        # Paragraph 1 — negative character spacing on its run.
        p1 = doc.add_paragraph()
        r1 = p1.add_run("Condensed letters")
        rPr1 = r1._r.get_or_add_rPr()
        rsp = etree.SubElement(rPr1, f"{{{W_NS}}}spacing")
        rsp.set(f"{{{W_NS}}}val", "-20")  # 1 point condensed.

        # Paragraph 2 — control, untouched.
        doc.add_paragraph("Normal paragraph")

        buf = io.BytesIO()
        doc.save(buf)
        return buf.getvalue()

    def _line_attrs(self, root: etree._Element, idx: int) -> tuple:
        paras = _docx_body_paras(root)
        pPr = paras[idx].find(f"{{{W_NS}}}pPr")
        if pPr is None:
            return ("", "")
        spacing = pPr.find(f"{{{W_NS}}}spacing")
        if spacing is None:
            return ("", "")
        return (
            spacing.get(f"{{{W_NS}}}line", ""),
            spacing.get(f"{{{W_NS}}}lineRule", ""),
        )

    def _run_letter_spacing(self, root: etree._Element, idx: int) -> str:
        paras = _docx_body_paras(root)
        r = paras[idx].find(f"{{{W_NS}}}r")
        if r is None:
            return ""
        rPr = r.find(f"{{{W_NS}}}rPr")
        if rPr is None:
            return ""
        sp = rPr.find(f"{{{W_NS}}}spacing")
        if sp is None:
            return ""
        return sp.get(f"{{{W_NS}}}val", "")

    def test_loosens_line_spacing(self):
        docx_bytes = self._make_doc_with_tight_spacing()
        finding = _make_finding(
            criterion_id="1.4.12",
            remediation_id="spacing_fix",
            data={
                "action": "improve_text_spacing",
                "paragraph_indices": [0, 1, 2],
                "min_line_height": 1.15,
            },
        )
        result = DocxRemediator(docx_bytes).apply([finding])
        self.assertIn("spacing_fix", result.applied_remediations)
        self.assertEqual(result.errors, [])

        root = _docx_bytes_to_document_xml(result.file_bytes)
        # Paragraph 0: line should be at least 360 (1.5x default target).
        line0, rule0 = self._line_attrs(root, 0)
        self.assertEqual(rule0, "auto")
        self.assertGreaterEqual(int(line0), 360)
        # Paragraph 1: negative letter spacing zeroed.
        self.assertEqual(self._run_letter_spacing(root, 1), "0")
        # Paragraph 2 (no prior spacing) gained the loosened setting too.
        line2, rule2 = self._line_attrs(root, 2)
        self.assertEqual(rule2, "auto")
        self.assertGreaterEqual(int(line2), 360)

    def test_does_not_tighten_already_loose_paragraph(self):
        """If a paragraph is already at or above the target, leave it alone."""
        doc = Document()
        p = doc.add_paragraph("Already loose")
        pPr = p._p.get_or_add_pPr()
        spacing = etree.SubElement(pPr, f"{{{W_NS}}}spacing")
        spacing.set(f"{{{W_NS}}}line", "480")  # 2.0x — well above 1.5x default.
        spacing.set(f"{{{W_NS}}}lineRule", "auto")
        buf = io.BytesIO()
        doc.save(buf)

        finding = _make_finding(
            criterion_id="1.4.12",
            remediation_id="leave_alone",
            data={
                "action": "improve_text_spacing",
                "paragraph_indices": [0],
                "min_line_height": 1.15,
            },
        )
        result = DocxRemediator(buf.getvalue()).apply([finding])
        self.assertIn("leave_alone", result.skipped_remediations)
        root = _docx_bytes_to_document_xml(result.file_bytes)
        # Untouched at 480.
        self.assertEqual(self._line_attrs(root, 0), ("480", "auto"))

    def test_respects_target_line_height_override(self):
        docx_bytes = self._make_doc_with_tight_spacing()
        finding = _make_finding(
            criterion_id="1.4.12",
            remediation_id="custom_target",
            data={
                "action": "improve_text_spacing",
                "paragraph_indices": [0],
                "target_line_height": 2.0,
            },
        )
        result = DocxRemediator(docx_bytes).apply([finding])
        self.assertIn("custom_target", result.applied_remediations)
        root = _docx_bytes_to_document_xml(result.file_bytes)
        line0, _ = self._line_attrs(root, 0)
        self.assertEqual(int(line0), 480)  # 2.0 × 240.


# =============================================================================
# DOCX: set_content_control_titles
# =============================================================================

class TestDocxSetContentControlTitles(unittest.TestCase):
    def _make_doc_with_unnamed_sdt(self, with_alias_element: bool = False) -> bytes:
        """Insert a content control by hand so we can guarantee zero alias."""
        doc = Document()
        doc.add_paragraph("Form section")
        # Append an <w:sdt> element directly into the body.
        body = doc._body._body
        sdt = etree.SubElement(body, f"{{{W_NS}}}sdt")
        sdtPr = etree.SubElement(sdt, f"{{{W_NS}}}sdtPr")
        # Mark it as a text content control.
        etree.SubElement(sdtPr, f"{{{W_NS}}}text")
        if with_alias_element:
            # Empty-val alias — handler should still treat as "unnamed".
            alias = etree.SubElement(sdtPr, f"{{{W_NS}}}alias")
            alias.set(f"{{{W_NS}}}val", "")
        etree.SubElement(sdt, f"{{{W_NS}}}sdtContent")
        buf = io.BytesIO()
        doc.save(buf)
        return buf.getvalue()

    def _first_sdt_alias(self, root: etree._Element) -> str:
        sdt = root.find(f".//{{{W_NS}}}sdt")
        if sdt is None:
            return ""
        sdtPr = sdt.find(f"{{{W_NS}}}sdtPr")
        if sdtPr is None:
            return ""
        alias = sdtPr.find(f"{{{W_NS}}}alias")
        if alias is None:
            return ""
        return alias.get(f"{{{W_NS}}}val", "")

    def test_assigns_default_placeholder_title(self):
        docx_bytes = self._make_doc_with_unnamed_sdt()
        finding = _make_finding(
            criterion_id="4.1.2",
            remediation_id="name_controls",
            data={
                "action": "set_content_control_titles",
                "controls": [{"index": 0, "type": "text"}],
            },
        )
        result = DocxRemediator(docx_bytes).apply([finding])
        self.assertIn("name_controls", result.applied_remediations)
        self.assertEqual(result.errors, [])

        root = _docx_bytes_to_document_xml(result.file_bytes)
        self.assertEqual(self._first_sdt_alias(root), "Text 1")

    def test_replaces_empty_existing_alias(self):
        docx_bytes = self._make_doc_with_unnamed_sdt(with_alias_element=True)
        finding = _make_finding(
            criterion_id="4.1.2",
            remediation_id="fill_empty",
            data={
                "action": "set_content_control_titles",
                "controls": [{"index": 0, "type": "checkbox"}],
            },
        )
        result = DocxRemediator(docx_bytes).apply([finding])
        self.assertIn("fill_empty", result.applied_remediations)
        root = _docx_bytes_to_document_xml(result.file_bytes)
        self.assertEqual(self._first_sdt_alias(root), "Checkbox 1")

    def test_respects_title_override(self):
        docx_bytes = self._make_doc_with_unnamed_sdt()
        finding = _make_finding(
            criterion_id="4.1.2",
            remediation_id="custom_titles",
            data={
                "action": "set_content_control_titles",
                "controls": [{"index": 0, "type": "text"}],
                "titles": {"0": "Patient first name"},
            },
        )
        result = DocxRemediator(docx_bytes).apply([finding])
        self.assertIn("custom_titles", result.applied_remediations)
        root = _docx_bytes_to_document_xml(result.file_bytes)
        self.assertEqual(self._first_sdt_alias(root), "Patient first name")

    def test_preserves_existing_meaningful_alias(self):
        """If a control already has a non-empty alias, never overwrite it."""
        doc = Document()
        body = doc._body._body
        sdt = etree.SubElement(body, f"{{{W_NS}}}sdt")
        sdtPr = etree.SubElement(sdt, f"{{{W_NS}}}sdtPr")
        etree.SubElement(sdtPr, f"{{{W_NS}}}text")
        alias = etree.SubElement(sdtPr, f"{{{W_NS}}}alias")
        alias.set(f"{{{W_NS}}}val", "Existing meaningful name")
        etree.SubElement(sdt, f"{{{W_NS}}}sdtContent")
        buf = io.BytesIO()
        doc.save(buf)

        finding = _make_finding(
            criterion_id="4.1.2",
            remediation_id="dont_overwrite",
            data={
                "action": "set_content_control_titles",
                "controls": [{"index": 0, "type": "text"}],
            },
        )
        result = DocxRemediator(buf.getvalue()).apply([finding])
        self.assertIn("dont_overwrite", result.skipped_remediations)
        root = _docx_bytes_to_document_xml(result.file_bytes)
        self.assertEqual(self._first_sdt_alias(root), "Existing meaningful name")


if __name__ == "__main__":
    unittest.main()
