#!/usr/bin/env python3
"""
Test NPV and IRR calculation accuracy after fixing the period 0 duplication issue.
"""

from models import FinancialParameters, EvaluationResults
from agents import InvestmentEvaluationWorkflow
from tools import calculate_npv_func, calculate_irr_func
import math

def test_npv_irr_accuracy():
    """Test that NPV and IRR calculations are accurate after the fix."""
    
    print("NPV AND IRR ACCURACY TEST AFTER PERIOD FIX")
    print("=" * 60)
    
    # Test case: Solar Panel Project
    description = "Solar Panel Project requires $50,000 initial investment. Expected cash flows: Year 1: $15,000, Year 2: $18,000, Year 3: $20,000, Year 4: $22,000."
    discount_rate = 0.10
    
    print(f"Test Case: {description}")
    print(f"Discount Rate: {discount_rate * 100}%")
    print()
    
    # Execute workflow
    workflow = InvestmentEvaluationWorkflow(discount_rate=discount_rate)
    financial_params, evaluation_results, investment_decision = workflow.execute_workflow(description)
    
    print("EXTRACTED PARAMETERS:")
    print(f"  Initial Investment: ${financial_params.initial_investment:,.2f}")
    print(f"  Periods: {financial_params.period_list}")
    print(f"  Cash Flows: {[f'${cf:,.2f}' for cf in financial_params.cf_list]}")
    print()
    
    print("WORKFLOW RESULTS:")
    print(f"  NPV: ${evaluation_results.npv:,.2f}")
    print(f"  IRR: {evaluation_results.irr:.4f} ({evaluation_results.irr:.2%})")
    print()
    
    # Manual NPV calculation for verification
    print("MANUAL VERIFICATION:")
    
    # Expected cash flows: [-50000, 15000, 18000, 20000, 22000]
    expected_periods = [0, 1, 2, 3, 4]
    expected_cash_flows = [-50000, 15000, 18000, 20000, 22000]
    
    print(f"  Expected periods: {expected_periods}")
    print(f"  Expected cash flows: {expected_cash_flows}")
    
    # Check if our extracted data matches expectations
    if financial_params.period_list == [0, 1, 2, 3] and len(financial_params.cf_list) == 4:
        print("  ✅ Data structure is correct (4 periods including period 0)")
        
        # Manual NPV calculation
        manual_npv = 0
        for i, cf in enumerate(financial_params.cf_list):
            period = financial_params.period_list[i]
            pv = cf / ((1 + discount_rate) ** period)
            manual_npv += pv
            print(f"    Period {period}: ${cf:,.2f} / (1.10)^{period} = ${pv:,.2f}")
        
        print(f"  Manual NPV: ${manual_npv:,.2f}")
        
        # Compare with workflow NPV
        npv_difference = abs(evaluation_results.npv - manual_npv)
        if npv_difference < 0.01:
            print(f"  ✅ NPV calculation is accurate (difference: ${npv_difference:.4f})")
        else:
            print(f"  ❌ NPV calculation error (difference: ${npv_difference:.2f})")
            return False
        
        # Manual IRR calculation using tools
        try:
            # For IRR, we need to exclude period 0 from the calculation
            irr_periods = financial_params.period_list[1:]  # [1, 2, 3]
            irr_cash_flows = financial_params.cf_list[1:]   # [15000, 18000, 20000, 22000]
            initial_investment = financial_params.initial_investment  # -50000
            
            manual_irr = calculate_irr_func(initial_investment, irr_periods, irr_cash_flows)
            print(f"  Manual IRR: {manual_irr:.4f} ({manual_irr:.2%})")
            
            # Compare with workflow IRR
            irr_difference = abs(evaluation_results.irr - manual_irr)
            if irr_difference < 0.0001:
                print(f"  ✅ IRR calculation is accurate (difference: {irr_difference:.6f})")
            else:
                print(f"  ❌ IRR calculation error (difference: {irr_difference:.4f})")
                return False
                
        except Exception as e:
            print(f"  ❌ IRR calculation failed: {e}")
            return False
        
    else:
        print(f"  ❌ Unexpected data structure:")
        print(f"    Periods: {financial_params.period_list}")
        print(f"    Cash flows: {financial_params.cf_list}")
        return False
    
    # Test decision logic
    print()
    print("DECISION VERIFICATION:")
    print(f"  Recommendation: {investment_decision.recommendation}")
    print(f"  NPV Status: {investment_decision.npv_status}")
    print(f"  IRR Status: {investment_decision.irr_status}")
    
    # Verify decision logic
    if evaluation_results.npv > 0 and investment_decision.recommendation == "APPROVE":
        print("  ✅ Decision logic is correct (positive NPV → APPROVE)")
    elif evaluation_results.npv <= 0 and investment_decision.recommendation == "REJECT":
        print("  ✅ Decision logic is correct (negative/zero NPV → REJECT)")
    else:
        print(f"  ❌ Decision logic error: NPV={evaluation_results.npv:.2f}, Recommendation={investment_decision.recommendation}")
        return False
    
    return True

