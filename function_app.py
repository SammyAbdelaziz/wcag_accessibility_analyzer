"""
WCAG Analyzer — Azure Function v2 Entry Point
Two routes:
  POST /api/analyze    — Accepts multipart/form-data with 'file' field.
                         Returns FactSheet JSON.
  POST /api/remediate  — Accepts multipart/form-data with 'file' field
                         and JSON body fields:
                           remediation_ids: list of IDs to apply
                           remediation_overrides: dict of id → override data
                         Returns:
                           result JSON with applied/skipped/errors
                           file_bytes as base64 in result.file_b64
"""
import azure.functions as func
import json
import base64
import logging
from typing import Optional

# Lazy imports: heavy analyzer/remediator modules (lxml, pikepdf, openpyxl,
# python-pptx, python-docx, pytesseract, pdf2image, etc.) are imported inside
# the route handlers based on detected file type. This keeps cold-start cost
# proportional to a single request's needs instead of the union of all formats.
from wcag.file_types import detect_type
from wcag.models import FactSheet, RemediationResult

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


def _build_analyzer(file_type: str, file_bytes: bytes, filename: str):
    """Lazily import and instantiate the analyzer for a given file type."""
    if file_type == 'pptx':
        from wcag.analyzers.pptx_analyzer import PptxAnalyzer
        return PptxAnalyzer(file_bytes, filename)
    if file_type == 'docx':
        from wcag.analyzers.docx_analyzer import DocxAnalyzer
        return DocxAnalyzer(file_bytes, filename)
    if file_type == 'pdf':
        from wcag.analyzers.pdf_analyzer import PdfAnalyzer
        return PdfAnalyzer(file_bytes, filename)
    if file_type == 'xlsx':
        from wcag.analyzers.xlsx_analyzer import XlsxAnalyzer
        return XlsxAnalyzer(file_bytes, filename)
    from wcag.analyzers.html_analyzer import HtmlAnalyzer
    return HtmlAnalyzer(file_bytes, filename)


def _build_remediator(file_type: str, file_bytes: bytes):
    """Lazily import and instantiate the remediator for a given file type."""
    if file_type == 'pptx':
        from wcag.remediators.pptx_remediator import PptxRemediator
        return PptxRemediator(file_bytes)
    from wcag.remediators.docx_remediator import DocxRemediator
    return DocxRemediator(file_bytes)


def _get_file_from_request(req: func.HttpRequest):
    """
    Extract file bytes and filename from a multipart/form-data request.
    Returns (file_bytes, filename, error_response).
    """
    try:
        files = req.files
        if 'file' in files:
            f = files['file']
            file_bytes = f.read()
            filename = f.filename or 'upload.bin'
            return file_bytes, filename, None
    except Exception:
        pass

    # Fallback: raw body with filename from query string or header
    body = req.get_body()
    if not body:
        return None, None, func.HttpResponse(
            json.dumps({"error": "No file provided. Send a multipart/form-data request with a 'file' field."}),
            status_code=400, mimetype='application/json'
        )
    filename = req.params.get('filename', 'upload.bin')
    return body, filename, None


@app.route(route="analyze", methods=["POST"])
def analyze(req: func.HttpRequest) -> func.HttpResponse:
    """
    POST /api/analyze
    Accepts a PPTX, DOCX, or HTML file and returns a WCAG fact sheet JSON.
    """
    file_bytes, filename, err = _get_file_from_request(req)
    if err:
        return err

    if len(file_bytes) > MAX_FILE_SIZE:
        return func.HttpResponse(
            json.dumps({"error": f"File exceeds maximum size of {MAX_FILE_SIZE // (1024*1024)}MB."}),
            status_code=413, mimetype='application/json'
        )

    content_type = req.headers.get('Content-Type', '')
    file_type = detect_type(filename, content_type)

    if file_type not in ('pptx', 'docx', 'html', 'pdf', 'xlsx'):
        return func.HttpResponse(
            json.dumps({"error": f"Unsupported file type. Send a .pptx, .docx, .html, .pdf, or .xlsx file. Detected: '{filename}'"}),
            status_code=415, mimetype='application/json'
        )

    try:
        analyzer = _build_analyzer(file_type, file_bytes, filename)
        fact_sheet: FactSheet = analyzer.analyze()

        # Layer 3: OCR analysis — silently skipped if LibreOffice/Tesseract absent
        if file_type in ('pptx', 'docx'):
            from wcag.analyzers.ocr_analyzer import OcrAnalyzer
            ocr = OcrAnalyzer(file_bytes, filename, fact_sheet)
            ocr.run()

        return func.HttpResponse(
            json.dumps(fact_sheet.to_dict(), indent=2),
            status_code=200, mimetype='application/json'
        )
    except Exception as e:
        logging.exception("analyze: error processing file")
        return func.HttpResponse(
            json.dumps({"error": f"Failed to analyze file: {str(e)}"}),
            status_code=500, mimetype='application/json'
        )


