#!/usr/bin/env python3
"""
Quick test for WCAG 4.1.3 Live Regions rule implementation.
"""

import sys
import json
import re
from pathlib import Path

# Add workspace to path
sys.path.insert(0, str(Path(__file__).parent))

from wcag.analyzers.html_analyzer import HtmlAnalyzer


def test_4_1_3_live_regions():
    """Test the new 4.1.3 live regions rule."""
    
    # Load the test fixture
    fixture_path = Path(__file__).parent / "tests" / "fixtures" / "html" / "live_regions_test.html"
    
    if not fixture_path.exists():
        print(f"❌ Test fixture not found: {fixture_path}")
        return False
    
    # Read the file as bytes
    html_bytes = fixture_path.read_bytes()
    html_text = html_bytes.decode('utf-8', errors='ignore')
    
    # Debug: Show all detected aria-live elements
    print("\n" + "="*70)
    print("DEBUG: All aria-live elements found in HTML")
    print("="*70)
    
    live_region_pattern = re.compile(
        r'<([^>]+aria-live\s*=\s*["\']([^"\']+)["\'][^>]*)>',
        re.IGNORECASE
    )
    
    for i, match in enumerate(live_region_pattern.finditer(html_text)):
        element_content = match.group(1)
        aria_live_value = match.group(2)
        
        # Extract element ID if present
        id_match = re.search(r'id\s*=\s*["\']([^"\']+)["\']', element_content, re.IGNORECASE)
        element_id = id_match.group(1) if id_match else "(no id)"
        
        # Check for aria-atomic
        atomic_match = re.search(r'aria-atomic\s*=\s*["\']([^"\']+)["\']', element_content, re.IGNORECASE)
        has_atomic = "YES" if atomic_match else "NO"
        
        print(f"\n{i+1}. Element ID: {element_id}")
        print(f"   aria-live: {aria_live_value}")
        print(f"   aria-atomic: {has_atomic}")
        print(f"   Tag content: {element_content[:100]}...")
    
    # Run analysis
    analyzer = HtmlAnalyzer(html_bytes, fixture_path.name)
    fact_sheet = analyzer.analyze()
    
    # Check for expected findings
    confirmed = [
        f for f in fact_sheet.confirmed_findings 
        if f.criterion_id == "4.1.3"
    ]
    possible = [
        f for f in fact_sheet.possible_findings 
        if f.criterion_id == "4.1.3"
    ]
    
    print("\n" + "="*70)
    print("WCAG 4.1.3: Live Regions - Test Results")
    print("="*70)
    
    print(f"\n✓ Confirmed Findings: {len(confirmed)}")
    for finding in confirmed:
        print(f"  • {finding.issue}")
        print(f"    Location: {finding.location}")
    
    print(f"\n⚠ Possible Findings: {len(possible)}")
    for finding in possible:
        print(f"  • {finding.issue}")
        print(f"    Location: {finding.location}")
    
    # Validate expected counts
    expected_confirmed = 3  # Invalid values: quickly, poliet, silent
    expected_possible = 1   # Missing aria-atomic: status-missing-atomic only
    
    success = (
        len(confirmed) == expected_confirmed and 
        len(possible) == expected_possible
    )
    
    print(f"\n{'✅ PASS' if success else '❌ FAIL'}")
    print(f"  Expected: {expected_confirmed} confirmed, {expected_possible} possible")
    print(f"  Got: {len(confirmed)} confirmed, {len(possible)} possible")
    
    if not success and len(possible) > 1:
        print(f"\nERROR: Expected only status-missing-atomic as possible finding, but got:")
        for finding in possible:
            print(f"  - {finding.location}")
    
    return success


if __name__ == "__main__":
    success = test_4_1_3_live_regions()
    sys.exit(0 if success else 1)
