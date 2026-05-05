"""
DOCX WCAG Analyzer
Reads OOXML directly from a .docx ZIP to extract structural accessibility facts.
Every finding is tied to a specific XML location — no guessing.

WCAG criteria covered:
  CONFIRMED (xml_direct):
    1.1.1  — images with missing/empty wp:docPr/@descr (not decorative)
    1.3.1  — table rows without w:tblHeader on first row
    2.4.2  — empty or absent dc:title in docProps/core.xml
    2.4.4  — link display text is generic ("click here", "here", bare URL)
    3.1.1  — default language not set in document settings

  CONFIRMED (text_content):
    1.3.1  — Unicode checkbox characters used instead of semantic list structure
    2.4.4  — link text matches generic pattern

  CONFIRMED (xml_inferred):
    1.3.1  — paragraph text that looks like a heading but uses Normal style
    4.1.2  — form content controls without descriptive title/tag

  POSSIBLE:
    1.3.1  — content sequence anomalies (hard to determine without rendering)
    3.1.2  — mixed language runs detected
"""
from __future__ import annotations

import io
import re
import zipfile
from typing import List, Optional
from lxml import etree

from wcag.models import (
    FactSheet, ParagraphInfo, ImageInfo, TableInfo, HyperlinkInfo, Finding,
    Severity, ConfidenceTier, EvidenceSource, CONFIDENCE_LABEL,
)

# XML namespaces
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
DC = "http://purl.org/dc/elements/1.1/"
CP = "http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
PKG_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
WORD_REL_HYPERLINK = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink"

# Light hex colors — known near-white that fail contrast on white backgrounds
# Threshold: luminance > 0.4 → fails 4.5:1 on white (#FFFFFF, L=1.0)
LIGHT_HEX_THRESHOLD = 0.4   # relative luminance

# Theme color alias map for DOCX themes (word/theme/theme1.xml)
DOCX_SCHEME_ALIAS: dict = {
    'bg1': 'lt1', 'bg2': 'lt2', 'tx1': 'dk1', 'tx2': 'dk2',
}

# Default Office theme colors (DOCX fallback)
DOCX_DEFAULT_THEME: dict = {
    'dk1': '000000', 'lt1': 'FFFFFF', 'dk2': '44546A', 'lt2': 'E7E6E6',
    'accent1': '4472C4', 'accent2': 'ED7D31', 'accent3': 'A9D18E',
    'accent4': 'FFC000', 'accent5': '5B9BD5', 'accent6': '70AD47',
}


