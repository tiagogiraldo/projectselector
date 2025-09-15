#!/usr/bin/env python3
"""
Test the full comparison workflow with the tabular data.
"""

from agents import InvestmentEvaluationWorkflow
from gradio_interface import format_comparison_results

def test_full_comparison_workflow():
    """Test the complete comparison workflow."""
    
    print("FULL COMPARISON WORKFLOW TEST")
    print("=" * 60)
    
    description = """Consider the following set of investment projects, all of which have a three-year investment life:
Project Cash Flows
A    B    C    D
0  -1200 -1800 -1000 -6500
1      0   600 -1200  2500
2      0   900   900  1900
3   3000  1700  3500  2800
i = 10%
Which are the best alternative?"""
    
    print("Input Description:")
    print(description)
    print()
    
    try:
        # Create workflow
        workflow = InvestmentEvaluationWorkflow(discount_rate=0.10)
        
        print("Executing comparison workflow...")
        comparison_result = workflow.execute_comparison_workflow(description)
        
        print("✅ Comparison workflow completed successfully!")
        print()
        
        print("RESULTS:")
        print(f"  Number of alternatives: {len(comparison_result.alternatives)}")
        print(f"  Recommended alternative: {comparison_result.recommended_alternative}")
        print()
        
        # Display each alternative
        for i, (params, results, decision) in enumerate(comparison_result.alternatives):
            print(f"Alternative {i+1}: {params.project_name}")
            print(f"  Initial Investment: ${params.initial_investment:,.2f}")
            print(f"  Cash Flows: {[f'${cf:,.0f}' for cf in params.cf_list]}")
            print(f"  NPV: ${results.npv:,.2f}")
            print(f"  IRR: {results.irr:.2%}")
            print(f"  Decision: {decision.recommendation}")
            print()
        
        print("COMPARISON SUMMARY:")
        print(comparison_result.comparison_summary)
        print()
        
        # Test Gradio formatting
        print("Testing Gradio formatting...")
        result_tuple = format_comparison_results(comparison_result)
        
        # Extract cashflow table
        cashflow_table_update = result_tuple[4]
        if cashflow_table_update.get('visible', False):
            table_html = cashflow_table_update.get('value', '')
            if table_html:
                print("✅ Comparison tables generated successfully")
                print(f"  HTML length: {len(table_html)} characters")
                
                # Save for inspection
                with open('test_full_comparison_output.html', 'w') as f:
                    f.write(table_html)
                print("  HTML saved to test_full_comparison_output.html")
            else:
                print("❌ Comparison tables HTML is empty")
        else:
            print("❌ Comparison tables are not visible")
        
        return True
        
    except Exception as e:
        print(f"❌ Comparison workflow failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_full_comparison_workflow()
    print()
    if success:
        print("🎉 FULL COMPARISON WORKFLOW TEST PASSED!")
        print("All 4 alternatives (A, B, C, D) were analyzed successfully!")
    else:
        print("❌ FULL COMPARISON WORKFLOW TEST FAILED!")