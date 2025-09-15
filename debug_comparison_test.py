#!/usr/bin/env python3
"""
Debug script for the multi-alternative comparison issue.
"""

from comparison import ComparisonDetector, AlternativeExtractor
from agents import InvestmentEvaluationWorkflow

def debug_multi_alternative_comparison():
    """Debug the multi-alternative comparison issue."""
    
    print("MULTI-ALTERNATIVE COMPARISON DEBUG")
    print("=" * 60)
    
    # The user's query
    description = """Consider the following set of investment projects, all of which have a three-year investment life:
Project Cash Flows
A    B    C    D
0  -1200 -1800 -1000 -6500
1      0   600 -1200  2500
2      0   900   900  1900
3   3000  1700  3500  2800
i = 10%
Which are the best alternative?"""
    
    print("INPUT DESCRIPTION:")
    print(description)
    print()
    
    # Test comparison detection
    print("COMPARISON DETECTION:")
    is_comparison = ComparisonDetector.is_comparison_scenario(description)
    print(f"  Is comparison scenario: {is_comparison}")
    
    if not is_comparison:
        print("  ❌ ISSUE: Not detected as comparison scenario")
        print("  This is why only one alternative is being analyzed")
        return False
    
    # Test alternative extraction
    print("\nALTERNATIVE EXTRACTION:")
    alternative_names = ComparisonDetector.extract_alternative_names(description)
    print(f"  Extracted alternatives: {alternative_names}")
    print(f"  Number of alternatives: {len(alternative_names)}")
    
    if len(alternative_names) < 4:
        print(f"  ❌ ISSUE: Only {len(alternative_names)} alternatives extracted, expected 4 (A, B, C, D)")
        print("  This is why not all alternatives are being analyzed")
    
    # Test alternative description splitting
    print("\nALTERNATIVE DESCRIPTION SPLITTING:")
    alt_descriptions = AlternativeExtractor.split_description_by_alternative(description, alternative_names)
    
    for name, desc in alt_descriptions.items():
        print(f"  {name}: {desc[:100]}...")
    
    # Test workflow execution
    print("\nWORKFLOW EXECUTION TEST:")
    try:
        workflow = InvestmentEvaluationWorkflow(discount_rate=0.10)
        
        if is_comparison and len(alternative_names) >= 2:
            print("  Attempting comparison workflow...")
            comparison_result = workflow.execute_comparison_workflow(description)
            print(f"  ✅ Comparison workflow executed successfully")
            print(f"  Number of alternatives processed: {len(comparison_result.alternatives)}")
            
            for i, (params, results, decision) in enumerate(comparison_result.alternatives):
                print(f"    Alternative {i+1}: {params.project_name}")
                print(f"      NPV: ${results.npv:,.2f}")
                print(f"      IRR: {results.irr:.2%}")
                print(f"      Decision: {decision.recommendation}")
        else:
            print("  Attempting single project workflow...")
            financial_params, evaluation_results, investment_decision = workflow.execute_workflow(description)
            print(f"  ✅ Single project workflow executed")
            print(f"  Project: {financial_params.project_name}")
            print(f"  NPV: ${evaluation_results.npv:,.2f}")
            print(f"  This explains why only one alternative was analyzed")
            
    except Exception as e:
        print(f"  ❌ Workflow execution failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    debug_multi_alternative_comparison()