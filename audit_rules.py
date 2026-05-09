import re
from pathlib import Path
from collections import defaultdict

for analyzer_file in ['wcag/analyzers/docx_analyzer.py', 'wcag/analyzers/pptx_analyzer.py']:
    content = Path(analyzer_file).read_text(encoding='utf-8')
    # Find criterion_id + confidence_tier pairs in each Finding block
    blocks = re.findall(
        r'criterion_id="([\d.]+)".*?confidence_tier=ConfidenceTier[.](\w+)',
        content, re.DOTALL
    )
    by_rule = defaultdict(set)
    for criterion, tier in blocks:
        by_rule[criterion.strip()].add(tier)
    print(f"\n=== {analyzer_file} ===")
    for rule in sorted(by_rule):
        print(f"  {rule}: {sorted(by_rule[rule])}")
    print(f"Total: {len(by_rule)}")