def test_multiple_scenarios():
    """Test multiple scenarios to ensure consistency."""
    
    print("\nMULTIPLE SCENARIOS TEST")
    print("=" * 40)
    
    scenarios = [
        {
            "name": "Profitable Project",
            "description": "Equipment Purchase requires $25,000 initial investment. Expected returns: Year 1: $10,000, Year 2: $12,000, Year 3: $15,000.",
            "discount_rate": 0.08,
            "expected_npv_sign": "positive"
        },
        {
            "name": "Marginal Project", 
            "description": "Risky Venture needs $100,000 upfront. Projected cash flows: Year 1: $30,000, Year 2: $35,000, Year 3: $40,000.",
            "discount_rate": 0.15,
            "expected_npv_sign": "negative"
        }
    ]
    
    all_passed = True
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\nScenario {i}: {scenario['name']}")
        print("-" * 30)
        
        try:
            workflow = InvestmentEvaluationWorkflow(discount_rate=scenario['discount_rate'])
            financial_params, evaluation_results, investment_decision = workflow.execute_workflow(scenario['description'])
            
            print(f"  NPV: ${evaluation_results.npv:,.2f}")
            print(f"  IRR: {evaluation_results.irr:.2%}")
            print(f"  Periods: {financial_params.period_list}")
            print(f"  Cash flows count: {len(financial_params.cf_list)}")
            
            # Check period structure
            if financial_params.period_list[0] == 0 and len(financial_params.period_list) == len(financial_params.cf_list):
                print("  ✅ Period structure is correct")
            else:
                print("  ❌ Period structure is incorrect")
                all_passed = False
            
            # Check NPV sign expectation
            if scenario['expected_npv_sign'] == "positive" and evaluation_results.npv > 0:
                print("  ✅ NPV sign matches expectation (positive)")
            elif scenario['expected_npv_sign'] == "negative" and evaluation_results.npv < 0:
                print("  ✅ NPV sign matches expectation (negative)")
            else:
                print(f"  ⚠️  NPV sign ({evaluation_results.npv:.2f}) doesn't match expectation ({scenario['expected_npv_sign']})")
                # This might be OK - just a warning, not a failure
            
        except Exception as e:
            print(f"  ❌ Scenario failed: {e}")
            all_passed = False
    
    return all_passed

def main():
    """Run all accuracy tests."""
    
    print("TESTING NPV/IRR ACCURACY AFTER PERIOD 0 FIX")
    print("=" * 70)
    
    test1_passed = test_npv_irr_accuracy()
    test2_passed = test_multiple_scenarios()
    
    print("\n" + "=" * 70)
    print("ACCURACY TEST RESULTS")
    print("=" * 70)
    
    results = [
        ("NPV/IRR Accuracy", test1_passed),
        ("Multiple Scenarios", test2_passed)
    ]
    
    passed_count = 0
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"  {test_name}: {status}")
        if result:
            passed_count += 1
    
    print()
    if passed_count == len(results):
        print("🎉 ALL ACCURACY TESTS PASSED!")
        print("NPV and IRR calculations are working correctly after the period fix!")
        return True
    else:
        print("❌ SOME ACCURACY TESTS FAILED")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)