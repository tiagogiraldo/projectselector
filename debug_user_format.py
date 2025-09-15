#!/usr/bin/env python3
"""
Debug the user's specific tabular format.
"""

from comparison import ComparisonDetector, AlternativeExtractor

def debug_user_format():
    """Debug the user's specific format."""
    
    print("USER FORMAT DEBUG")
    print("=" * 50)
    
    # User's exact format (with tabs)
    user_description = """Consider the following set of investment projects, all of which have a three-year investment life:
Project Cash Flows
A	   B	   C	   D
0 	-1200 -1800	-1000	-6500
1	     0	600	-1200	 2500
2	     0	900	900	 1900
3	 3000	1700	3500	 2800
i = 10%
Which are the best alternative?"""
    
    # Working format (with spaces)
    working_description = """Consider the following set of investment projects, all of which have a three-year investment life:
Project Cash Flows
A    B    C    D
0  -1200 -1800 -1000 -6500
1      0   600 -1200  2500
2      0   900   900  1900
3   3000  1700  3500  2800
i = 10%
Which are the best alternative?"""
    
    print("Testing user's format (with tabs):")
    print(repr(user_description[:200]) + "...")
    print()
    
    # Test comparison detection
    is_comparison_user = ComparisonDetector.is_comparison_scenario(user_description)
    alternatives_user = ComparisonDetector.extract_alternative_names(user_description)
    
    print(f"User format - Comparison detected: {is_comparison_user}")
    print(f"User format - Alternatives: {alternatives_user}")
    
    if is_comparison_user and len(alternatives_user) == 4:
        # Test alternative splitting
        alt_descriptions_user = AlternativeExtractor.split_description_by_alternative(user_description, alternatives_user)
        print("\nUser format - Alternative descriptions:")
        for name, desc in alt_descriptions_user.items():
            print(f"  {name}: {desc[:80]}...")
    
    print("\n" + "-" * 50)
    print("Testing working format (with spaces):")
    
    is_comparison_working = ComparisonDetector.is_comparison_scenario(working_description)
    alternatives_working = ComparisonDetector.extract_alternative_names(working_description)
    
    print(f"Working format - Comparison detected: {is_comparison_working}")
    print(f"Working format - Alternatives: {alternatives_working}")
    
    if is_comparison_working and len(alternatives_working) == 4:
        # Test alternative splitting
        alt_descriptions_working = AlternativeExtractor.split_description_by_alternative(working_description, alternatives_working)
        print("\nWorking format - Alternative descriptions:")
        for name, desc in alt_descriptions_working.items():
            print(f"  {name}: {desc[:80]}...")
    
    # Compare the two formats
    print("\n" + "=" * 50)
    print("FORMAT COMPARISON:")
    
    if is_comparison_user == is_comparison_working:
        print("✅ Both formats detected as comparison scenarios")
    else:
        print("❌ Detection differs between formats")
    
    if alternatives_user == alternatives_working:
        print("✅ Both formats extract same alternatives")
    else:
        print(f"❌ Different alternatives extracted:")
        print(f"  User format: {alternatives_user}")
        print(f"  Working format: {alternatives_working}")

if __name__ == "__main__":
    debug_user_format()