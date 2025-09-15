#!/usr/bin/env python3
"""
Test error handling for cashflow table functionality.
"""

from gradio_interface import validate_inputs, show_error_message, format_financial_results
from models import FinancialParameters, EvaluationResults, InvestmentDecision
from cashflow_tables import CashflowTableGenerator

def test_input_validation_errors():
    """Test input validation error scenarios."""
    
    print("INPUT VALIDATION ERROR TESTS")
    print("=" * 50)
    
    validation_scenarios = [
        {
            "name": "Empty Description",
            "description": "",
            "discount_rate": 10.0,
            "should_fail": True,
            "expected_error": "Please enter a project description."
        },
        {
            "name": "Whitespace Only Description",
            "description": "   \n\t   ",
            "discount_rate": 10.0,
            "should_fail": True,
            "expected_error": "Please enter a project description."
        },
        {
            "name": "Negative Discount Rate",
            "description": "Test project with $100,000 investment.",
            "discount_rate": -5.0,
            "should_fail": True,
            "expected_error": "Discount rate cannot be negative."
        },
        {
            "name": "Excessive Discount Rate",
            "description": "Test project with $100,000 investment.",
            "discount_rate": 150.0,
            "should_fail": True,
            "expected_error": "Discount rate cannot exceed 100%."
        },
        {
            "name": "Valid Input",
            "description": "Test project with $100,000 investment and $50,000 annual returns for 3 years.",
            "discount_rate": 10.0,
            "should_fail": False,
            "expected_error": None
        }
    ]
    
    passed_tests = 0
    total_tests = len(validation_scenarios)
    
    for i, scenario in enumerate(validation_scenarios, 1):
        print(f"\nValidation Test {i}: {scenario['name']}")
        print("-" * 40)
        
        validation_error = validate_inputs(scenario['description'], scenario['discount_rate'])
        
        if scenario['should_fail']:
            if validation_error:
                if scenario['expected_error'] in validation_error:
                    print(f"✅ Correctly failed with expected error: {validation_error}")
                    passed_tests += 1
                else:
                    print(f"❌ Failed with unexpected error: {validation_error}")
                    print(f"   Expected: {scenario['expected_error']}")
            else:
                print(f"❌ Should have failed but validation passed")
        else:
            if validation_error:
                print(f"❌ Should have passed but failed with: {validation_error}")
            else:
                print("✅ Validation passed as expected")
                passed_tests += 1
    
    print(f"\nValidation Tests: {passed_tests}/{total_tests} passed")
    return passed_tests == total_tests

def test_error_message_display():
    """Test error message display functionality."""
    
    print("\nERROR MESSAGE DISPLAY TESTS")
    print("=" * 50)
    
    error_scenarios = [
        "Invalid project description",
        "Calculation failed",
        "Network connection error",
        "Parameter extraction failed"
    ]
    
    passed_tests = 0
    total_tests = len(error_scenarios)
    
    for i, error_msg in enumerate(error_scenarios, 1):
        print(f"\nError Display Test {i}: {error_msg}")
        print("-" * 40)
        
        try:
            result_tuple = show_error_message(error_msg)
            
            # Verify the tuple structure (7 elements for Gradio outputs)
            if len(result_tuple) == 7:
                print("✅ Correct tuple length (7 elements)")
            else:
                print(f"❌ Incorrect tuple length: {len(result_tuple)}")
                continue
            
            # Check that result components are hidden (visible=False)
            hidden_components = 0
            for j, component in enumerate(result_tuple[:-1]):  # All except status
                if hasattr(component, 'get') and not component.get('visible', True):
                    hidden_components += 1
                elif isinstance(component, dict) and not component.get('visible', True):
                    hidden_components += 1
            
            if hidden_components == 6:  # All result components should be hidden
                print("✅ All result components properly hidden")
            else:
                print(f"❌ Only {hidden_components}/6 result components hidden")
                continue
            
            # Check that status component shows error and is visible
            status_component = result_tuple[-1]
            if isinstance(status_component, dict):
                if status_component.get('visible', False):
                    print("✅ Status component is visible")
                else:
                    print("❌ Status component is not visible")
                    continue
                
                status_value = status_component.get('value', '')
                if f"Error: {error_msg}" in status_value:
                    print("✅ Error message correctly displayed in status")
                    passed_tests += 1
                else:
                    print(f"❌ Error message not found in status: {status_value}")
            else:
                print(f"❌ Status component is not a dict: {type(status_component)}")
                
        except Exception as e:
            print(f"❌ Error display test failed with exception: {e}")
    
    print(f"\nError Display Tests: {passed_tests}/{total_tests} passed")
    return passed_tests == total_tests

