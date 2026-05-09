#!/usr/bin/env python3
"""
Real Content Testing Script
===========================
Tests the HTML analyzer on real HTML fixtures to validate accuracy.
"""
import json
from pathlib import Path
from wcag.analyzers.html_analyzer import HtmlAnalyzer

def analyze_fixture(filename: str):
    """Analyze an HTML fixture and print results."""
    fixture_path = Path(__file__).parent / "tests" / "fixtures" / "html" / filename
    
    if not fixture_path.exists():
        print(f"❌ File not found: {fixture_path}")
        return
    
    print(f"\n{'='*70}")
    print(f"📄 Analyzing: {filename}")
    print(f"{'='*70}")
    
    with open(fixture_path, 'rb') as f:
        file_bytes = f.read()
    
    analyzer = HtmlAnalyzer(file_bytes, filename)
    fact_sheet = analyzer.analyze()
    
    # Print summary
    total_findings = len(fact_sheet.confirmed_findings) + len(fact_sheet.possible_findings)
    print(f"\n📊 Summary:")
    print(f"  • Title: {fact_sheet.document_title}")
    print(f"  • Language: {fact_sheet.document_language}")
    print(f"  • Images: {len(fact_sheet.images)}")
    print(f"  • Links: {len(fact_sheet.hyperlinks)}")
    print(f"  • Tables: {len(fact_sheet.tables)}")
    print(f"  • Form inputs: {len(fact_sheet.paragraphs)}")
    
    print(f"\n⚠️  Findings ({total_findings}):")
    print(f"  • Confirmed: {len(fact_sheet.confirmed_findings)}")
    print(f"  • Possible: {len(fact_sheet.possible_findings)}")
    
    # Print findings by criterion
    all_findings = fact_sheet.confirmed_findings + fact_sheet.possible_findings
    if all_findings:
        criteria_counts = {}
        for finding in all_findings:
            criterion = finding.criterion_id
            if criterion not in criteria_counts:
                criteria_counts[criterion] = []
            criteria_counts[criterion].append(finding)
        
        print(f"\n📋 Findings by Criterion:")
        for criterion in sorted(criteria_counts.keys()):
            findings = criteria_counts[criterion]
            print(f"\n  {criterion} – {findings[0].criterion_name}:")
            for idx, finding in enumerate(findings, 1):
                severity = str(finding.severity).split('.')[-1]
                print(f"    {idx}. [{severity}] {finding.issue[:60]}...")
    else:
        print("  ✅ No accessibility issues found!")


def main():
    """Run analysis on key fixture files."""
    fixtures = [
        'accessible_basics.html',
        'missing_basics.html',
        'customer_dashboard_accessible.html',
        'customer_request_portal_mixed.html',
    ]
    
    print("\n" + "="*70)
    print("🧪 REAL CONTENT TESTING")
    print("="*70)
    
    for fixture in fixtures:
        try:
            analyze_fixture(fixture)
        except Exception as e:
            print(f"\n❌ Error analyzing {fixture}: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*70)
    print("✅ Real content testing complete!")
    print("="*70)


if __name__ == '__main__':
    main()
