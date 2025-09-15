#!/usr/bin/env python3
"""
Test pattern matching for the tabular format.
"""

import re

def test_tabular_patterns():
    description = """Consider the following set of investment projects, all of which have a three-year investment life:
Project Cash Flows
A    B    C    D
0  -1200 -1800 -1000 -6500
1      0   600 -1200  2500
2      0   900   900  1900
3   3000  1700  3500  2800
i = 10%
Which are the best alternative?"""
    
    patterns = [
        r'(?:Project\s+Cash\s+Flows|Cash\s+Flows)\s*\n\s*([A-Z])\s+([A-Z])\s+([A-Z])\s+([A-Z])',  # "Project Cash Flows\nA    B    C    D"
        r'(?:Project\s+Cash\s+Flows|Cash\s+Flows)\s*\n\s*([A-Z])\s+([A-Z])\s+([A-Z])',  # "Project Cash Flows\nA    B    C"
        r'(?:Project\s+Cash\s+Flows|Cash\s+Flows)\s*\n\s*([A-Z])\s+([A-Z])',  # "Project Cash Flows\nA    B"
        r'\n\s*([A-Z])\s+([A-Z])\s+([A-Z])\s+([A-Z])\s*\n\s*\d',  # "A    B    C    D" followed by numbers
        r'\n\s*([A-Z])\s+([A-Z])\s+([A-Z])\s*\n\s*\d',  # "A    B    C" followed by numbers
        r'\n\s*([A-Z])\s+([A-Z])\s*\n\s*\d',  # "A    B" followed by numbers
    ]
    
    print("TESTING TABULAR PATTERNS")
    print("=" * 50)
    print(f"Description:\n{description}")
    print()
    
    for i, pattern in enumerate(patterns):
        print(f"Pattern {i+1}: {pattern}")
        matches = re.finditer(pattern, description, re.IGNORECASE)
        found_matches = list(matches)
        if found_matches:
            for match in found_matches:
                print(f"  Match: {match.groups()}")
                print(f"  Full match: '{match.group()}'")
                print(f"  Position: {match.start()}-{match.end()}")
        else:
            print("  No matches")
        print()

if __name__ == "__main__":
    test_tabular_patterns()