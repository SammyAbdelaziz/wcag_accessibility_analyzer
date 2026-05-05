"""
WCAG Analyzer — Data Models
All findings, fact sheets, and remediation results flow through these types.
Evidence source determines confidence tier automatically — no guessing.
"""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict, Any
from enum import Enum


class Severity(str, Enum):
    CRITICAL = "critical"
    SERIOUS = "serious"
    MODERATE = "moderate"
    MINOR = "minor"


class ConfidenceTier(str, Enum):
    CONFIRMED = "confirmed"   # Directly readable from XML — auditable
    POSSIBLE = "possible"     # Structurally plausible but requires manual verification


class EvidenceSource(str, Enum):
    XML_DIRECT = "xml_direct"           # Read directly from XML attribute/element value
    XML_INFERRED = "xml_inferred"       # Derived logically from XML structure (e.g. z-order)
    TEXT_CONTENT = "text_content"       # Observed in extracted text content
    THEME_RESOLVED = "theme_resolved"   # Color hex resolved through full theme chain


# Maps evidence source to display confidence label
CONFIDENCE_LABEL: Dict[EvidenceSource, str] = {
    EvidenceSource.XML_DIRECT: "high",
    EvidenceSource.XML_INFERRED: "medium",
    EvidenceSource.TEXT_CONTENT: "medium",
    EvidenceSource.THEME_RESOLVED: "high",
}


@dataclass
class Finding:
    criterion_id: str           # e.g. "1.1.1"
    criterion_name: str         # e.g. "Non-text Content"
    wcag_level: str             # "A", "AA", "AAA"
    issue: str                  # Plain language description of what is wrong
    evidence: Optional[str]     # Specific quote or observation; None for possible findings
    severity: Severity
    why_it_matters: str
    remediation_steps: List[str]
    confidence_tier: ConfidenceTier
    confidence_label: str       # "high" / "medium" / "low" for display
    confidence_rationale: str   # One sentence explaining certainty level
    evidence_source: EvidenceSource
    location: Optional[str] = None          # e.g. "Slide 2 — Shape 'Picture 3'"
    remediation_id: Optional[str] = None    # Machine-readable ID for apply_remediations
    remediation_data: Optional[Dict] = None # Structured data needed to apply the fix

    def to_dict(self) -> Dict:
        return {
            "criterion_id": self.criterion_id,
            "criterion_name": self.criterion_name,
            "wcag_level": self.wcag_level,
            "issue": self.issue,
            "evidence": self.evidence,
            "severity": self.severity.value,
            "why_it_matters": self.why_it_matters,
            "remediation_steps": self.remediation_steps,
            "confidence_tier": self.confidence_tier.value,
            "confidence_label": self.confidence_label,
            "confidence_rationale": self.confidence_rationale,
            "evidence_source": self.evidence_source.value,
            "location": self.location,
            "remediation_id": self.remediation_id,
        }


@dataclass
class ShapeInfo:
    """Extracted metadata for a single shape in a PPTX slide."""
    shape_id: int
    shape_name: str
    shape_type: str             # "image" | "text" | "title" | "body" | "chart" | "table" | "freeform_text" | "group"
    placeholder_type: Optional[str]   # "title" | "body" | "ctrTitle" | "subTitle" | None (= freeform)
    alt_text: Optional[str]           # None = descr attribute absent; "" = explicitly empty
    is_decorative: bool
    z_order: int                      # Index in spTree (0 = first = furthest back)
    slide_number: int
    text_content: Optional[str]
    list_levels: Optional[List[int]]  # Paragraph list-level values (0 = outermost)
    has_content: bool = True          # False for empty placeholders


@dataclass
class ParagraphInfo:
    """Extracted metadata for a single paragraph in a DOCX."""
    index: int
    style_name: str             # "Normal" | "Heading 1" | "Heading 2" | "List Paragraph" | etc.
    text: str
    list_level: Optional[int]
    is_empty: bool
    run_language: Optional[str] # Language tag on first run (e.g. "en-US")
    is_bold: bool = False
    font_size_pt: Optional[float] = None


@dataclass
class HyperlinkInfo:
    paragraph_index: int
    display_text: str
    url: Optional[str]


@dataclass
class ImageInfo:
    """An embedded image or drawing in a DOCX."""
    index: int
    alt_text: Optional[str]    # None = descr attribute absent
    alt_title: Optional[str]
    is_decorative: bool
    location_hint: str         # "Inline in paragraph N" | "Anchored near paragraph N"


@dataclass
class TableInfo:
    index: int
    has_header_row: bool        # True if <w:tblHeader> present on first row
    row_count: int
    col_count: int
    location_hint: str


@dataclass
class FactSheet:
    filename: str
    file_type: str              # "pptx" | "docx"

    # PPTX-specific
    slide_count: Optional[int] = None
    slides: Optional[List[List[ShapeInfo]]] = None

    # DOCX-specific
    paragraph_count: Optional[int] = None
    paragraphs: Optional[List[ParagraphInfo]] = None
    images: Optional[List[ImageInfo]] = None
    tables: Optional[List[TableInfo]] = None
    hyperlinks: Optional[List[HyperlinkInfo]] = None

    # Common
    document_title: Optional[str] = None
    document_language: Optional[str] = None
    has_unicode_checkboxes: bool = False

    # Findings (populated by rules engine)
    confirmed_findings: List[Finding] = field(default_factory=list)
    possible_findings: List[Finding] = field(default_factory=list)

    def to_dict(self) -> Dict:
        confirmed = sorted(self.confirmed_findings,
                           key=lambda f: (f.criterion_id, f.severity.value))
        possible = sorted(self.possible_findings,
                          key=lambda f: (f.criterion_id, f.severity.value))
        return {
            "filename": self.filename,
            "file_type": self.file_type,
            "slide_count": self.slide_count,
            "paragraph_count": self.paragraph_count,
            "document_title": self.document_title,
            "document_language": self.document_language,
            "has_unicode_checkboxes": self.has_unicode_checkboxes,
            "summary": {
                "confirmed_count": len(confirmed),
                "possible_count": len(possible),
                "by_severity": {
                    "critical": sum(1 for f in confirmed if f.severity == Severity.CRITICAL),
                    "serious": sum(1 for f in confirmed if f.severity == Severity.SERIOUS),
                    "moderate": sum(1 for f in confirmed if f.severity == Severity.MODERATE),
                    "minor": sum(1 for f in confirmed if f.severity == Severity.MINOR),
                },
            },
            "confirmed_findings": [f.to_dict() for f in confirmed],
            "possible_findings": [f.to_dict() for f in possible],
        }


@dataclass
class RemediationResult:
    success: bool
    applied_remediations: List[str] = field(default_factory=list)
    skipped_remediations: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    file_bytes: Optional[bytes] = None

    def to_dict(self) -> Dict:
        return {
            "success": self.success,
            "applied_remediations": self.applied_remediations,
            "skipped_remediations": self.skipped_remediations,
            "errors": self.errors,
            "file_size_bytes": len(self.file_bytes) if self.file_bytes else 0,
        }
