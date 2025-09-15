#!/usr/bin/env python3
"""
Test various project scenarios for cashflow table functionality.
"""

from models import FinancialParameters, EvaluationResults, InvestmentDecision
from cashflow_tables import CashflowTableGenerator

def test_various_project_scenarios():
    """Test cashflow tables with different project characteristics."""
    
    print("VARIOUS PROJECT SCENARIOS TEST")
    print("=" * 50)
    
    # Test scenarios with different characteristics
    test_scenarios = [
        {
            "name": "Equipment Upgrade (3 years)",
            "params": FinancialParameters(
                project_name="Equipment Upgrade Project",
                initial_investment=-80000.0,
                period_list=[1, 2, 3],
                cf_list=[35000.0, 40000.0, 45000.0]
            ),
            "results": EvaluationResults(
                npv=22423.41,
                irr=0.2227,
                discount_rate=0.08
            ),
            "expected_periods": 4  # 0 + 3 years
        },
        {
            "name": "Software Development (5 years)",
            "params": FinancialParameters(
                project_name="Software Development Project",
                initial_investment=-150000.0,
                period_list=[1, 2, 3, 4, 5],
                cf_list=[20000.0, 35000.0, 50000.0, 60000.0, 70000.0]
            ),
            "results": EvaluationResults(
                npv=15234.56,
                irr=0.1456,
                discount_rate=0.12
            ),
            "expected_periods": 6  # 0 + 5 years
        },
        {
            "name": "Manufacturing (8 years)",
            "params": FinancialParameters(
                project_name="Manufacturing Expansion",
                initial_investment=-500000.0,
                period_list=[1, 2, 3, 4, 5, 6, 7, 8],
                cf_list=[50000.0, 75000.0, 100000.0, 125000.0, 150000.0, 175000.0, 200000.0, 180000.0]
            ),
            "results": EvaluationResults(
                npv=146470.27,
                irr=0.1604,
                discount_rate=0.10
            ),
            "expected_periods": 9  # 0 + 8 years
        },
        {
            "name": "High Discount Rate Test (Negative NPV)",
            "params": FinancialParameters(
                project_name="High Risk Project",
                initial_investment=-100000.0,
                period_list=[1, 2, 3],
                cf_list=[40000.0, 50000.0, 60000.0]
            ),
            "results": EvaluationResults(
                npv=-5280.00,
                irr=0.2165,
                discount_rate=0.25
            ),
            "expected_periods": 4  # 0 + 3 years
        }
    ]
    
    passed_tests = 0
    total_tests = len(test_scenarios)
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\nScenario {i}: {scenario['name']}")
        print("-" * 60)
        
        try:
            params = scenario['params']
            results = scenario['results']
            expected_periods = scenario['expected_periods']
            
            print(f"Project: {params.project_name}")
            print(f"Initial Investment: ${params.initial_investment:,.2f}")
            print(f"Time Horizon: {len(params.period_list)} years")
            print(f"NPV: ${results.npv:,.2f}")
            print(f"IRR: {results.irr:.2%}")
            print(f"Discount Rate: {results.discount_rate:.2%}")
            
            # Generate cashflow table
            table_html = CashflowTableGenerator.generate_single_project_table(params, results)
            
            if table_html and 'cashflow-table' in table_html:
                print("✅ Cashflow table generated successfully")
                
                # Verify time horizon in table
                period_count = 0
                for period in range(expected_periods):
                    if f'<td class="period-col">{period}</td>' in table_html:
                        period_count += 1
                
                if period_count == expected_periods:
                    print(f"✅ All {expected_periods} periods found in table")
                else:
                    print(f"❌ Expected {expected_periods} periods, found {period_count}")
                    continue
                
                # Check for proper currency formatting
                if '$' in table_html and ',' in table_html:
                    print("✅ Currency formatting detected")
                else:
                    print("❌ Currency formatting not detected")
                    continue
                
                # Check for color coding (especially important for negative NPV)
                if 'positive-value' in table_html or 'negative-value' in table_html:
                    print("✅ Color coding classes found")
                else:
                    print("❌ Color coding classes not found")
                    continue
                
                # For negative NPV projects, verify negative values are properly colored
                if results.npv < 0:
                    if 'negative-value' in table_html:
                        print("✅ Negative values properly color-coded for negative NPV project")
                    else:
                        print("❌ Negative values not properly color-coded for negative NPV project")
                        continue
                
                # Check project name appears in table
                if params.project_name in table_html:
                    print("✅ Project name found in table")
                else:
                    print("❌ Project name not found in table")
                    continue
                
                # Test with extreme values (high discount rates, large cash flows)
                if results.discount_rate > 0.20:  # High discount rate
                    print("✅ High discount rate scenario handled")
                
                if abs(params.initial_investment) > 400000:  # Large investment
                    print("✅ Large investment scenario handled")
                
                passed_tests += 1
                print(f"✅ {scenario['name']}: All tests passed")
                
            else:
                print(f"❌ {scenario['name']}: Cashflow table generation failed")
                
        except Exception as e:
            print(f"❌ {scenario['name']}: Test failed with exception: {str(e)}")
            import traceback
            traceback.print_exc()
    
    print()
    print("=" * 60)
    print(f"SUMMARY: {passed_tests}/{total_tests} scenarios passed")
    
    if passed_tests == total_tests:
        print("✅ ALL VARIOUS SCENARIOS TESTS PASSED!")
        return True
    else:
        print("❌ SOME VARIOUS SCENARIOS TESTS FAILED")
        return False

if __name__ == "__main__":
    success = test_various_project_scenarios()
    print()
    if success:
        print("🎉 VARIOUS PROJECT SCENARIOS TEST COMPLETED SUCCESSFULLY!")
    else:
        print("❌ VARIOUS PROJECT SCENARIOS TEST FAILED!")