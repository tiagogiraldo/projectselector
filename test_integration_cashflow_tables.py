#!/usr/bin/env python3
"""
Integration test script for cashflow tables in the Gradio interface.

This script tests the cashflow table functionality by directly calling
the evaluation functions and verifying the output.
"""

import sys
import os
from typing import Tuple
from models import Config
from gradio_interface import validate_inputs, format_financial_results, format_comparison_results
from agents import InvestmentEvaluationWorkflow
from comparison import ComparisonDetector


def test_single_project_cashflow_table():
    """
    Test single project cashflow table through the evaluation workflow.
    
    This test uses the Solar Panel Project example from the task requirements.
    """
    print("=" * 80)
    print("TEST 4.1: Single Project Cashflow Table")
    print("=" * 80)
    
    # Test input from task requirements
    project_description = (
        "Solar Panel Project requires $50,000 initial investment. "
        "Expected cash flows: Year 1: $15,000, Year 2: $18,000, "
        "Year 3: $20,000, Year 4: $22,000."
    )
    discount_rate = 10.0  # 10% as percentage
    
    print(f"Input Description: {project_description}")
    print(f"Discount Rate: {discount_rate}%")
    print()
    
    # Validate inputs
    validation_error = validate_inputs(project_description, discount_rate)
    if validation_error:
        print(f"❌ Input validation failed: {validation_error}")
        return False
    
    print("✅ Input validation passed")
    
    try:
        # Convert percentage to decimal for workflow
        discount_rate_decimal = discount_rate / 100.0
        
        # Create workflow
        workflow = InvestmentEvaluationWorkflow(discount_rate=discount_rate_decimal)
        
        # Check if this is a comparison scenario (should be False)
        is_comparison = ComparisonDetector.is_comparison_scenario(project_description)
        print(f"Is comparison scenario: {is_comparison}")
        
        if is_comparison:
            print("❌ Test failed: Single project detected as comparison scenario")
            return False
        
        # Execute single project workflow
        print("Executing workflow...")
        financial_params, evaluation_results, investment_decision = workflow.execute_workflow(project_description)
        
        print("✅ Workflow execution completed")
        print()
        
        # Display extracted financial parameters
        print("EXTRACTED FINANCIAL PARAMETERS:")
        print(f"  Project Name: {financial_params.project_name}")
        print(f"  Initial Investment: ${financial_params.initial_investment:,.2f}")
        print(f"  Periods: {financial_params.period_list}")
        print(f"  Cash Flows: {[f'${cf:,.2f}' for cf in financial_params.cf_list]}")
        print()
        
        # Display evaluation results
        print("EVALUATION RESULTS:")
        print(f"  NPV: ${evaluation_results.npv:,.2f}")
        print(f"  IRR: {evaluation_results.irr:.2%}")
        print(f"  Discount Rate: {evaluation_results.discount_rate:.2%}")
        print()
        
        # Display investment decision
        print("INVESTMENT DECISION:")
        print(f"  Recommendation: {investment_decision.recommendation}")
        print(f"  NPV Status: {investment_decision.npv_status}")
        print(f"  IRR Status: {investment_decision.irr_status}")
        print()
        
        # Format results for Gradio display
        print("FORMATTING RESULTS FOR GRADIO DISPLAY...")
        result_tuple = format_financial_results(
            financial_params=financial_params,
            evaluation_results=evaluation_results,
            investment_decision=investment_decision
        )
        
        # Extract formatted results
        (project_name_update, npv_update, irr_update, 
         recommendation_update, cashflow_table_update, 
         analysis_update, status_update) = result_tuple
        
        print("✅ Results formatted successfully")
        print()
        
        # Verify cashflow table generation
        print("CASHFLOW TABLE VERIFICATION:")
        if cashflow_table_update.get('visible', False):
            print("✅ Cashflow table is visible")
            
            # Get the HTML content
            table_html = cashflow_table_update.get('value', '')
            if table_html:
                print("✅ Cashflow table HTML generated")
                print(f"  HTML length: {len(table_html)} characters")
                
                # Check for key elements in the HTML
                required_elements = [
                    'cashflow-table',
                    'Period',
                    'Cash Flow',
                    'Present Value',
                    'Cumulative Cash Flow',
                    'Cumulative Present Value',
                    financial_params.project_name
                ]
                
                missing_elements = []
                for element in required_elements:
                    if element not in table_html:
                        missing_elements.append(element)
                
                if missing_elements:
                    print(f"❌ Missing elements in HTML: {missing_elements}")
                    return False
                else:
                    print("✅ All required elements found in HTML")
                
                # Verify periods and cash flows are present
                periods_found = all(str(period) in table_html for period in [0] + financial_params.period_list)
                if periods_found:
                    print("✅ All periods found in table")
                else:
                    print("❌ Not all periods found in table")
                    return False
                
                # Check for currency formatting
                if '$' in table_html and ',' in table_html:
                    print("✅ Currency formatting detected")
                else:
                    print("❌ Currency formatting not detected")
                    return False
                
                # Check for color coding classes
                if 'positive-value' in table_html or 'negative-value' in table_html:
                    print("✅ Color coding classes found")
                else:
                    print("❌ Color coding classes not found")
                    return False
                
            else:
                print("❌ Cashflow table HTML is empty")
                return False
        else:
            print("❌ Cashflow table is not visible")
            return False
        
        # Verify NPV consistency
        print()
        print("NPV CONSISTENCY VERIFICATION:")
        displayed_npv = npv_update.get('value', 0)
        calculated_npv = evaluation_results.npv
        
        print(f"  Displayed NPV: ${displayed_npv:,.2f}")
        print(f"  Calculated NPV: ${calculated_npv:,.2f}")
        
        # Allow for small floating point differences
        npv_difference = abs(displayed_npv - calculated_npv)
        if npv_difference < 0.01:
            print("✅ NPV values match")
        else:
            print(f"❌ NPV values don't match (difference: ${npv_difference:.2f})")
            return False
        
        print()
        print("=" * 80)
        print("✅ TEST 4.1 PASSED: Single Project Cashflow Table")
        print("=" * 80)
        return True
        
    except Exception as e:
        print(f"❌ Test failed with exception: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_comparison_scenario_cashflow_tables():
    """
    Test comparison scenario cashflow tables through the evaluation workflow.
    
    This test uses a photocopier comparison example.
    """
    print("=" * 80)
    print("TEST 4.2: Comparison Scenario Cashflow Tables")
    print("=" * 80)
    
    # Test input for comparison scenario
    project_description = (
        "We need to choose between two photocopier machines. "
        "Xerox Machine costs $25,000 initially and generates savings of "
        "$8,000 per year for 4 years. "
        "Canon Machine costs $30,000 initially and generates savings of "
        "$9,500 per year for 4 years."
    )
    discount_rate = 10.0  # 10% as percentage
    
    print(f"Input Description: {project_description}")
    print(f"Discount Rate: {discount_rate}%")
    print()
    
    # Validate inputs
    validation_error = validate_inputs(project_description, discount_rate)
    if validation_error:
        print(f"❌ Input validation failed: {validation_error}")
        return False
    
    print("✅ Input validation passed")
    
    try:
        # Convert percentage to decimal for workflow
        discount_rate_decimal = discount_rate / 100.0
        
        # Create workflow
        workflow = InvestmentEvaluationWorkflow(discount_rate=discount_rate_decimal)
        
        # Check if this is a comparison scenario (should be True)
        is_comparison = ComparisonDetector.is_comparison_scenario(project_description)
        print(f"Is comparison scenario: {is_comparison}")
        
        if not is_comparison:
            print("❌ Test failed: Comparison project not detected as comparison scenario")
            return False
        
        # Execute comparison workflow
        print("Executing comparison workflow...")
        comparison_result = workflow.execute_comparison_workflow(project_description)
        
        print("✅ Comparison workflow execution completed")
        print()
        
        # Display comparison results
        print("COMPARISON RESULTS:")
        print(f"  Number of alternatives: {len(comparison_result.alternatives)}")
        print(f"  Recommended alternative: {comparison_result.recommended_alternative}")
        print()
        
        for i, (financial_params, evaluation_results, investment_decision) in enumerate(comparison_result.alternatives):
            print(f"  Alternative {i + 1}: {financial_params.project_name}")
            print(f"    Initial Investment: ${financial_params.initial_investment:,.2f}")
            print(f"    NPV: ${evaluation_results.npv:,.2f}")
            print(f"    IRR: {evaluation_results.irr:.2%}")
            print(f"    Recommendation: {investment_decision.recommendation}")
            print()
        
        # Format results for Gradio display
        print("FORMATTING COMPARISON RESULTS FOR GRADIO DISPLAY...")
        result_tuple = format_comparison_results(comparison_result)
        
        # Extract formatted results
        (project_name_update, npv_update, irr_update, 
         recommendation_update, cashflow_table_update, 
         analysis_update, status_update) = result_tuple
        
        print("✅ Comparison results formatted successfully")
        print()
        
        # Verify comparison cashflow tables generation
        print("COMPARISON CASHFLOW TABLES VERIFICATION:")
        if cashflow_table_update.get('visible', False):
            print("✅ Comparison cashflow tables are visible")
            
            # Get the HTML content
            table_html = cashflow_table_update.get('value', '')
            if table_html:
                print("✅ Comparison cashflow tables HTML generated")
                print(f"  HTML length: {len(table_html)} characters")
                
                # Check for key elements in the HTML
                required_elements = [
                    'comparison-container',
                    'Investment Alternatives Comparison',
                    'alternative-section',
                    'cashflow-table',
                    'RECOMMENDED'
                ]
                
                missing_elements = []
                for element in required_elements:
                    if element not in table_html:
                        missing_elements.append(element)
                
                if missing_elements:
                    print(f"❌ Missing elements in HTML: {missing_elements}")
                    return False
                else:
                    print("✅ All required elements found in HTML")
                
                # Verify each alternative has its own table
                alternative_count = table_html.count('alternative-section')
                expected_count = len(comparison_result.alternatives)
                
                if alternative_count == expected_count:
                    print(f"✅ Found {alternative_count} alternative sections (expected {expected_count})")
                else:
                    print(f"❌ Found {alternative_count} alternative sections, expected {expected_count}")
                    return False
                
                # Check that each alternative name appears in the HTML
                for financial_params, _, _ in comparison_result.alternatives:
                    if financial_params.project_name not in table_html:
                        print(f"❌ Alternative name '{financial_params.project_name}' not found in HTML")
                        return False
                
                print("✅ All alternative names found in HTML")
                
                # Check for currency formatting
                if '$' in table_html and ',' in table_html:
                    print("✅ Currency formatting detected")
                else:
                    print("❌ Currency formatting not detected")
                    return False
                
                # Check for color coding classes
                if 'positive-value' in table_html or 'negative-value' in table_html:
                    print("✅ Color coding classes found")
                else:
                    print("❌ Color coding classes not found")
                    return False
                
            else:
                print("❌ Comparison cashflow tables HTML is empty")
                return False
        else:
            print("❌ Comparison cashflow tables are not visible")
            return False
        
        print()
        print("=" * 80)
        print("✅ TEST 4.2 PASSED: Comparison Scenario Cashflow Tables")
        print("=" * 80)
        return True
        
    except Exception as e:
        print(f"❌ Test failed with exception: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_various_project_scenarios():
    """
    Test various project scenarios with different characteristics.
    """
    print("=" * 80)
    print("TEST 4.3: Various Project Scenarios")
    print("=" * 80)
    
    test_scenarios = [
        {
            "name": "Equipment Upgrade (3 years)",
            "description": "Equipment Upgrade Project requires $80,000 initial investment. Expected cash flows: Year 1: $35,000, Year 2: $40,000, Year 3: $45,000.",
            "discount_rate": 8.0
        },
        {
            "name": "Software Development (5 years)",
            "description": "Software Development Project needs $150,000 upfront investment. Projected returns: Year 1: $20,000, Year 2: $35,000, Year 3: $50,000, Year 4: $60,000, Year 5: $70,000.",
            "discount_rate": 12.0
        },
        {
            "name": "Manufacturing (8 years)",
            "description": "Manufacturing Expansion requires $500,000 initial investment. Expected cash flows: Year 1: $50,000, Year 2: $75,000, Year 3: $100,000, Year 4: $125,000, Year 5: $150,000, Year 6: $175,000, Year 7: $200,000, Year 8: $180,000.",
            "discount_rate": 10.0
        },
        {
            "name": "High Discount Rate Test",
            "description": "High Risk Project requires $100,000 initial investment. Expected cash flows: Year 1: $40,000, Year 2: $50,000, Year 3: $60,000.",
            "discount_rate": 25.0
        }
    ]
    
    passed_tests = 0
    total_tests = len(test_scenarios)
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\nScenario {i}: {scenario['name']}")
        print("-" * 60)
        
        try:
            # Convert percentage to decimal for workflow
            discount_rate_decimal = scenario['discount_rate'] / 100.0
            
            # Create workflow
            workflow = InvestmentEvaluationWorkflow(discount_rate=discount_rate_decimal)
            
            # Execute workflow
            financial_params, evaluation_results, investment_decision = workflow.execute_workflow(scenario['description'])
            
            # Format results
            result_tuple = format_financial_results(
                financial_params=financial_params,
                evaluation_results=evaluation_results,
                investment_decision=investment_decision
            )
            
            # Extract cashflow table
            cashflow_table_update = result_tuple[4]
            
            # Basic verification
            if cashflow_table_update.get('visible', False):
                table_html = cashflow_table_update.get('value', '')
                if table_html and 'cashflow-table' in table_html:
                    print(f"✅ {scenario['name']}: Cashflow table generated successfully")
                    
                    # Verify time horizon
                    expected_periods = len(financial_params.period_list)
                    print(f"  Time horizon: {expected_periods} years")
                    print(f"  NPV: ${evaluation_results.npv:,.2f}")
                    print(f"  IRR: {evaluation_results.irr:.2%}")
                    print(f"  Recommendation: {investment_decision.recommendation}")
                    
                    passed_tests += 1
                else:
                    print(f"❌ {scenario['name']}: Cashflow table generation failed")
            else:
                print(f"❌ {scenario['name']}: Cashflow table not visible")
                
        except Exception as e:
            print(f"❌ {scenario['name']}: Test failed with exception: {str(e)}")
    
    print()
    print(f"SUMMARY: {passed_tests}/{total_tests} scenarios passed")
    
    if passed_tests == total_tests:
        print("=" * 80)
        print("✅ TEST 4.3 PASSED: Various Project Scenarios")
        print("=" * 80)
        return True
    else:
        print("=" * 80)
        print("❌ TEST 4.3 FAILED: Some scenarios failed")
        print("=" * 80)
        return False


def test_error_handling():
    """
    Test error handling scenarios.
    """
    print("=" * 80)
    print("TEST 4.4: Error Handling")
    print("=" * 80)
    
    error_scenarios = [
        {
            "name": "Empty Description",
            "description": "",
            "discount_rate": 10.0,
            "should_fail_validation": True
        },
        {
            "name": "Negative Discount Rate",
            "description": "Test project with $100,000 investment and $50,000 annual returns for 3 years.",
            "discount_rate": -5.0,
            "should_fail_validation": True
        },
        {
            "name": "Excessive Discount Rate",
            "description": "Test project with $100,000 investment and $50,000 annual returns for 3 years.",
            "discount_rate": 150.0,
            "should_fail_validation": True
        },
        {
            "name": "Incomplete Project Data",
            "description": "This is a project but no financial details provided.",
            "discount_rate": 10.0,
            "should_fail_validation": False
        }
    ]
    
    passed_tests = 0
    total_tests = len(error_scenarios)
    
    for i, scenario in enumerate(error_scenarios, 1):
        print(f"\nError Scenario {i}: {scenario['name']}")
        print("-" * 60)
        
        # Test input validation
        validation_error = validate_inputs(scenario['description'], scenario['discount_rate'])
        
        if scenario['should_fail_validation']:
            if validation_error:
                print(f"✅ Input validation correctly failed: {validation_error}")
                passed_tests += 1
            else:
                print("❌ Input validation should have failed but didn't")
        else:
            if validation_error:
                print(f"❌ Input validation failed unexpectedly: {validation_error}")
            else:
                print("✅ Input validation passed as expected")
                
                # Test workflow execution with incomplete data
                try:
                    discount_rate_decimal = scenario['discount_rate'] / 100.0
                    workflow = InvestmentEvaluationWorkflow(discount_rate=discount_rate_decimal)
                    
                    # This should potentially fail during workflow execution
                    financial_params, evaluation_results, investment_decision = workflow.execute_workflow(scenario['description'])
                    
                    # If it doesn't fail, check that cashflow table is handled gracefully
                    result_tuple = format_financial_results(
                        financial_params=financial_params,
                        evaluation_results=evaluation_results,
                        investment_decision=investment_decision
                    )
                    
                    cashflow_table_update = result_tuple[4]
                    
                    # The table should either be hidden or show an error message
                    if not cashflow_table_update.get('visible', False):
                        print("✅ Cashflow table correctly hidden for incomplete data")
                        passed_tests += 1
                    else:
                        table_html = cashflow_table_update.get('value', '')
                        if 'Error' in table_html or not table_html:
                            print("✅ Cashflow table shows error or is empty for incomplete data")
                            passed_tests += 1
                        else:
                            print("❌ Cashflow table should be hidden or show error for incomplete data")
                    
                except Exception as e:
                    print(f"✅ Workflow correctly failed with incomplete data: {str(e)}")
                    passed_tests += 1
    
    print()
    print(f"SUMMARY: {passed_tests}/{total_tests} error scenarios handled correctly")
    
    if passed_tests == total_tests:
        print("=" * 80)
        print("✅ TEST 4.4 PASSED: Error Handling")
        print("=" * 80)
        return True
    else:
        print("=" * 80)
        print("❌ TEST 4.4 FAILED: Some error scenarios not handled correctly")
        print("=" * 80)
        return False


def main():
    """
    Run all integration tests for cashflow tables.
    """
    print("CASHFLOW TABLES INTEGRATION TESTING")
    print("=" * 80)
    print("Testing cashflow table functionality through main.py interface")
    print("=" * 80)
    
    # Run all tests
    test_results = []
    
    # Test 4.1: Single project cashflow table
    test_results.append(("4.1 Single Project", test_single_project_cashflow_table()))
    
    # Test 4.2: Comparison scenario cashflow tables
    test_results.append(("4.2 Comparison Scenario", test_comparison_scenario_cashflow_tables()))
    
    # Test 4.3: Various project scenarios
    test_results.append(("4.3 Various Scenarios", test_various_project_scenarios()))
    
    # Test 4.4: Error handling
    test_results.append(("4.4 Error Handling", test_error_handling()))
    
    # Summary
    print("\n" + "=" * 80)
    print("FINAL TEST RESULTS")
    print("=" * 80)
    
    passed_count = 0
    for test_name, result in test_results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"  {test_name}: {status}")
        if result:
            passed_count += 1
    
    print()
    print(f"Overall Result: {passed_count}/{len(test_results)} tests passed")
    
    if passed_count == len(test_results):
        print("🎉 ALL INTEGRATION TESTS PASSED!")
        return True
    else:
        print("❌ SOME INTEGRATION TESTS FAILED")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)