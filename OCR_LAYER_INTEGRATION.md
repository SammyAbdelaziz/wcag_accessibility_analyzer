# OCR Layer Integration: What's Working

**Date**: May 7, 2026  
**Status**: Layer 3 is COMPLETE and integrated into function_app.py

---

## 🏗️ Three-Layer Architecture (What You Have)

```
┌──────────────────────────────────────────────────────────┐
│  LAYER 1: XML ANALYSIS (Always runs)                     │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Input: file_bytes (DOCX/PPTX/HTML)                     │
│                                                          │
│  DOCX:                    PPTX:            HTML:         │
│  ├─ word/document.xml    ├─ ppt/slides/  ├─ DOM         │
│  ├─ Headings             │   slide*.xml   ├─ Attributes │
│  ├─ Tables               ├─ Shapes       ├─ Links       │
│  ├─ Lists                ├─ Text         └─ Styles      │
│  ├─ Images               └─ Colors       (14 rules)     │
│  ├─ Language             (16 rules)                      │
│  ├─ Links                                               │
│  └─ Contrast             (20 rules)                      │
│                                                          │
│  Output: FactSheet (confirmed + possible findings)      │
│                                                          │
└──────────────────────────────────────────────────────────┘
                           ↓
┌──────────────────────────────────────────────────────────┐
│  LAYER 2: SHARED MODULES (Injected into Layer 1)         │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  ColorAnalyzer            SemanticFlowAnalyzer           │
│  ├─ 1.4.1 Color           ├─ 1.3.1 Hierarchy            │
│  ├─ 1.4.3 Contrast        ├─ 1.3.2 Sequence             │
│  └─ 1.4.11 Non-text       └─ 2.4.3 Focus Order          │
│                                                          │
│  FormAnalyzer             utils.py                       │
│  └─ 4.1.2 Labels          ├─ Patterns                    │
│                           ├─ Constants                   │
│                           └─ Helpers                     │
│                                                          │
│  Status: ✅ Already integrated into all 3 analyzers    │
│  LOC: 670 shared                                         │
│                                                          │
└──────────────────────────────────────────────────────────┘
                           ↓
                    (if DOCX or PPTX)
                           ↓
┌──────────────────────────────────────────────────────────┐
│  LAYER 3: OCR ANALYSIS (Optional, graceful fallback)     │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  1. render_to_pdf()                                      │
│     └─ LibreOffice headless conversion                   │
│        file_bytes → PDF bytes                           │
│        (missing lib? Silent skip, no error)              │
│                                                          │
│  2. ocr_pdf_pages()                                      │
│     └─ pytesseract + pdf2image                           │
│        PDF bytes → Page images                          │
│        ↓                                                 │
│        Tesseract OCR on each page                        │
│        (150 DPI, ~20 pages max for speed)                │
│        ↓                                                 │
│        OcrPageResult (word_data, bboxes)                │
│                                                          │
│  3. _detect_images_of_text()                             │
│     └─ 1.4.5 – Images containing text                    │
│        Input: image bboxes from Layer 1                  │
│        Check: OCR bounding boxes inside image region     │
│        Output: image location + OCR text found           │
│        Confidence: HIGH (upgraded from POSSIBLE)         │
│                                                          │
│  4. _detect_visual_tables()                              │
│     └─ 1.3.1 – Visual tables (no semantic markup)        │
│        Input: OCR word positions                         │
│        Check: Grid clustering (3+ cols, 3+ rows)         │
│        Output: row/col counts + sample text              │
│        Confidence: MEDIUM (heuristic)                    │
│                                                          │
│  5. _detect_rendered_low_contrast()                      │
│     └─ 1.4.3 – Contrast in rendered text                 │
│        Input: OCR text + pixel data                      │
│        Check: estimate_bbox_contrast()                   │
│        Output: low-contrast text regions                 │
│        Confidence: MEDIUM (OCR-based)                    │
│                                                          │
│  Output: New findings merged into FactSheet              │
│                                                          │
└──────────────────────────────────────────────────────────┘
                           ↓
                  Final FactSheet
                (all findings combined)
                           ↓
                     JSON response
```

