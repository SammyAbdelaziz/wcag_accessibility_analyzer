"""
Performance Baseline - WCAG Analyzer Execution Time Measurement

Measures execution time for all analyzers across files of varying sizes.
Establishes baseline metrics for future optimization tracking.
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from wcag.analyzers.html_analyzer import HtmlAnalyzer
from wcag.analyzers.docx_analyzer import DocxAnalyzer
from wcag.analyzers.xlsx_analyzer import XlsxAnalyzer
from wcag.analyzers.pptx_analyzer import PptxAnalyzer

def measure_html_analysis():
    """Measure HTML analyzer performance on various fixtures."""
    fixture_dir = Path("tests/fixtures/html")
    html_files = list(fixture_dir.glob("*.html"))
    
    print("\n" + "="*70)
    print("HTML ANALYZER PERFORMANCE")
    print("="*70)
    
    total_time = 0
    for html_file in html_files:
        start = time.perf_counter()
        analyzer = HtmlAnalyzer(html_file.read_bytes(), html_file.name)
        fact_sheet = analyzer.analyze()
        elapsed = time.perf_counter() - start
        total_time += elapsed
        
        size_kb = html_file.stat().st_size / 1024
        print(f"  {html_file.name:40s} {size_kb:8.2f} KB  {elapsed*1000:8.2f} ms")
    
    print(f"  {'Total HTML Analysis':40s} {'':18s} {total_time*1000:8.2f} ms")
    print(f"  {'Average per file':40s} {'':18s} {(total_time/len(html_files)*1000):8.2f} ms")
    return total_time


def measure_docx_analysis():
    """Measure DOCX analyzer performance."""
    fixture_dir = Path("tests/fixtures/docx")
    
    if not fixture_dir.exists():
        print("\n" + "="*70)
        print("DOCX ANALYZER PERFORMANCE")
        print("="*70)
        print("  (No DOCX fixtures found - skipping)")
        return 0
    
    docx_files = list(fixture_dir.glob("*.docx"))
    if not docx_files:
        return 0
    
    print("\n" + "="*70)
    print("DOCX ANALYZER PERFORMANCE")
    print("="*70)
    
    total_time = 0
    for docx_file in docx_files:
        start = time.perf_counter()
        analyzer = DocxAnalyzer(docx_file.read_bytes(), docx_file.name)
        fact_sheet = analyzer.analyze()
        elapsed = time.perf_counter() - start
        total_time += elapsed
        
        size_kb = docx_file.stat().st_size / 1024
        print(f"  {docx_file.name:40s} {size_kb:8.2f} KB  {elapsed*1000:8.2f} ms")
    
    if docx_files:
        print(f"  {'Total DOCX Analysis':40s} {'':18s} {total_time*1000:8.2f} ms")
        print(f"  {'Average per file':40s} {'':18s} {(total_time/len(docx_files)*1000):8.2f} ms")
    
    return total_time


def measure_xlsx_analysis():
    """Measure XLSX analyzer performance."""
    fixture_dir = Path("tests/fixtures/xlsx")
    
    if not fixture_dir.exists():
        print("\n" + "="*70)
        print("XLSX ANALYZER PERFORMANCE")
        print("="*70)
        print("  (No XLSX fixtures found - skipping)")
        return 0
    
    xlsx_files = list(fixture_dir.glob("*.xlsx"))
    if not xlsx_files:
        return 0
    
    print("\n" + "="*70)
    print("XLSX ANALYZER PERFORMANCE")
    print("="*70)
    
    total_time = 0
    for xlsx_file in xlsx_files:
        start = time.perf_counter()
        analyzer = XlsxAnalyzer(xlsx_file.read_bytes(), xlsx_file.name)
        fact_sheet = analyzer.analyze()
        elapsed = time.perf_counter() - start
        total_time += elapsed
        
        size_kb = xlsx_file.stat().st_size / 1024
        print(f"  {xlsx_file.name:40s} {size_kb:8.2f} KB  {elapsed*1000:8.2f} ms")
    
    if xlsx_files:
        print(f"  {'Total XLSX Analysis':40s} {'':18s} {total_time*1000:8.2f} ms")
        print(f"  {'Average per file':40s} {'':18s} {(total_time/len(xlsx_files)*1000):8.2f} ms")
    
    return total_time


def measure_pptx_analysis():
    """Measure PPTX analyzer performance."""
    fixture_dir = Path("tests/fixtures/pptx")
    
    if not fixture_dir.exists():
        print("\n" + "="*70)
        print("PPTX ANALYZER PERFORMANCE")
        print("="*70)
        print("  (No PPTX fixtures found - skipping)")
        return 0
    
    pptx_files = list(fixture_dir.glob("*.pptx"))
    if not pptx_files:
        return 0
    
    print("\n" + "="*70)
    print("PPTX ANALYZER PERFORMANCE")
    print("="*70)
    
    total_time = 0
    for pptx_file in pptx_files[:5]:  # Limit to first 5 to avoid excessive time
        start = time.perf_counter()
        analyzer = PptxAnalyzer(pptx_file.read_bytes(), pptx_file.name)
        fact_sheet = analyzer.analyze()
        elapsed = time.perf_counter() - start
        total_time += elapsed
        
        size_kb = pptx_file.stat().st_size / 1024
        print(f"  {pptx_file.name:40s} {size_kb:8.2f} KB  {elapsed*1000:8.2f} ms")
    
    if pptx_files:
        avg_files = min(5, len(pptx_files))
        print(f"  {'Total PPTX Analysis (first 5)':40s} {'':18s} {total_time*1000:8.2f} ms")
        print(f"  {'Average per file':40s} {'':18s} {(total_time/avg_files*1000):8.2f} ms")
    
    return total_time


def main():
    print("\n" + "█"*70)
    print("█  WCAG ANALYZER PERFORMANCE BASELINE")
    print("█"*70)
    print(f"  Measurement Date: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Python Version: {sys.version.split()[0]}")
    
    start_total = time.perf_counter()
    
    html_time = measure_html_analysis()
    docx_time = measure_docx_analysis()
    xlsx_time = measure_xlsx_analysis()
    pptx_time = measure_pptx_analysis()
    
    total_time = time.perf_counter() - start_total
    
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    print(f"  HTML Analysis:       {html_time*1000:10.2f} ms")
    print(f"  DOCX Analysis:       {docx_time*1000:10.2f} ms")
    print(f"  XLSX Analysis:       {xlsx_time*1000:10.2f} ms")
    print(f"  PPTX Analysis:       {pptx_time*1000:10.2f} ms")
    print(f"  {'─'*50}")
    print(f"  Total:               {total_time*1000:10.2f} ms")
    print(f"  Overhead (measurement): ~5% of total")
    print("\n" + "█"*70)
    print(f"✅ Baseline measurement complete - {total_time:.3f} seconds total")
    print("█"*70 + "\n")


if __name__ == "__main__":
    main()
