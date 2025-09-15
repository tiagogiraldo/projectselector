#!/usr/bin/env python3
"""
Debug the parameter extraction for tabular alternatives.
"""

from agents import InformationExtractorAgent

def debug_tabular_extraction():
    """Debug parameter extraction for tabular alternatives."""
    
    print("TABULAR PARAMETER EXTRACTION DEBUG")
    print("=" * 60)
    
    # Test each alternative individually
    alternatives = {
        'A': "Project A cash flows: Year 0: $-1200, Year 1: $0, Year 2: $0, Year 3: $3000. Discount rate: 10%.",
        'B': "Project B cash flows: Year 0: $-1800, Year 1: $600, Year 2: $900, Year 3: $1700. Discount rate: 10%.",
        'C': "Project C cash flows: Year 0: $-1000, Year 1: $-1200, Year 2: $900, Year 3: $3500. Discount rate: 10%.",
        'D': "Project D cash flows: Year 0: $-6500, Year 1: $2500, Year 2: $1900, Year 3: $2800. Discount rate: 10%."
    }
    
    extractor = InformationExtractorAgent()
    
    for alt_name, description in alternatives.items():
        print(f"\nAlternative {alt_name}:")
        print(f"  Description: {description}")
        
        try:
            params = extractor.extract_parameters(description)
            print(f"  ✅ Extraction successful")
            print(f"    Project Name: {params.project_name}")
            print(f"    Initial Investment: ${params.initial_investment:,.2f}")
            print(f"    Periods: {params.period_list}")
            print(f"    Cash Flows: {[f'${cf:,.0f}' for cf in params.cf_list]}")
            print(f"    Period count: {len(params.period_list)}")
            print(f"    Cash flow count: {len(params.cf_list)}")
            
            # Verify expected values
            expected_cf = {
                'A': [-1200, 0, 0, 3000],
                'B': [-1800, 600, 900, 1700],
                'C': [-1000, -1200, 900, 3500],
                'D': [-6500, 2500, 1900, 2800]
            }
            
            if alt_name in expected_cf:
                expected = expected_cf[alt_name]
                actual = params.cf_list
                
                if len(actual) == len(expected) and all(abs(a - e) < 0.01 for a, e in zip(actual, expected)):
                    print(f"    ✅ Cash flows match expected values")
                else:
                    print(f"    ❌ Cash flows don't match")
                    print(f"      Expected: {expected}")
                    print(f"      Actual: {actual}")
            
        except Exception as e:
            print(f"  ❌ Extraction failed: {e}")
            
            # Try to understand what went wrong
            if "Length mismatch" in str(e):
                print(f"    This is a period/cash flow count mismatch")
                print(f"    The LLM is probably extracting the wrong number of periods or cash flows")

if __name__ == "__main__":
    debug_tabular_extraction()