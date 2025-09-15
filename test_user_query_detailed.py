#!/usr/bin/env python3
"""
Detailed test of the user's query with better error handling.
"""

from agents import InvestmentEvaluationWorkflow, InformationExtractorAgent
from comparison import ComparisonDetector, AlternativeExtractor

def test_user_query_detailed():
    """Test the user's query with detailed debugging."""
    
    print("DETAILED USER QUERY TEST")
    print("=" * 60)
    
    # User's exact query
    description = """Consider the following set of investment projects, all of which have a three-year investment life:
Project Cash Flows
A	   B	   C	   D
0 	-1200 -1800	-1000	-6500
1	     0	600	-1200	 2500
2	     0	900	900	 1900
3	 3000	1700	3500	 2800
i = 10%
Which are the best alternative?"""
    
    print("User Query:")
    print(description)
    print()
    
    # Step 1: Test comparison detection
    print("STEP 1: COMPARISON DETECTION")
    is_comparison = ComparisonDetector.is_comparison_scenario(description)
    alternatives = ComparisonDetector.extract_alternative_names(description)
    
    print(f"  Comparison detected: {is_comparison}")
    print(f"  Alternatives: {alternatives}")
    
    if not is_comparison or len(alternatives) != 4:
        print("❌ Comparison detection failed")
        return False
    
    # Step 2: Test alternative splitting
    print("\nSTEP 2: ALTERNATIVE SPLITTING")
    alt_descriptions = AlternativeExtractor.split_description_by_alternative(description, alternatives)
    
    for name, desc in alt_descriptions.items():
        print(f"  {name}: {desc}")
    
    # Step 3: Test individual parameter extraction
    print("\nSTEP 3: INDIVIDUAL PARAMETER EXTRACTION")
    extractor = InformationExtractorAgent()
    
    extracted_params = {}
    for alt_name in alternatives:
        print(f"\nExtracting parameters for {alt_name}:")
        try:
            params = extractor.extract_parameters(alt_descriptions[alt_name])
            extracted_params[alt_name] = params
            print(f"  ✅ Success: {params.project_name}")
            print(f"    Periods: {params.period_list} (count: {len(params.period_list)})")
            print(f"    Cash flows: {params.cf_list} (count: {len(params.cf_list)})")
            
            if len(params.period_list) != len(params.cf_list):
                print(f"    ❌ Length mismatch: {len(params.period_list)} periods vs {len(params.cf_list)} cash flows")
            else:
                print(f"    ✅ Lengths match")
                
        except Exception as e:
            print(f"  ❌ Failed: {e}")
            return False
    
    # Step 4: Test full workflow if individual extractions worked
    if len(extracted_params) == 4:
        print("\nSTEP 4: FULL COMPARISON WORKFLOW")
        try:
            workflow = InvestmentEvaluationWorkflow(discount_rate=0.10)
            comparison_result = workflow.execute_comparison_workflow(description)
            
            print("✅ Comparison workflow completed successfully!")
            print(f"  Alternatives analyzed: {len(comparison_result.alternatives)}")
            print(f"  Recommended: {comparison_result.recommended_alternative}")
            
            # Show results
            for i, (params, results, decision) in enumerate(comparison_result.alternatives):
                alt_letter = alternatives[i]
                print(f"  {alt_letter}: NPV=${results.npv:,.2f}, IRR={results.irr:.2%}, {decision.recommendation}")
            
            return True
            
        except Exception as e:
            print(f"❌ Full workflow failed: {e}")
            return False
    else:
        print("❌ Individual parameter extraction failed, skipping full workflow")
        return False

if __name__ == "__main__":
    success = test_user_query_detailed()
    print()
    if success:
        print("🎉 DETAILED USER QUERY TEST PASSED!")
    else:
        print("❌ DETAILED USER QUERY TEST FAILED!")