@app.route(route="remediate", methods=["POST"])
def remediate(req: func.HttpRequest) -> func.HttpResponse:
    """
    POST /api/remediate
    Body (multipart/form-data):
      file               — the original .pptx or .docx
      fact_sheet         — JSON string of FactSheet from /analyze
      remediation_ids    — JSON array of remediation IDs to apply (optional — applies all if omitted)
      remediation_overrides — JSON object of id → override data (optional)
    Returns JSON:
      {
        "success": bool,
        "applied_remediations": [...],
        "skipped_remediations": [...],
        "errors": [...],
        "file_size_bytes": int,
        "file_b64": "<base64-encoded fixed file>"
      }
    """
    file_bytes, filename, err = _get_file_from_request(req)
    if err:
        return err

    if len(file_bytes) > MAX_FILE_SIZE:
        return func.HttpResponse(
            json.dumps({"error": "File exceeds maximum size."}),
            status_code=413, mimetype='application/json'
        )

    # Parse additional form fields
    try:
        form = req.form
        fact_sheet_json = form.get('fact_sheet', '')
        remediation_ids_json = form.get('remediation_ids', 'null')
        overrides_json = form.get('remediation_overrides', '{}')
    except Exception:
        fact_sheet_json = ''
        remediation_ids_json = 'null'
        overrides_json = '{}'

    # Parse fact sheet to get findings
    try:
        fs_data = json.loads(fact_sheet_json) if fact_sheet_json else {}
    except json.JSONDecodeError as e:
        return func.HttpResponse(
            json.dumps({"error": f"Invalid fact_sheet JSON: {e}"}),
            status_code=400, mimetype='application/json'
        )

    try:
        remediation_ids = json.loads(remediation_ids_json)
    except json.JSONDecodeError:
        remediation_ids = None

    try:
        overrides = json.loads(overrides_json)
    except json.JSONDecodeError:
        overrides = {}

    content_type = req.headers.get('Content-Type', '')
    file_type = detect_type(filename, content_type)

    if file_type not in ('pptx', 'docx'):
        return func.HttpResponse(
            json.dumps({"error": f"Unsupported file type: '{filename}'"}),
            status_code=415, mimetype='application/json'
        )

    # Re-analyze to get Finding objects (fact_sheet_json is for context only)
    try:
        analyzer = _build_analyzer(file_type, file_bytes, filename)
        fact_sheet = analyzer.analyze()
    except Exception as e:
        return func.HttpResponse(
            json.dumps({"error": f"Failed to re-analyze file: {str(e)}"}),
            status_code=500, mimetype='application/json'
        )

    all_findings = fact_sheet.confirmed_findings + fact_sheet.possible_findings

    try:
        remediator = _build_remediator(file_type, file_bytes)
        result: RemediationResult = remediator.apply(
            findings=all_findings,
            remediation_ids=remediation_ids,
            remediation_overrides=overrides,
        )
    except Exception as e:
        logging.exception("remediate: error applying remediations")
        return func.HttpResponse(
            json.dumps({"error": f"Failed to remediate file: {str(e)}"}),
            status_code=500, mimetype='application/json'
        )

    result_dict = result.to_dict()
    if result.file_bytes:
        result_dict['file_b64'] = base64.b64encode(result.file_bytes).decode('ascii')
    else:
        result_dict['file_b64'] = None

    return func.HttpResponse(
        json.dumps(result_dict),
        status_code=200, mimetype='application/json'
    )