---

## 🔌 Integration Point (function_app.py)

```python
# Line 75-96 (analyze endpoint):

try:
    if file_type == 'pptx':
        analyzer = PptxAnalyzer(file_bytes, filename)
    elif file_type == 'docx':
        analyzer = DocxAnalyzer(file_bytes, filename)
    else:
        analyzer = HtmlAnalyzer(file_bytes, filename)
    
    fact_sheet: FactSheet = analyzer.analyze()
    
    # Layer 3: OCR analysis — silently skipped if LibreOffice/Tesseract absent
    if file_type in ('pptx', 'docx'):
        ocr = OcrAnalyzer(file_bytes, filename, fact_sheet)
        ocr.run()  # ← Modifies fact_sheet in-place
    
    return func.HttpResponse(
        json.dumps(fact_sheet.to_dict(), indent=2),
        status_code=200, mimetype='application/json'
    )
```

**Key Points**:
- Layer 1 runs first (always)
- Layer 2 is injected (no separate call)
- Layer 3 runs after Layer 1 (optional, DOCX/PPTX only)
- If OCR tools missing → silent skip (no error)
- Results merged into same FactSheet

---

## 📊 What OCR Currently Detects

### **1.4.5 – Images of Text** ✅ HIGH CONFIDENCE

```python
def _detect_images_of_text(self, pages: List[OcrPageResult]) -> None:
    # For each image found in Layer 1:
    #   1. Get its bounding box (left, top, width, height)
    #   2. Count OCR words inside bbox
    #   3. If > 5 words AND > 15% coverage → "image of text"
    #   4. Extract OCR text as evidence
    #   5. Create Finding with criterion 1.4.5
    
    Confidence: CONFIRMED (was POSSIBLE before OCR)
    Evidence: Actual OCR-detected text inside image
    Location: Page number + image location
```

**Example Output**:
```json
{
  "criterion_id": "1.4.5",
  "criterion_name": "Images of Text",
  "issue": "Image at page 3 contains text rendered as image",
  "evidence": "OCR extracted: 'Annual Report 2026 Financial Summary...'",
  "confidence_tier": "CONFIRMED",
  "confidence_label": "high",
  "severity": "MODERATE"
}
```

---

### **1.3.1 – Visual Tables** ⚠️ MEDIUM CONFIDENCE

```python
def _detect_visual_tables(self, pages: List[OcrPageResult]) -> None:
    # For each page:
    #   1. Cluster OCR words by Y-position (rows)
    #   2. Check if 3+ rows with 3+ column-aligned words
    #   3. If grid detected → "visual table without semantic markup"
    #   4. Extract row/col counts + sample text
    #   5. Create Finding with criterion 1.3.1
    
    Confidence: POSSIBLE (heuristic, needs human verification)
    Evidence: Sample text from detected grid
    Location: Page number + row/col counts
    
    Why MEDIUM:
    - Decorative layouts might look like tables
    - Real tables might not align perfectly
    - Needs human judgment to confirm
```

**Example Output**:
```json
{
  "criterion_id": "1.3.1",
  "criterion_name": "Info and Relationships (Visual Table)",
  "issue": "Page contains grid-like layout (3 cols × 5 rows) that may lack semantic table markup",
  "evidence": "Sample text: 'Month | Revenue | Cost | Profit Jan | 50K | 30K...'",
  "confidence_tier": "POSSIBLE",
  "confidence_label": "medium",
  "why_it_matters": "Users with assistive tech won't understand table relationships"
}
```

---

### **1.4.3 – Rendered Contrast** ⚠️ MEDIUM CONFIDENCE

```python
def _detect_rendered_low_contrast(self, pages: List[OcrPageResult]) -> None:
    # For each text line detected via OCR:
    #   1. Get bounding box from OCR data
    #   2. Extract pixel colors from that region
    #   3. Calculate contrast ratio
    #   4. If < 4.5:1 → "low contrast"
    #   5. Create Finding with criterion 1.4.3
    
    Confidence: POSSIBLE (OCR-based, not perfect)
    Evidence: Text region + pixel analysis
    Location: Page number + text location
    
    Why MEDIUM:
    - OCR text position might be slightly off
    - Colors extracted from image, not document properties
    - Max 2 findings per document (to avoid noise)
```

