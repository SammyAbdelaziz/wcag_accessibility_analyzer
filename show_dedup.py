#!/usr/bin/env python
"""Show example of deduplicated findings."""
from pathlib import Path
from wcag.analyzers.pptx_analyzer import PptxAnalyzer

uploads = Path(r'c:\Users\sabdelaziz\Desktop\agents\wcag-poc\data\uploads')
f = uploads / '15903d60-SampleSlides_Slide1.pptx'

if not f.exists():
    print("File not found")
    exit(1)

data = f.read_bytes()
analyzer = PptxAnalyzer(data, f.name)
fs = analyzer.analyze()

print(f"Raw findings in FactSheet: {len(fs.confirmed_findings)}")
output = fs.to_dict()
print(f"Findings in JSON output (after dedup): {len(output['confirmed_findings'])}")

merged = [x for x in output['confirmed_findings'] if 'merged_' in (x.get('remediation_id') or '')]
if merged:
    print(f"\nFound {len(merged)} merged findings:")
    for m in merged:
        print(f"  - {m['criterion_id']} at {m['location']}")
        print(f"    Issue: {m['issue'][:100]}")
        print(f"    Remediation steps: {len(m['remediation_steps'])}")
