#!/usr/bin/env python3
"""
Quick integration test to verify main.py functionality after the fix.
"""

from gradio_interface import validate_inputs, format_financial_results
from agents import InvestmentEvaluationWorkflow

def test_main_integration():
    """Test that the main interface works after fixing the HTML info parameter."""
    
    print("MAIN INTEGRATION TEST AFTER FIX")
    print("=" * 50)
    
    # Test simple project
    description = "Solar Panel Project requires $50,000 initial investment. Expected cash flows: Year 1: $15,000, Year 2: $18,000, Year 3: $20,000, Year 4: $22,000."
    discount_rate = 10.0
    
    print(f"Testing with: {description}")
    print(f"Discount rate: {discount_rate}%")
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
        
        print("✅ Workflow execution completed")
        
        # Format results for Gradio
        result_tuple = format_financial_results(
            financial_params=financial_params,
            evaluation_results=evaluation_results,
            investment_decision=investment_decision
        )
        
        print("✅ Results formatted for Gradio")
        
        # Check cashflow table
        cashflow_table_update = result_tuple[4]
        if cashflow_table_update.get('visible', False):
            table_html = cashflow_table_update.get('value', '')
            if table_html and 'cashflow-table' in table_html:
                print("✅ Cashflow table generated successfully")
                print(f"  HTML length: {len(table_html)} characters")
                return True
            else:
                print("❌ Cashflow table HTML is empty or invalid")
                return False
        else:
            print("❌ Cashflow table is not visible")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_main_integration()
    print()
    if success:
        print("🎉 MAIN INTEGRATION TEST PASSED!")
        print("The main.py application is working correctly with cashflow tables.")
    else:
        print("❌ MAIN INTEGRATION TEST FAILED!")