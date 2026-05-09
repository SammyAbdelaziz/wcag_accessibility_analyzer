#!/usr/bin/env python
"""Show effort estimates in findings."""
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
output = fs.to_dict()

print('Sample findings with effort estimates:\n')
effort_counts = {}
for finding in output['confirmed_findings']:
    effort = finding['effort']
    criterion = finding['criterion_id']
    effort_counts[effort] = effort_counts.get(effort, 0) + 1
    print(f'[{effort.upper():15}] {criterion}: {finding["issue"][:65]}')

print(f'\nEffort breakdown:')
for effort in ['trivial', 'minutes', 'review-needed']:
    count = effort_counts.get(effort, 0)
    print(f'  {effort:15} : {count} findings')
