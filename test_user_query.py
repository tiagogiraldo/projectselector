#!/usr/bin/env python3
"""
Test the exact user query to verify the fix.
"""

from gradio_interface import validate_inputs, format_comparison_results
from agents import InvestmentEvaluationWorkflow
from comparison import ComparisonDetector

def test_user_query():
    """Test the exact user query."""
    
    print("USER QUERY TEST")
    print("=" * 60)
    
    # The exact user query
    description = """Consider the following set of investment projects, all of which have a three-year investment life:
Project Cash Flows
A	   B	   C	   D
0 	-1200 -1800	-1000	-6500
1	     0	600	-1200	 2500
2	     0	900	900	 1900
3	 3000	1700	3500	 2800
i = 10%
Which are the best alternative?"""
    
    discount_rate = 10.0
    
    print("User Query:")
    print(description)
    print(f"Discount Rate: {discount_rate}%")
    print()
    
    # Validate inputs
    validation_error = validate_inputs(description, discount_rate)
    if validation_error:
        print(f"❌ Input validation failed: {validation_error}")
        return False
    
    print("✅ Input validation passed")
    
    # Check comparison detection
    is_comparison = ComparisonDetector.is_comparison_scenario(description)
    print(f"Comparison scenario detected: {is_comparison}")
    
    if not is_comparison:
        print("❌ Should be detected as comparison scenario")
        return False
    
    # Extract alternatives
    alternatives = ComparisonDetector.extract_alternative_names(description)
    print(f"Alternatives extracted: {alternatives}")
    
    if len(alternatives) != 4 or set(alternatives) != {'A', 'B', 'C', 'D'}:
        print(f"❌ Should extract exactly A, B, C, D")
        return False
    
    print("✅ Comparison detection working correctly")
    
    try:
        # Execute workflow
        workflow = InvestmentEvaluationWorkflow(discount_rate=discount_rate/100.0)
        comparison_result = workflow.execute_comparison_workflow(description)
        
        print("✅ Comparison workflow executed successfully")
        print()
        
        print("ANALYSIS RESULTS:")
        print(f"Number of alternatives analyzed: {len(comparison_result.alternatives)}")
        print(f"Recommended alternative: {comparison_result.recommended_alternative}")
        print()
        
        # Display results for each alternative
        for i, (params, results, decision) in enumerate(comparison_result.alternatives):
            print(f"Alternative {alternatives[i]} ({params.project_name}):")
            print(f"  Initial Investment: ${params.initial_investment:,.2f}")
            print(f"  NPV: ${results.npv:,.2f}")
            print(f"  IRR: {results.irr:.2%}")
            print(f"  Decision: {decision.recommendation}")
            print()
        
        # Show recommendation
        recommended_idx = comparison_result.recommended_alternative
        recommended_params = comparison_result.alternatives[recommended_idx][0]
        recommended_results = comparison_result.alternatives[recommended_idx][1]
        
        print("RECOMMENDATION:")
        print(f"Best alternative: {alternatives[recommended_idx]} ({recommended_params.project_name})")
        print(f"NPV: ${recommended_results.npv:,.2f}")
        print(f"IRR: {recommended_results.irr:.2%}")
        print()
        print("Summary:", comparison_result.comparison_summary)
        
        # Test Gradio formatting
        result_tuple = format_comparison_results(comparison_result)
        cashflow_table_update = result_tuple[4]
        
        if cashflow_table_update.get('visible', False):
            print("✅ Comparison tables generated for Gradio interface")
        else:
            print("❌ Comparison tables not generated")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Workflow execution failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_user_query()
    print()
    if success:
        print("🎉 USER QUERY TEST PASSED!")
        print("The API now correctly analyzes all 4 alternatives (A, B, C, D)!")
    else:
        print("❌ USER QUERY TEST FAILED!")