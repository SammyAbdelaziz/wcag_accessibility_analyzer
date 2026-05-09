#!/usr/bin/env python3
"""
Milestone Comparison Tool
Tracks improvement from baseline through each milestone.
Compares: rule count, finding types, detection capabilities.
"""

import sys
import inspect
from wcag.analyzers.docx_analyzer import DocxAnalyzer
from wcag.models import Severity, ConfidenceTier

def count_rules():
    """Count active rules in DocxAnalyzer._run_rules()."""
    source = inspect.getsource(DocxAnalyzer._run_rules)
    rule_calls = [line.strip() for line in source.split('\n') 
                  if line.strip().startswith('self._rule_')]
    return len(rule_calls), rule_calls

def get_rule_coverage():
    """Enumerate all implemented rules."""
    coverage = {}
    for name, method in inspect.getmembers(DocxAnalyzer, predicate=inspect.isfunction):
        if name.startswith('_rule_'):
            wcag_criterion = name.replace('_rule_', '').replace('_', '.')
            wcag_criterion = wcag_criterion[:5]  # e.g., "1.1.1"
            coverage[name] = wcag_criterion
    return coverage

def print_milestone_header(milestone_name, milestone_num):
    """Print formatted milestone header."""
    print(f"\n{'='*80}")
    print(f"MILESTONE {milestone_num}: {milestone_name}")
    print(f"{'='*80}\n")

def print_baseline():
    """Print current baseline state."""
    print_milestone_header("BASELINE (Current State)", 0)
    rule_count, rules = count_rules()
    print(f"✓ Active Rules: {rule_count}")
    print(f"\nRules in _run_rules():")
    for i, rule in enumerate(rules, 1):
        method_name = rule.replace('self._rule_', '').replace('()', '')
        print(f"  {i}. {method_name}")
    
    coverage = get_rule_coverage()
    wcag_criteria = {}
    for rule, criterion in coverage.items():
        if criterion not in wcag_criteria:
            wcag_criteria[criterion] = []
        wcag_criteria[criterion].append(rule)
    
    print(f"\n✓ WCAG Criteria Coverage ({len(wcag_criteria)} criteria):")
    for criterion in sorted(wcag_criteria.keys()):
        rules_for_criterion = wcag_criteria[criterion]
        print(f"  {criterion}: {len(rules_for_criterion)} rule(s)")
    
    return rule_count

if __name__ == '__main__':
    print("\n" + "="*80)
    print("WCAG ANALYSIS MILESTONE TRACKING")
    print("="*80)
    
    baseline_count = print_baseline()
    
    print("\n" + "="*80)
    print("MILESTONE PLAN")
    print("="*80)
    
    milestones = [
        ("Empty Paragraph Detection (1.3.2)", "Detect <w:p/> elements used for spacing"),
        ("Very Small Text Detection (1.4.4)", "Flag text smaller than 11-12pt"),
        ("Spacing Paragraph Detection (1.3.2)", "Detect paragraphs with only spaces/tabs"),
    ]
    
    for i, (title, desc) in enumerate(milestones, 1):
        print(f"\nM{i}: {title}")
        print(f"    → {desc}")
        print(f"    → Expected: +1 rule, +X findings on test documents")
    
    print(f"\n{'='*80}")
    print(f"NEXT STEPS:")
    print(f"  1. Implement M1: _rule_1_3_2_empty_paragraphs()")
    print(f"  2. Register in _run_rules()")
    print(f"  3. Run: python milestone_comparison.py")
    print(f"  4. Compare baseline vs M1 output")
    print(f"{'='*80}\n")