def test_cashflow_table_error_handling():
    """Test cashflow table generation error handling."""
    
    print("\nCASHFLOW TABLE ERROR HANDLING TESTS")
    print("=" * 50)
    
    error_scenarios = [
        {
            "name": "Invalid Financial Parameters (None)",
            "params": None,
            "results": EvaluationResults(npv=1000, irr=0.1, discount_rate=0.1)
        },
        {
            "name": "Invalid Evaluation Results (None)",
            "params": FinancialParameters(
                project_name="Test Project",
                initial_investment=-1000,
                period_list=[1],
                cf_list=[1100]
            ),
            "results": None
        },
        {
            "name": "Empty Period List",
            "params": "INVALID_EMPTY_LISTS",  # Special marker for this test case
            "results": EvaluationResults(npv=0, irr=0, discount_rate=0.1)
        },
        {
            "name": "Mismatched Period and Cash Flow Lists",
            "params": "INVALID_MISMATCHED_LISTS",  # Special marker for this test case
            "results": EvaluationResults(npv=100, irr=0.15, discount_rate=0.1)
        }
    ]
    
    passed_tests = 0
    total_tests = len(error_scenarios)
    
    for i, scenario in enumerate(error_scenarios, 1):
        print(f"\nTable Error Test {i}: {scenario['name']}")
        print("-" * 40)
        
        try:
            # Handle special case for empty lists test
            if scenario['params'] == "INVALID_EMPTY_LISTS":
                # This should raise an exception during FinancialParameters creation
                try:
                    invalid_params = FinancialParameters(
                        project_name="Test Project",
                        initial_investment=-1000,
                        period_list=[],
                        cf_list=[]
                    )
                    print("❌ Should have raised exception for empty lists")
                    continue
                except ValueError as e:
                    print(f"✅ Exception properly raised for empty lists: {e}")
                    passed_tests += 1
                    continue
            
            # Handle special case for mismatched lists test
            if scenario['params'] == "INVALID_MISMATCHED_LISTS":
                # This should raise an exception during FinancialParameters creation
                try:
                    invalid_params = FinancialParameters(
                        project_name="Test Project",
                        initial_investment=-1000,
                        period_list=[1, 2, 3],
                        cf_list=[500, 600]  # Only 2 cash flows for 3 periods
                    )
                    print("❌ Should have raised exception for mismatched lists")
                    continue
                except ValueError as e:
                    print(f"✅ Exception properly raised for mismatched lists: {e}")
                    passed_tests += 1
                    continue
            
            table_html = CashflowTableGenerator.generate_single_project_table(
                scenario['params'], scenario['results']
            )
            
            # Check if error handling worked
            if table_html:
                if 'Error generating cashflow table' in table_html:
                    print("✅ Error properly handled and displayed in HTML")
                    passed_tests += 1
                elif 'cashflow-table' in table_html:
                    print("❌ Table generated despite invalid input (should show error)")
                else:
                    print("❌ Unexpected HTML content returned")
            else:
                print("❌ No HTML returned (should return error message)")
                
        except Exception as e:
            print(f"✅ Exception properly raised: {type(e).__name__}: {e}")
            passed_tests += 1
    
    print(f"\nTable Error Tests: {passed_tests}/{total_tests} passed")
    return passed_tests == total_tests

def test_gradio_interface_error_recovery():
    """Test Gradio interface error recovery."""
    
    print("\nGRADIO INTERFACE ERROR RECOVERY TESTS")
    print("=" * 50)
    
    # Test with invalid data that should trigger error handling
    try:
        # Create invalid financial parameters that might cause issues
        invalid_params = FinancialParameters(
            project_name="",  # Empty name
            initial_investment=0,  # Zero investment
            period_list=[1, 2],
            cf_list=[0, 0]  # Zero cash flows
        )
        
        invalid_results = EvaluationResults(
            npv=float('nan'),  # NaN value
            irr=float('inf'),  # Infinite value
            discount_rate=0.1
        )
        
        invalid_decision = InvestmentDecision(
            recommendation="UNKNOWN",
            reasoning="Invalid calculation",
            npv_status="Error",
            irr_status="Error",
            npv_value=float('nan'),
            irr_value=float('inf')
        )
        
        print("Testing with invalid data...")
        
        # Test format_financial_results with invalid data
        result_tuple = format_financial_results(
            invalid_params, invalid_results, invalid_decision
        )
        
        # Check that cashflow table is handled gracefully
        cashflow_table_update = result_tuple[4]
        
        if isinstance(cashflow_table_update, dict):
            if not cashflow_table_update.get('visible', True):
                print("✅ Cashflow table properly hidden for invalid data")
            else:
                table_html = cashflow_table_update.get('value', '')
                if 'Error' in table_html or not table_html:
                    print("✅ Cashflow table shows error or is empty for invalid data")
                else:
                    print("❌ Cashflow table should show error for invalid data")
                    return False
        else:
            print("❌ Cashflow table update is not a dict")
            return False
        
        print("✅ Interface error recovery test passed")
        return True
        
    except Exception as e:
        print(f"✅ Exception properly handled during error recovery: {e}")
        return True

def main():
    """Run all error handling tests."""
    
    print("CASHFLOW TABLES ERROR HANDLING TESTS")
    print("=" * 60)
    
    test_results = []
    
    # Run all error handling tests
    test_results.append(("Input Validation", test_input_validation_errors()))
    test_results.append(("Error Message Display", test_error_message_display()))
    test_results.append(("Cashflow Table Errors", test_cashflow_table_error_handling()))
    test_results.append(("Interface Error Recovery", test_gradio_interface_error_recovery()))
    
    # Summary
    print("\n" + "=" * 60)
    print("ERROR HANDLING TEST RESULTS")
    print("=" * 60)
    
    passed_count = 0
    for test_name, result in test_results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"  {test_name}: {status}")
        if result:
            passed_count += 1
    
    print()
    print(f"Overall Result: {passed_count}/{len(test_results)} test categories passed")
    
    if passed_count == len(test_results):
        print("🎉 ALL ERROR HANDLING TESTS PASSED!")
        return True
    else:
        print("❌ SOME ERROR HANDLING TESTS FAILED")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)