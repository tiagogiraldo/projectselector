#!/usr/bin/env python3
"""
Test undetermined IRR handling in the main application.
"""

from gradio_interface import validate_inputs, format_financial_results
from agents import InvestmentEvaluationWorkflow

def test_main_undetermined_irr():
    """Test undetermined IRR handling through the main interface."""
    
    print("MAIN APPLICATION UNDETERMINED IRR TEST")
    print("=" * 60)
    
    # Test case that should produce undetermined IRR
    description = "Loss-making project: Initial investment $50,000, Year 1: -$10,000, Year 2: -$15,000, Year 3: -$20,000."
    discount_rate = 10.0
    
    print(f"Test Description: {description}")
    print(f"Discount Rate: {discount_rate}%")
    print()
    
    # Validate inputs
    validation_error = validate_inputs(description, discount_rate)
    if validation_error:
        print(f"❌ Input validation failed: {validation_error}")
        return False
    
    print("✅ Input validation passed")
    
    try:
        # Execute workflow
        workflow = InvestmentEvaluationWorkflow(discount_rate=discount_rate/100.0)
        financial_params, evaluation_results, investment_decision = workflow.execute_workflow(description)
        
        print("✅ Workflow executed successfully")
        print()
        
        print("RESULTS:")
        print(f"  Project: {financial_params.project_name}")
        print(f"  NPV: ${evaluation_results.npv:,.2f}")
        
        # Check IRR handling
        import math
        if math.isnan(evaluation_results.irr):
            print(f"  IRR: Undetermined (NaN) ✅")
        else:
            print(f"  IRR: {evaluation_results.irr:.2%}")
        
        print(f"  Decision: {investment_decision.recommendation}")
        print(f"  IRR Status: {investment_decision.irr_status}")
        print()
        
        # Test Gradio formatting
        print("GRADIO INTERFACE FORMATTING:")
        result_tuple = format_financial_results(
            financial_params, evaluation_results, investment_decision
        )
        
        # Check each Gradio output
        project_name_display = result_tuple[0]['value']
        npv_display = result_tuple[1]['value']
        irr_display = result_tuple[2]['value']
        recommendation_display = result_tuple[3]['value']
        
        print(f"  Project Name: {project_name_display}")
        print(f"  NPV Display: ${npv_display:,.2f}")
        print(f"  IRR Display: {irr_display}")
        print(f"  Recommendation: {recommendation_display}")
        
        # Verify IRR display
        if math.isnan(evaluation_results.irr):
            if irr_display == "Undetermined":
                print("  ✅ IRR correctly displayed as 'Undetermined'")
            else:
                print(f"  ❌ IRR should be 'Undetermined', got: {irr_display}")
                return False
        
        # Verify decision is still made despite undetermined IRR
        if investment_decision.recommendation in ["APPROVE", "REJECT"]:
            print("  ✅ Investment decision made despite undetermined IRR")
        else:
            print(f"  ❌ Invalid decision: {investment_decision.recommendation}")
            return False
        
        # Verify cashflow table is generated
        cashflow_table_update = result_tuple[4]
        if cashflow_table_update.get('visible', False):
            print("  ✅ Cashflow table generated successfully")
        else:
            print("  ❌ Cashflow table not generated")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_main_undetermined_irr()
    print()
    if success:
        print("🎉 MAIN APPLICATION UNDETERMINED IRR TEST PASSED!")
        print("The main application correctly handles undetermined IRR scenarios!")
    else:
        print("❌ MAIN APPLICATION UNDETERMINED IRR TEST FAILED!")