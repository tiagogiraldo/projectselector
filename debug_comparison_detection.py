#!/usr/bin/env python3
"""
Debug comparison detection to understand why it's not working.
"""

from comparison import ComparisonDetector

def test_comparison_detection():
    """Test various comparison descriptions to see which ones work."""
    
    test_descriptions = [
        {
            "name": "Test 1 - My current test",
            "description": """Compare these two investment projects:

Project Alpha costs $50,000 initially. Returns: Year 1: $20,000, Year 2: $25,000, Year 3: $15,000.

Project Beta needs $30,000 upfront. Expected: Year 1: $12,000, Year 2: $15,000, Year 3: $18,000.

Which project should we choose?"""
        },
        {
            "name": "Test 2 - Simple vs pattern",
            "description": "Project A vs Project B. Project A costs $50,000 and Project B costs $30,000."
        },
        {
            "name": "Test 3 - Which should pattern",
            "description": "We have two machines available. Which machine should we purchase?"
        },
        {
            "name": "Test 4 - Between pattern",
            "description": "Choose between Alpha and Beta projects for our investment."
        },
        {
            "name": "Test 5 - Working photocopier example",
            "description": """Lethbridge Community College is considering purchasing new industrial photocopier equipment and has narrowed the choices down to two comparable Xerox and Canon machines. The Xerox machine can be acquired for $81,900 today and is expected to have a life of four years with savings of $31,000 in labour and materials each year. A $10,000 maintenance package is expected to be purchased at the beginning of year three, and the machine can be sold for $16,000 after the four years. The Canon machine retails for $74,800 and is forecasted to save $26,000 in labour and materials each year. A $4,000 maintenance procedure is needed at the beginning of both years three and four. The salvage value of the machine is estimated at $11,750. The cost of capital is 11%. Which machine should be purchased, and how much money will it save over the alternative?"""
        }
    ]
    
    print("COMPARISON DETECTION DEBUG")
    print("=" * 50)
    
    for test in test_descriptions:
        print(f"\n{test['name']}:")
        print("-" * 30)
        
        description = test['description']
        is_comparison = ComparisonDetector.is_comparison_scenario(description)
        alternatives = ComparisonDetector.extract_alternative_names(description)
        
        print(f"Description: {description[:100]}...")
        print(f"Is comparison: {is_comparison}")
        print(f"Alternatives found: {alternatives}")
        
        if is_comparison:
            print("✅ DETECTED as comparison")
        else:
            print("❌ NOT detected as comparison")
            
            # Debug: Check which keywords are present
            description_lower = description.lower()
            found_keywords = []
            for keyword in ComparisonDetector.COMPARISON_KEYWORDS:
                if keyword in description_lower:
                    found_keywords.append(keyword)
            
            print(f"Keywords found: {found_keywords}")
            
            # Debug: Check patterns
            import re
            found_patterns = []
            for i, pattern in enumerate(ComparisonDetector.ALTERNATIVE_PATTERNS):
                if re.search(pattern, description, re.IGNORECASE):
                    found_patterns.append(f"Pattern {i+1}")
            
            print(f"Patterns matched: {found_patterns}")

if __name__ == "__main__":
    test_comparison_detection()