import re
from pathlib import Path

analyzers = {
    'DOCX': Path('wcag/analyzers/docx_analyzer.py'),
    'PPTX': Path('wcag/analyzers/pptx_analyzer.py'),
    'HTML': Path('wcag/analyzers/html_analyzer.py'),
}

coverage = {}

for format_name, file_path in analyzers.items():
    content = file_path.read_text(encoding='utf-8-sig')
    rule_pattern = r'def (_rule_[\d_a-z]+)'
    rules = re.findall(rule_pattern, content)
    parsed_rules = []
    for rule in rules:
        match = re.search(r'_rule_(\d+_\d+_\d+)', rule)
        if match:
            criterion = match.group(1).replace('_', '.')
            parsed_rules.append(criterion)
    coverage[format_name] = sorted(set(parsed_rules))

print("=" * 70)
print("WCAG Coverage Across Formats (Updated)")
print("=" * 70)
print()
all_criteria = sorted(set(c for rules in coverage.values() for c in rules))
print(f"{'Criterion':<15} {'DOCX':<10} {'PPTX':<10} {'HTML':<10}")
print("-" * 70)

for criterion in all_criteria:
    docx = "✓" if criterion in coverage.get('DOCX', []) else ""
    pptx = "✓" if criterion in coverage.get('PPTX', []) else ""
    html = "✓" if criterion in coverage.get('HTML', []) else ""
    print(f"{criterion:<15} {docx:<10} {pptx:<10} {html:<10}")

print()
print("=" * 70)
for fmt in ['DOCX', 'PPTX', 'HTML']:
    print(f"{fmt}: {len(coverage[fmt])} criteria")
print("=" * 70)
print()
print("NEW IMPLEMENTATIONS:")
print("  - HTML 3.1.2 (Mixed Language): Detects elements with lang attributes differing from document language")
print("  - PPTX 1.4.5 (Images of Text): Detects images that appear to be text (via filename heuristics and missing alt text)")