**Example Output**:
```json
{
  "criterion_id": "1.4.3",
  "criterion_name": "Contrast (Minimum)",
  "issue": "OCR-detected text has low contrast ratio (2.8:1 vs 4.5:1 required)",
  "evidence": "Text: 'Important Notice' at page 2; estimated ratio 2.8:1",
  "confidence_tier": "POSSIBLE",
  "confidence_label": "medium",
  "remediation_steps": ["Increase text contrast or darken background"]
}
```

---

## ⚙️ Configuration & Performance

### **Constants** (Top of ocr_analyzer.py)

```python
RENDER_DPI = 150              # 150 DPI is fast + adequate for text
MAX_PAGES = 20                # Cap at 20 pages to bound latency
IMAGE_TEXT_COVERAGE = 0.15    # 15% of image area must have OCR text
MIN_WORDS = 5                 # Minimum word count to flag as "text image"
VISUAL_TABLE_MIN_COLS = 3     # Minimum columns for visual table detection
VISUAL_TABLE_MIN_ROWS = 3     # Minimum rows for visual table detection
```

### **Graceful Fallback** (Dependency Handling)

```python
try:
    import pytesseract
    from PIL import Image
    _PYTESSERACT_AVAILABLE = True
except ImportError:
    _PYTESSERACT_AVAILABLE = False

try:
    from pdf2image import convert_from_bytes
    _PDF2IMAGE_AVAILABLE = True
except ImportError:
    _PDF2IMAGE_AVAILABLE = False

# In run():
if not _PYTESSERACT_AVAILABLE or not _PDF2IMAGE_AVAILABLE:
    # Silently skip OCR layer; no error, no crash
    return
```

**Why This Matters**:
- OCR is optional (nice-to-have)
- If missing → analyzer still works (Layer 1 + Layer 2)
- Users can enable OCR later by installing deps
- No breaking changes

---

## 📈 Coverage Impact

### **Before OCR**
```
1.4.5 Images of Text: POSSIBLE (heuristic)
1.3.1 Visual Tables:  Not checked
1.4.3 Rendered:       Not checked
```

### **After OCR (Now)**
```
1.4.5 Images of Text: CONFIRMED (OCR evidence) ← Upgraded!
1.3.1 Visual Tables:  POSSIBLE (grid detection)
1.4.3 Rendered:       POSSIBLE (pixel analysis)
```

---

## 🚀 Next: Expand OCR Rules (Optional)

Since OCR is already integrated, expanding it requires:

1. **New method in OcrAnalyzer**:
   ```python
   def _detect_something_new(self, pages: List[OcrPageResult]) -> None:
       for page in pages:
           # ... analyze page.word_data, page.image, etc.
   ```

2. **Call it from run()**:
   ```python
   def run(self) -> None:
       pages = ocr_pdf_pages(...)
       self._detect_images_of_text(pages)
       self._detect_visual_tables(pages)
       self._detect_rendered_low_contrast(pages)
       self._detect_something_new(pages)  # ← New!
   ```

3. **No XML changes needed** — OCR is independent layer

---

## ✅ Summary

**OCR Layer is NOT new. It's already there.**

It:
- ✅ Converts DOCX/PPTX to PDF via LibreOffice
- ✅ Runs Tesseract on each page
- ✅ Detects 3 WCAG criteria (1.4.5, 1.3.1, 1.4.3)
- ✅ Gracefully skips if deps missing
- ✅ Merges results into FactSheet
- ✅ Is optional (Layer 1 works without it)

**What's ready to expand**:
- New detection methods (add to OcrAnalyzer.run())
- New findings (reuse OcrPageResult data)
- Better heuristics (tweak constants)

**You're NOT starting OCR from scratch.** You're leveraging existing infra to add more rules (Phase 5-6).