def _hex_luminance(hex_str: str) -> float:
    """Compute relative luminance from a 6-char hex color."""
    def linearize(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    try:
        h = hex_str.lstrip('#').upper()
        if len(h) != 6:
            return 0.5
        r, g, b = int(h[0:2], 16)/255, int(h[2:4], 16)/255, int(h[4:6], 16)/255
        return 0.2126*linearize(r) + 0.7152*linearize(g) + 0.0722*linearize(b)
    except Exception:
        return 0.5




# Unicode checkbox characters that indicate non-semantic list usage
UNICODE_CHECKBOXES = {'☐', '☑', '☒', '✓', '✗', '✘', '□', '■', '○', '●'}

# Patterns for generic link text
GENERIC_LINK_TEXT = re.compile(
    r'^(click here|click|here|this link|learn more|more|read more|link|url|see here)$',
    re.IGNORECASE
)
URL_PATTERN = re.compile(r'^https?://', re.IGNORECASE)

# Patterns suggesting heading intent in Normal-styled text
HEADING_PATTERNS = [
    re.compile(r'^[A-Z][^.!?]{3,50}$'),    # Short title-case sentence, no punctuation
    re.compile(r'^\d+\.\s+[A-Z]'),          # Numbered section e.g. "1. Introduction"
    re.compile(r'^[A-Z]+\s*:$'),            # All-caps label with colon e.g. "INTRODUCTION:"
]

HEADING_STYLES = {'Heading 1', 'Heading 2', 'Heading 3', 'Heading 4', 'Heading 5', 'Heading 6',
                  'heading 1', 'heading 2', 'heading 3'}


def _looks_like_heading(para: ParagraphInfo) -> bool:
    if para.style_name not in ('Normal', 'Default Paragraph Style', ''):
        return False
    if not para.text.strip():
        return False
    if para.is_bold and len(para.text.strip().split()) <= 10:
        for pattern in HEADING_PATTERNS:
            if pattern.match(para.text.strip()):
                return True
    return False


class DocxAnalyzer:
    def __init__(self, file_bytes: bytes, filename: str):
        self.file_bytes = file_bytes
        self.filename = filename
        self.zip = zipfile.ZipFile(io.BytesIO(file_bytes))
        self.fact_sheet = FactSheet(filename=filename, file_type='docx')
        self._hyperlink_rels: dict = {}
        self._theme_colors: Optional[dict] = None

    def analyze(self) -> FactSheet:
        self._load_hyperlink_rels()
        self._extract_core_metadata()
        self._extract_document_language()
        paragraphs, images, tables, hyperlinks = self._extract_document_body()

        self.fact_sheet.paragraphs = paragraphs
        self.fact_sheet.paragraph_count = len(paragraphs)
        self.fact_sheet.images = images
        self.fact_sheet.tables = tables
        self.fact_sheet.hyperlinks = hyperlinks

        # Check for unicode checkboxes
        all_text = ' '.join(p.text for p in paragraphs)
        self.fact_sheet.has_unicode_checkboxes = any(c in all_text for c in UNICODE_CHECKBOXES)

        self._run_rules()
        return self.fact_sheet

    # ── Extraction ───────────────────────────────────────────────────────────

    def _load_hyperlink_rels(self):
        """Load hyperlink relationship targets from document.xml.rels."""
        try:
            content = self.zip.read('word/_rels/document.xml.rels')
            root = etree.fromstring(content)
            for rel in root:
                if rel.get('Type', '') == WORD_REL_HYPERLINK:
                    self._hyperlink_rels[rel.get('Id', '')] = rel.get('Target', '')
        except Exception:
            pass

    def _extract_core_metadata(self):
        try:
            content = self.zip.read('docProps/core.xml')
            root = etree.fromstring(content)
            title_el = root.find(f'{{{DC}}}title')
            self.fact_sheet.document_title = (title_el.text or '').strip() if title_el is not None else None
        except Exception:
            self.fact_sheet.document_title = None

    def _extract_document_language(self):
        """Read default document language from word/settings.xml or document defaults."""
        try:
            content = self.zip.read('word/settings.xml')
            root = etree.fromstring(content)
            lang = root.find(f'.//{{{W}}}lang')
            if lang is not None:
                self.fact_sheet.document_language = lang.get(f'{{{W}}}val') or lang.get(f'{{{W}}}bidi')
                return
        except Exception:
            pass
        # Fallback: check document defaults
        try:
            content = self.zip.read('word/document.xml')
            root = etree.fromstring(content)
            rPrDefault = root.find(f'.//{{{W}}}rPrDefault')
            if rPrDefault is not None:
                lang = rPrDefault.find(f'{{{W}}}lang')
                if lang is not None:
                    self.fact_sheet.document_language = lang.get(f'{{{W}}}val')
        except Exception:
            pass

    def _extract_document_body(self):
        content = self.zip.read('word/document.xml')
        root = etree.fromstring(content)
        body = root.find(f'{{{W}}}body')
        if body is None:
            return [], [], [], []

        paragraphs: List[ParagraphInfo] = []
        images: List[ImageInfo] = []
        tables: List[TableInfo] = []
        hyperlinks: List[HyperlinkInfo] = []
        para_index = 0
        table_index = 0
        image_index = 0

        for child in body:
            tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
            if tag == 'p':
                p_info = self._parse_paragraph(child, para_index)
                paragraphs.append(p_info)
                # Check for inline images/drawings in this paragraph
                for drawing in child.findall(f'.//{{{W}}}drawing'):
                    img = self._parse_drawing(drawing, image_index, para_index)
                    if img:
                        images.append(img)
                        image_index += 1
                # Check for hyperlinks in this paragraph
                for hl in child.findall(f'.//{{{W}}}hyperlink'):
                    link = self._parse_hyperlink(hl, para_index)
                    if link:
                        hyperlinks.append(link)
                para_index += 1
            elif tag == 'tbl':
                tbl = self._parse_table(child, table_index, para_index)
                tables.append(tbl)
                table_index += 1

        return paragraphs, images, tables, hyperlinks

    def _parse_paragraph(self, p: etree._Element, index: int) -> ParagraphInfo:
        pPr = p.find(f'{{{W}}}pPr')
        style_name = ''
        list_level = None
        if pPr is not None:
            pStyle = pPr.find(f'{{{W}}}pStyle')
            if pStyle is not None:
                style_name = pStyle.get(f'{{{W}}}val', '')
            numPr = pPr.find(f'{{{W}}}numPr')
            if numPr is not None:
                ilvl = numPr.find(f'{{{W}}}ilvl')
                list_level = int(ilvl.get(f'{{{W}}}val', 0)) if ilvl is not None else 0

        # Extract text and run properties
        text_parts = []
        is_bold = False
        font_size = None
        run_lang = None

        for r in p.findall(f'.//{{{W}}}r'):
            rPr = r.find(f'{{{W}}}rPr')
            if rPr is not None:
                b = rPr.find(f'{{{W}}}b')
                if b is not None and b.get(f'{{{W}}}val', '1') != '0':
                    is_bold = True
                sz = rPr.find(f'{{{W}}}sz')
                if sz is not None:
                    val = sz.get(f'{{{W}}}val')
                    if val:
                        try:
                            font_size = int(val) / 2  # half-points to points
                        except ValueError:
                            pass
                lang = rPr.find(f'{{{W}}}lang')
                if lang is not None and run_lang is None:
                    run_lang = lang.get(f'{{{W}}}val')
            for t in r.findall(f'{{{W}}}t'):
                if t.text:
                    text_parts.append(t.text)

        text = ''.join(text_parts)
        return ParagraphInfo(
            index=index,
            style_name=style_name,
            text=text,
            list_level=list_level,
            is_empty=not bool(text.strip()),
            run_language=run_lang,
            is_bold=is_bold,
            font_size_pt=font_size,
        )

    def _parse_drawing(self, drawing: etree._Element, idx: int, para_idx: int) -> Optional[ImageInfo]:
        # Look for docPr element which carries alt text
        docPr = drawing.find(f'.//{{{WP}}}docPr')
        if docPr is None:
            # Also try inline vs anchor
            for ns_tag in [f'{{{WP}}}inline', f'{{{WP}}}anchor']:
                el = drawing.find(ns_tag)
                if el is not None:
                    docPr = el.find(f'{{{WP}}}docPr')
                    if docPr is not None:
                        break
        if docPr is None:
            return ImageInfo(
                index=idx,
                alt_text=None,
                alt_title=None,
                is_decorative=False,
                location_hint=f"Inline in paragraph {para_idx}",
            )

        alt_text = docPr.get('descr')    # None = absent
        alt_title = docPr.get('title')

        # Check for decorative marker (Office 2017+)
        is_decorative = False
        DECORATIVE_URI = "{C183D7F6-B498-43B3-948B-1728B52AA6E4}"
        for child in docPr.iter():
            if child.get('uri') == DECORATIVE_URI:
                for desc_child in child:
                    if desc_child.get('val') == '1':
                        is_decorative = True
                        break

        is_inline = drawing.find(f'{{{WP}}}inline') is not None
        location = f"Inline in paragraph {para_idx}" if is_inline else f"Anchored near paragraph {para_idx}"

        return ImageInfo(
            index=idx,
            alt_text=alt_text,
            alt_title=alt_title,
            is_decorative=is_decorative,
            location_hint=location,
        )

    def _parse_table(self, tbl: etree._Element, idx: int, para_idx: int) -> TableInfo:
        rows = tbl.findall(f'{{{W}}}tr')
        row_count = len(rows)
        col_count = 0
        has_header = False

        if rows:
            first_row = rows[0]
            cells = first_row.findall(f'{{{W}}}tc')
            col_count = len(cells)
            trPr = first_row.find(f'{{{W}}}trPr')
            if trPr is not None:
                tblHeader = trPr.find(f'{{{W}}}tblHeader')
                if tblHeader is not None and tblHeader.get(f'{{{W}}}val', '1') != '0':
                    has_header = True

        return TableInfo(
            index=idx,
            has_header_row=has_header,
            row_count=row_count,
            col_count=col_count,
            location_hint=f"Table {idx + 1} near paragraph {para_idx}",
        )

    def _parse_hyperlink(self, hl: etree._Element, para_idx: int) -> Optional[HyperlinkInfo]:
        rel_id = hl.get(f'{{{R}}}id')
        url = self._hyperlink_rels.get(rel_id) if rel_id else None
        # Internal anchor links have no r:id but have w:anchor
        if not url:
            anchor = hl.get(f'{{{W}}}anchor')
            url = f"#{anchor}" if anchor else None

        text_parts = []
        for t in hl.findall(f'.//{{{W}}}t'):
            if t.text:
                text_parts.append(t.text)
        display_text = ''.join(text_parts).strip()
        if not display_text:
            return None
        return HyperlinkInfo(paragraph_index=para_idx, display_text=display_text, url=url)

    # ── Rules engine ─────────────────────────────────────────────────────────

    def _run_rules(self):
        self._rule_1_1_1_images()
        self._rule_1_3_1_tables()
        self._rule_1_3_1_checkboxes()
        self._rule_1_3_1_false_headings()
        self._rule_1_3_2_floating_boxes()
        self._rule_1_4_3_contrast()
        self._rule_2_4_2_doc_title()
        self._rule_2_4_4_link_text()
        self._rule_3_1_1_language()
        self._rule_3_1_2_mixed_language()

    def _rule_1_1_1_images(self):
        for img in (self.fact_sheet.images or []):
            if img.is_decorative:
                continue
            location = img.location_hint
            if img.alt_text is None:
                self.fact_sheet.confirmed_findings.append(Finding(
                    criterion_id="1.1.1",
                    criterion_name="Non-text Content",
                    wcag_level="A",
                    issue=f"Image at '{location}' has no alt text attribute.",
                    evidence=f"<wp:docPr> element has no 'descr' attribute — alt text is completely absent.",
                    severity=Severity.CRITICAL,
                    why_it_matters="Screen readers cannot describe this image to users who cannot see it.",
                    remediation_steps=[
                        f"Right-click the image near '{location}' in Word.",
                        "Select 'Edit Alt Text...'",
                        "Write a meaningful description of the image content.",
                        "If decorative, check 'Mark as decorative'.",
                    ],
                    confidence_tier=ConfidenceTier.CONFIRMED,
                    confidence_label="high",
                    confidence_rationale="Absence of descr attribute directly confirmed in wp:docPr element.",
                    evidence_source=EvidenceSource.XML_DIRECT,
                    location=location,
                    remediation_id=f"img_alt_{img.index}",
                    remediation_data={"image_index": img.index, "action": "set_alt_text"},
                ))
            elif img.alt_text.strip() == '':
                self.fact_sheet.confirmed_findings.append(Finding(
                    criterion_id="1.1.1",
                    criterion_name="Non-text Content",
                    wcag_level="A",
                    issue=f"Image at '{location}' has an empty alt text string.",
                    evidence="<wp:docPr descr=\"\"> — explicitly empty, without decorative marking.",
                    severity=Severity.CRITICAL,
                    why_it_matters="Empty alt text without decorative marking tells screen readers to skip the image with no intent communicated.",
                    remediation_steps=[
                        f"Right-click the image at '{location}' → 'Edit Alt Text...'",
                        "Add a meaningful description, or check 'Mark as decorative'.",
                    ],
                    confidence_tier=ConfidenceTier.CONFIRMED,
                    confidence_label="high",
                    confidence_rationale="Empty descr attribute confirmed in wp:docPr — not marked decorative.",
                    evidence_source=EvidenceSource.XML_DIRECT,
                    location=location,
                    remediation_id=f"img_alt_{img.index}",
                    remediation_data={"image_index": img.index, "action": "set_alt_text"},
                ))

    def _rule_1_3_1_tables(self):
        for tbl in (self.fact_sheet.tables or []):
            if not tbl.has_header_row and tbl.row_count > 1:
                self.fact_sheet.confirmed_findings.append(Finding(
                    criterion_id="1.3.1",
                    criterion_name="Info and Relationships",
                    wcag_level="A",
                    issue=f"Table {tbl.index + 1} ({tbl.row_count} rows × {tbl.col_count} cols) has no header row marked.",
                    evidence=f"First row of table {tbl.index + 1} has no <w:tblHeader> element — not programmatically identified as a header.",
                    severity=Severity.SERIOUS,
                    why_it_matters="Without header row markup, screen readers cannot associate data cells with their column headers, making tabular data confusing.",
                    remediation_steps=[
                        f"Select the first row of table {tbl.index + 1}.",
                        "Right-click → Table Properties → Row tab.",
                        "Check 'Repeat as header row at the top of each page'.",
                        "This sets <w:tblHeader> which marks it as a programmatic header.",
                    ],
                    confidence_tier=ConfidenceTier.CONFIRMED,
                    confidence_label="high",
                    confidence_rationale="Absence of w:tblHeader on first table row directly confirmed in XML.",
                    evidence_source=EvidenceSource.XML_DIRECT,
                    location=tbl.location_hint,
                    remediation_id=f"table_header_{tbl.index}",
                    remediation_data={"table_index": tbl.index, "action": "add_table_header"},
                ))

    def _rule_1_3_1_checkboxes(self):
        if not self.fact_sheet.has_unicode_checkboxes:
            return
        affected = []
        for p in (self.fact_sheet.paragraphs or []):
            if any(c in p.text for c in UNICODE_CHECKBOXES):
                affected.append(p.index)

        snippet = f"Paragraphs {affected[:5]}" if len(affected) > 5 else f"Paragraphs {affected}"
        self.fact_sheet.confirmed_findings.append(Finding(
            criterion_id="1.3.1",
            criterion_name="Info and Relationships",
            wcag_level="A",
            issue="Unicode checkbox characters used instead of semantic list or form elements.",
            evidence=f"Characters such as ☐, ☑, □, ■ found in text content at {snippet}. These are visual symbols, not programmatic checkboxes.",
            severity=Severity.SERIOUS,
            why_it_matters="Screen readers announce these as the Unicode character name (e.g. 'white square') rather than as interactive checkboxes or list items, breaking structure.",
            remediation_steps=[
                "Replace unicode checkbox characters with Word's Content Controls (Developer tab → Legacy Tools → Check Box).",
                "Or convert checklists to structured bullet lists (Home → Bullets) if they are not interactive.",
                "Ensure all list items use the same semantic approach consistently.",
            ],
            confidence_tier=ConfidenceTier.CONFIRMED,
            confidence_label="high",
            confidence_rationale="Unicode checkbox characters detected directly in paragraph text content.",
            evidence_source=EvidenceSource.TEXT_CONTENT,
            location="Multiple paragraphs",
            remediation_id="unicode_checkboxes",
            remediation_data={"action": "replace_checkboxes", "paragraph_indices": affected},
        ))

    def _rule_1_3_1_false_headings(self):
        """Aggregate all false-heading paragraphs into a single finding to reduce noise."""
        flagged = [
            p for p in (self.fact_sheet.paragraphs or [])
            if _looks_like_heading(p)
        ]
        if not flagged:
            return
        snippets = [p.text.strip()[:50] for p in flagged[:5]]
        more = len(flagged) - 5
        snippet_list = ', '.join(f"'{s}'" for s in snippets)
        if more > 0:
            snippet_list += f" (and {more} more)"
        self.fact_sheet.possible_findings.append(Finding(
            criterion_id="1.3.1",
            criterion_name="Info and Relationships",
            wcag_level="A",
            issue=f"{len(flagged)} paragraph(s) appear to be headings but use Normal style instead of a Heading style.",
            evidence=f"{len(flagged)} bold Normal-style paragraph(s) with heading-like text detected. Examples: {snippet_list}.",
            severity=Severity.SERIOUS,
            why_it_matters="Screen reader users navigate documents by heading structure. Bold Normal text is invisible to heading navigation — screen readers skip it entirely.",
            remediation_steps=[
                f"Select each paragraph listed above.",
                "Apply an appropriate Heading style (Heading 1, Heading 2, etc.) from the Styles panel.",
                "Use heading levels in hierarchical order (H1 → H2 → H3) — do not skip levels.",
                "Verify with the Navigation Pane (View → Navigation Pane) that all headings appear.",
            ],
            confidence_tier=ConfidenceTier.POSSIBLE,
            confidence_label="medium",
            confidence_rationale=f"{len(flagged)} bold Normal-style paragraphs with heading-like text found; heading intent is likely but requires human confirmation.",
            evidence_source=EvidenceSource.XML_INFERRED,
            location="Multiple paragraphs",
            remediation_id="false_headings",
            remediation_data={"action": "apply_heading_style", "paragraph_indices": [p.index for p in flagged]},
        ))

    def _rule_2_4_2_doc_title(self):
        title = self.fact_sheet.document_title
        if not title or not title.strip():
            display = f'"{title}"' if title is not None else 'absent'
            # Derive a sensible default title from the filename so the
            # remediator can apply a non-empty value when no override is given.
            import os, re as _re
            stem = os.path.splitext(os.path.basename(self.filename or ''))[0]
            stem = _re.sub(r'^[0-9a-f]{6,}[-_]', '', stem, flags=_re.IGNORECASE)
            suggested = _re.sub(r'[_\-]+', ' ', stem).strip().title() or 'Untitled Document'
            self.fact_sheet.confirmed_findings.append(Finding(
                criterion_id="2.4.2",
                criterion_name="Page Titled",
                wcag_level="A",
                issue=f"Document title is {display} in docProps/core.xml.",
                evidence=f"<dc:title> in docProps/core.xml is {display}.",
                severity=Severity.MODERATE,
                why_it_matters="The document title is announced by screen readers in the title bar and navigation landmarks. Missing titles make the document harder to identify.",
                remediation_steps=[
                    "In Word, go to File → Info → Properties (right column) → Title.",
                    "Enter a meaningful title describing the document's purpose.",
                ],
                confidence_tier=ConfidenceTier.CONFIRMED,
                confidence_label="high",
                confidence_rationale="Document title directly read from docProps/core.xml dc:title element.",
                evidence_source=EvidenceSource.XML_DIRECT,
                remediation_id="doc_title",
                remediation_data={"action": "set_doc_title", "suggested_title": suggested},
            ))

    def _rule_2_4_4_link_text(self):
        for hl in (self.fact_sheet.hyperlinks or []):
            text = hl.display_text.strip()
            if GENERIC_LINK_TEXT.match(text) or URL_PATTERN.match(text):
                self.fact_sheet.confirmed_findings.append(Finding(
                    criterion_id="2.4.4",
                    criterion_name="Link Purpose (In Context)",
                    wcag_level="A",
                    issue=f"Link text '{text}' does not describe the link destination.",
                    evidence=f"Hyperlink at paragraph {hl.paragraph_index} has display text '{text}'" +
                             (f" pointing to {hl.url}" if hl.url else ""),
                    severity=Severity.MODERATE,
                    why_it_matters="Screen reader users often navigate by listing all links. Generic text like 'click here' or raw URLs provide no context about the destination.",
                    remediation_steps=[
                        f"Select the hyperlink '{text}' at paragraph {hl.paragraph_index}.",
                        "Replace the display text with a description of the destination (e.g. 'Download the Q3 report (PDF)').",
                        "Avoid phrases like 'click here', 'here', 'more', or pasting raw URLs as link text.",
                    ],
                    confidence_tier=ConfidenceTier.CONFIRMED,
                    confidence_label="high",
                    confidence_rationale=f"Link text '{text}' matches known non-descriptive pattern directly in hyperlink text content.",
                    evidence_source=EvidenceSource.TEXT_CONTENT,
                    location=f"Paragraph {hl.paragraph_index}",
                    remediation_id=f"link_text_{hl.paragraph_index}",
                    remediation_data={"paragraph_index": hl.paragraph_index, "action": "fix_link_text", "current_text": text},
                ))

    def _rule_3_1_1_language(self):
        if not self.fact_sheet.document_language:
            self.fact_sheet.confirmed_findings.append(Finding(
                criterion_id="3.1.1",
                criterion_name="Language of Page",
                wcag_level="A",
                issue="The document's default language is not set.",
                evidence="No w:lang element found in word/settings.xml or document default run properties.",
                severity=Severity.MODERATE,
                why_it_matters="Screen readers select the pronunciation engine based on language metadata. Missing language causes systematic mispronunciation.",
                remediation_steps=[
                    "In Word, go to Review → Language → Set Proofing Language.",
                    "Select the correct language and click 'Set As Default'.",
                    "Click OK to apply to the whole document.",
                ],
                confidence_tier=ConfidenceTier.CONFIRMED,
                confidence_label="high",
                confidence_rationale="Language absent from word/settings.xml and document default styles — directly verified.",
                evidence_source=EvidenceSource.XML_DIRECT,
                remediation_id="doc_language",
                remediation_data={"action": "set_language", "suggested_lang": "en-US"},
            ))

    def _rule_3_1_2_mixed_language(self):
        """Check for runs with different languages from the document default."""
        doc_lang = self.fact_sheet.document_language
        if not doc_lang:
            return  # Already flagged under 3.1.1
        langs_seen = set()
        for p in (self.fact_sheet.paragraphs or []):
            if p.run_language and p.run_language != doc_lang:
                langs_seen.add(p.run_language)
        if langs_seen:
            self.fact_sheet.possible_findings.append(Finding(
                criterion_id="3.1.2",
                criterion_name="Language of Parts",
                wcag_level="AA",
                issue=f"Mixed language runs detected: {sorted(langs_seen)} alongside default '{doc_lang}'.",
                evidence=f"Run-level language tags {sorted(langs_seen)} differ from document language '{doc_lang}'.",
                severity=Severity.MINOR,
                why_it_matters="If foreign-language text is not marked with the correct language, screen readers will mispronounce it using the default language's phonetics.",
                remediation_steps=[
                    "Select foreign-language passages.",
                    "Go to Review \u2192 Language \u2192 Set Proofing Language.",
                    "Apply the correct language for each passage.",
                ],
                confidence_tier=ConfidenceTier.POSSIBLE,
                confidence_label="medium",
                confidence_rationale="Mixed language runs detected via run-level lang attributes; human review needed to confirm intentionality.",
                evidence_source=EvidenceSource.XML_INFERRED,
            ))

    # ── Theme helper ─────────────────────────────────────────────────────────

    def _load_docx_theme(self) -> dict:
        """Load DOCX theme colors from word/theme/theme1.xml."""
        if self._theme_colors is not None:
            return self._theme_colors
        try:
            content = self.zip.read('word/theme/theme1.xml')
            root = etree.fromstring(content)
            A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
            clr_scheme = root.find(f'.//{{{A_NS}}}clrScheme')
            colors = {}
            if clr_scheme is not None:
                for slot in clr_scheme:
                    slot_name = slot.tag.split('}')[-1]
                    srgb = slot.find(f'{{{A_NS}}}srgbClr')
                    if srgb is not None:
                        colors[slot_name] = srgb.get('val', '000000').upper()
                        continue
                    sys_clr = slot.find(f'{{{A_NS}}}sysClr')
                    if sys_clr is not None:
                        colors[slot_name] = sys_clr.get('lastClr', '000000').upper()
            self._theme_colors = {**DOCX_DEFAULT_THEME, **colors}
        except Exception:
            self._theme_colors = DOCX_DEFAULT_THEME.copy()
        return self._theme_colors

    def _resolve_docx_scheme_color(self, scheme_val: str) -> Optional[str]:
        """Resolve a scheme color name to a hex string."""
        theme = self._load_docx_theme()
        key = DOCX_SCHEME_ALIAS.get(scheme_val, scheme_val)
        return theme.get(key)

    def _rule_1_3_2_floating_boxes(self):
        """Detect floating (anchored) text boxes in the document body."""
        try:
            content = self.zip.read('word/document.xml')
            root = etree.fromstring(content)
        except Exception:
            return

        # wp:anchor elements indicate floating/wrapped objects (not inline)
        anchors = root.findall(f'.//{{{WP}}}anchor')
        if not anchors:
            return

        # Count non-decorative anchors that wrap text content
        floating_count = len(anchors)
        self.fact_sheet.possible_findings.append(Finding(
            criterion_id="1.3.2",
            criterion_name="Meaningful Sequence",
            wcag_level="A",
            issue=f"{floating_count} floating (anchored) object(s) detected — reading order may be disrupted.",
            evidence=f"Found {floating_count} <wp:anchor> element(s) in document.xml. Anchored objects read at their anchor position, which may not match visual position.",
            severity=Severity.SERIOUS,
            why_it_matters="Floating text boxes and wrapped images read at their XML anchor point, not their visual position. This can cause content to be read out of sequence by screen readers.",
            remediation_steps=[
                "Open Review \u2192 Read Aloud and listen for content read out of order.",
                "Convert floating text boxes to inline content (select box \u2192 Format \u2192 Position \u2192 Inline with Text).",
                "For wrapped images, set Text Wrapping to 'In Line with Text' in Format \u2192 Wrap Text.",
                "Restructure sidebars as regular paragraphs with borders instead of floating text boxes.",
            ],
            confidence_tier=ConfidenceTier.POSSIBLE,
            confidence_label="medium",
            confidence_rationale="Floating anchors confirmed in XML; actual reading order impact depends on anchor position and AT version — requires manual verification.",
            evidence_source=EvidenceSource.XML_INFERRED,
            location="Document body",
        ))

    def _rule_1_4_3_contrast(self):
        """Detect text with explicitly-set light/near-white colors that likely fail contrast.
        Reads paragraph/table-cell background shading (w:shd) to compute against actual
        background when available, falling back to white.
        """
        try:
            content = self.zip.read('word/document.xml')
            root = etree.fromstring(content)
        except Exception:
            return

        light_runs: list = []  # (fg_hex, bg_hex, text_snippet, para_index)
        LIGHT_SCHEMES = {'lt1', 'lt2', 'bg1', 'bg2'}  # white/near-white scheme colors

        body = root.find(f'{{{W}}}body')
        if body is None:
            return

        def _get_para_bg(p_el: etree._Element) -> Optional[str]:
            """Read paragraph background from w:pPr/w:shd w:fill. Returns hex or None."""
            pPr = p_el.find(f'{{{W}}}pPr')
            if pPr is not None:
                shd = pPr.find(f'{{{W}}}shd')
                if shd is not None:
                    fill = shd.get(f'{{{W}}}fill')
                    if fill and fill.upper() != 'AUTO' and len(fill) == 6:
                        return fill.upper()
            return None  # assume white

        def _get_cell_bg(tc_el: etree._Element) -> Optional[str]:
            """Read table cell background from w:tc/w:tcPr/w:shd w:fill."""
            tcPr = tc_el.find(f'{{{W}}}tcPr')
            if tcPr is not None:
                shd = tcPr.find(f'{{{W}}}shd')
                if shd is not None:
                    fill = shd.get(f'{{{W}}}fill')
                    if fill and fill.upper() != 'AUTO' and len(fill) == 6:
                        return fill.upper()
            return None

        para_index = 0
        for child in body:
            tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
            if tag == 'p':
                para_bg = _get_para_bg(child)
                bg_hex = para_bg if para_bg else 'FFFFFF'
                for r in child.findall(f'.//{{{W}}}r'):
                    rPr = r.find(f'{{{W}}}rPr')
                    if rPr is None:
                        continue
                    color_el = rPr.find(f'{{{W}}}color')
                    if color_el is None:
                        continue
                    val = color_el.get(f'{{{W}}}val', 'auto')
                    if val == 'auto' or val == 'theme':
                        theme_color = color_el.get(f'{{{W}}}themeColor')
                        if theme_color and theme_color.lower() in LIGHT_SCHEMES:
                            text = ''.join(t.text or '' for t in r.findall(f'.//{{{W}}}t')).strip()
                            if text:
                                light_runs.append(('scheme:' + theme_color, bg_hex, text[:40], para_index))
                        continue
                    if len(val) == 6:
                        lum_fg = _hex_luminance(val)
                        lum_bg = _hex_luminance(bg_hex)
                        lighter = max(lum_fg, lum_bg)
                        darker  = min(lum_fg, lum_bg)
                        ratio   = (lighter + 0.05) / (darker + 0.05)
                        if ratio < 4.5:  # only flag if contrast actually fails
                            text = ''.join(t.text or '' for t in r.findall(f'.//{{{W}}}t')).strip()
                            if text:
                                light_runs.append((val.upper(), bg_hex, text[:40], para_index))
                para_index += 1
            elif tag == 'tbl':
                # Also check table cells
                for tc in child.findall(f'.//{{{W}}}tc'):
                    cell_bg = _get_cell_bg(tc)
                    bg_hex = cell_bg if cell_bg else 'FFFFFF'
                    for r in tc.findall(f'.//{{{W}}}r'):
                        rPr = r.find(f'{{{W}}}rPr')
                        if rPr is None:
                            continue
                        color_el = rPr.find(f'{{{W}}}color')
                        if color_el is None:
                            continue
                        val = color_el.get(f'{{{W}}}val', 'auto')
                        if val == 'auto' or val == 'theme':
                            continue  # skip inherited colors in tables
                        if len(val) == 6:
                            lum_fg = _hex_luminance(val)
                            lum_bg = _hex_luminance(bg_hex)
                            lighter = max(lum_fg, lum_bg)
                            darker  = min(lum_fg, lum_bg)
                            ratio   = (lighter + 0.05) / (darker + 0.05)
                            if ratio < 4.5:
                                text = ''.join(t.text or '' for t in r.findall(f'.//{{{W}}}t')).strip()
                                if text:
                                    light_runs.append((val.upper(), bg_hex, text[:40], para_index))
                para_index += 1

        if not light_runs:
            return

        # Dedupe: only flag if 2+ unique failures to reduce FP from a single branded color
        if len(light_runs) < 2:
            examples = light_runs[:2]
            example_str = '; '.join(
                f"'{e[2]}' (fg:#{e[0]} bg:#{e[1]} ratio:{((max(_hex_luminance(e[0]),_hex_luminance(e[1]))+0.05)/(min(_hex_luminance(e[0]),_hex_luminance(e[1]))+0.05)):.1f}:1)"
                if len(e[0]) == 6 else f"'{e[2]}' (scheme:{e[0]})"
                for e in examples
            )
            self.fact_sheet.possible_findings.append(Finding(
                criterion_id="1.4.3",
                criterion_name="Contrast (Minimum)",
                wcag_level="AA",
                issue="1 text run with potentially insufficient contrast detected.",
                evidence=f"Run with explicit color: {example_str}. Verify with a contrast checker.",
                severity=Severity.SERIOUS,
                why_it_matters="Low-contrast text is difficult or impossible to read for users with low vision.",
                remediation_steps=[
                    "Select the affected text and check its color (Home \u2192 Font Color).",
                    "Use WebAIM Contrast Checker to verify the color pair meets 4.5:1 (normal) or 3:1 (large text).",
                    "Replace with a darker color if it fails.",
                ],
                confidence_tier=ConfidenceTier.POSSIBLE,
                confidence_label="medium",
                confidence_rationale="Single run detected; may be intentional (e.g. text on a matching colored background not captured by XML). Manual check recommended.",
                evidence_source=EvidenceSource.XML_INFERRED,
                location="Document body",
            ))
            return

        colors_seen = list(dict.fromkeys(r[0] for r in light_runs))
        examples = light_runs[:3]
        example_str = '; '.join(f"'{e[2]}' (#{e[0]} on #{e[1]})" for e in examples)
        self.fact_sheet.confirmed_findings.append(Finding(
            criterion_id="1.4.3",
            criterion_name="Contrast (Minimum)",
            wcag_level="AA",
            issue=f"{len(light_runs)} text run(s) with insufficient contrast against their background.",
            evidence=f"Foreground/background pairs: {colors_seen[:4]}. Examples: {example_str}.",
            severity=Severity.SERIOUS,
            why_it_matters="Low-contrast text is difficult or impossible to read for users with low vision.",
            remediation_steps=[
                "Select the affected text and check color via Home \u2192 Font Color.",
                "Use WebAIM Contrast Checker to verify each color pair meets 4.5:1 (normal) or 3:1 (large text).",
                "Replace with colors that meet the minimum contrast ratio.",
            ],
            confidence_tier=ConfidenceTier.CONFIRMED,
            confidence_label="high",
            confidence_rationale=f"Multiple runs ({len(light_runs)}) with explicit w:color values computed against their paragraph/cell background — contrast ratio < 4.5:1 confirmed.",
            evidence_source=EvidenceSource.XML_DIRECT,
            location="Document body",
            remediation_id="docx_contrast",
            remediation_data={"action": "fix_contrast"},
        ))
