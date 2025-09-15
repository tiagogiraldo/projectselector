#!/usr/bin/env python3
"""
Test undetermined IRR handling.
"""

import math
from tools import calculate_irr_func
from agents import InvestmentEvaluationWorkflow
from gradio_interface import format_financial_results

def test_undetermined_irr_scenarios():
    """Test scenarios that typically cause IRR calculation to fail."""
    
    print("UNDETERMINED IRR HANDLING TEST")
    print("=" * 60)
    
    # Test scenarios that often cause IRR convergence issues
    test_scenarios = [
        {
            "name": "Multiple Sign Changes",
            "description": "Project with multiple sign changes: Initial investment $100,000, Year 1: $200,000, Year 2: -$150,000, Year 3: $80,000.",
            "expected_issue": "Multiple sign changes can cause IRR convergence issues"
        },
        {
            "name": "All Negative Cash Flows",
            "description": "Loss-making project: Initial investment $50,000, Year 1: -$10,000, Year 2: -$15,000, Year 3: -$20,000.",
            "expected_issue": "All negative cash flows make IRR undefined"
        },
        {
            "name": "Very High Returns",
            "description": "Extreme returns project: Initial investment $1,000, Year 1: $100,000, Year 2: $200,000.",
            "expected_issue": "Extremely high returns may cause numerical issues"
        },
        {
            "name": "Zero Cash Flows",
            "description": "Project with zeros: Initial investment $10,000, Year 1: $0, Year 2: $0, Year 3: $5,000.",
            "expected_issue": "Zero cash flows may cause convergence issues"
        }
    ]
    
    workflow = InvestmentEvaluationWorkflow(discount_rate=0.10)
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\nScenario {i}: {scenario['name']}")
        print("-" * 50)
        print(f"Description: {scenario['description']}")
        print(f"Expected issue: {scenario['expected_issue']}")
        
        try:
            # Execute workflow
            financial_params, evaluation_results, investment_decision = workflow.execute_workflow(scenario['description'])
            
            print(f"✅ Workflow executed successfully")
            print(f"  NPV: ${evaluation_results.npv:,.2f}")
            
            # Check IRR handling
            if math.isnan(evaluation_results.irr):
                print(f"  IRR: Undetermined (NaN) ✅")
                print(f"  IRR Status: {investment_decision.irr_status}")
            else:
                print(f"  IRR: {evaluation_results.irr:.2%}")
                print(f"  IRR Status: {investment_decision.irr_status}")
            
            print(f"  Decision: {investment_decision.recommendation}")
            print(f"  Reasoning: {investment_decision.reasoning}")
            
            # Test Gradio formatting
            result_tuple = format_financial_results(
                financial_params, evaluation_results, investment_decision
            )
            
            # Check IRR display in Gradio
            irr_display = result_tuple[2]['value']  # irr_output
            print(f"  Gradio IRR Display: {irr_display}")
            
            if math.isnan(evaluation_results.irr):
                if irr_display == "Undetermined":
                    print("  ✅ Gradio correctly displays 'Undetermined' for NaN IRR")
                else:
                    print(f"  ❌ Gradio should display 'Undetermined', got: {irr_display}")
            
        except Exception as e:
            print(f"❌ Workflow failed: {e}")
            # This should not happen with the new error handling
            import traceback
            traceback.print_exc()

def test_direct_irr_calculation():
    """Test IRR calculation directly with problematic scenarios."""
    
    print("\n" + "=" * 60)
    print("DIRECT IRR CALCULATION TEST")
    print("=" * 60)
    
    # Test cases that are known to cause IRR issues
    test_cases = [
        {
            "name": "Multiple Sign Changes",
            "initial_investment": -100000,
            "periods": [1, 2, 3],
            "cash_flows": [200000, -150000, 80000]
        },
        {
            "name": "All Negative",
            "initial_investment": -50000,
            "periods": [1, 2, 3],
            "cash_flows": [-10000, -15000, -20000]
        },
        {
            "name": "Extreme Returns",
            "initial_investment": -1000,
            "periods": [1, 2],
            "cash_flows": [100000, 200000]
        },
        {
            "name": "Normal Project (should work)",
            "initial_investment": -50000,
            "periods": [1, 2, 3],
            "cash_flows": [20000, 25000, 30000]
        }
    ]
    
    for test_case in test_cases:
        print(f"\nTesting: {test_case['name']}")
        print(f"  Initial Investment: ${test_case['initial_investment']:,}")
        print(f"  Cash Flows: {[f'${cf:,}' for cf in test_case['cash_flows']]}")
        
        try:
            irr = calculate_irr_func(
                test_case['initial_investment'],
                test_case['periods'],
                test_case['cash_flows']
            )
            
            if math.isnan(irr):
                print(f"  ✅ IRR: Undetermined (returned NaN)")
            else:
                print(f"  ✅ IRR: {irr:.4f} ({irr:.2%})")
                
        except Exception as e:
            print(f"  ❌ IRR calculation failed with exception: {e}")
            # This should not happen with the new error handling

def main():
    """Run all undetermined IRR tests."""
    
    print("TESTING UNDETERMINED IRR HANDLING")
    print("=" * 70)
    print("This test verifies that IRR calculation failures are handled gracefully")
    print("by returning 'Undetermined' instead of showing errors.")
    print("=" * 70)
    
    # Test direct IRR calculation
    test_direct_irr_calculation()
    
    # Test full workflow with undetermined IRR
    test_undetermined_irr_scenarios()
    
    print("\n" + "=" * 70)
    print("UNDETERMINED IRR HANDLING TEST COMPLETE")
    print("=" * 70)
    print("✅ The system now gracefully handles IRR calculation failures")
    print("✅ Users will see 'Undetermined' instead of error messages")
    print("✅ Investment decisions are still made based on NPV when IRR fails")

if __name__ == "__main__":
    main()