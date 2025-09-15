#!/usr/bin/env python3
"""
Debug the parameter extraction to see if Year 4 is being missed.
"""

from agents import InvestmentEvaluationWorkflow

def debug_extraction():
    """Debug parameter extraction for the Solar Panel Project."""
    
    print("PARAMETER EXTRACTION DEBUG")
    print("=" * 50)
    
    description = "Solar Panel Project requires $50,000 initial investment. Expected cash flows: Year 1: $15,000, Year 2: $18,000, Year 3: $20,000, Year 4: $22,000."
    
    print(f"Input Description:")
    print(f"  {description}")
    print()
    
    print("Expected Extraction:")
    print("  Initial Investment: -$50,000")
    print("  Year 1: $15,000")
    print("  Year 2: $18,000") 
    print("  Year 3: $20,000")
    print("  Year 4: $22,000")
    print("  Expected periods: [0, 1, 2, 3, 4]")
    print("  Expected cash flows: [-50000, 15000, 18000, 20000, 22000]")
    print()
    
    # Extract parameters
    workflow = InvestmentEvaluationWorkflow(discount_rate=0.10)
    financial_params, evaluation_results, investment_decision = workflow.execute_workflow(description)
    
    print("Actual Extraction:")
    print(f"  Initial Investment: ${financial_params.initial_investment:,.2f}")
    print(f"  Periods: {financial_params.period_list}")
    print(f"  Cash Flows: {financial_params.cf_list}")
    print()
    
    # Check if Year 4 is missing
    if len(financial_params.period_list) == 4:
        print("❌ ISSUE FOUND: Only 4 periods extracted, expected 5")
        print("   Missing Year 4 ($22,000)")
        print("   This is an extraction issue, not a table display issue")
    elif len(financial_params.period_list) == 5:
        print("✅ Correct: 5 periods extracted as expected")
    else:
        print(f"❓ Unexpected: {len(financial_params.period_list)} periods extracted")
    
    # Check cash flow values
    expected_cf = [-50000, 15000, 18000, 20000, 22000]
    actual_cf = financial_params.cf_list
    
    print("\nCash Flow Comparison:")
    for i, expected in enumerate(expected_cf):
        if i < len(actual_cf):
            actual = actual_cf[i]
            status = "✅" if actual == expected else "❌"
            print(f"  Period {i}: Expected ${expected:,}, Actual ${actual:,} {status}")
        else:
            print(f"  Period {i}: Expected ${expected:,}, Actual MISSING ❌")

if __name__ == "__main__":
    debug_extraction()