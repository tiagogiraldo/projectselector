#!/usr/bin/env python3
"""
Test color visibility in cashflow tables after the CSS enhancement.
"""

from models import FinancialParameters, EvaluationResults, InvestmentDecision
from cashflow_tables import CashflowTableGenerator
from comparison import ComparisonResult

def test_single_project_colors():
    """Test color visibility in single project tables."""
    
    print("SINGLE PROJECT COLOR VISIBILITY TEST")
    print("=" * 50)
    
    # Create test data with mixed positive/negative values
    financial_params = FinancialParameters(
        project_name="Color Test Project",
        initial_investment=-100000.0,  # Negative (red)
        period_list=[1, 2, 3, 4],
        cf_list=[20000.0, 30000.0, 40000.0, 50000.0]  # Positive (green)
    )
    
    evaluation_results = EvaluationResults(
        npv=-5000.0,  # Negative NPV
        irr=0.08,
        discount_rate=0.10
    )
    
    table_html = CashflowTableGenerator.generate_single_project_table(
        financial_params, evaluation_results
    )
    
    # Check for enhanced CSS
    checks = [
        ("!important declarations", "!important" in table_html),
        ("Enhanced negative color CSS", ".cashflow-table .negative-value" in table_html),
        ("Enhanced positive color CSS", ".cashflow-table .positive-value" in table_html),
        ("TD-specific negative CSS", "td.negative-value" in table_html),
        ("TD-specific positive CSS", "td.positive-value" in table_html),
        ("Red color definition", "#dc3545" in table_html),
        ("Green color definition", "#28a745" in table_html),
        ("High contrast support", "@media (prefers-contrast: high)" in table_html)
    ]
    
    passed = 0
    for check_name, result in checks:
        status = "✅" if result else "❌"
        print(f"{status} {check_name}")
        if result:
            passed += 1
    
    print(f"\nSingle Project: {passed}/{len(checks)} checks passed")
    
    # Save for manual inspection
    with open('test_single_color_output.html', 'w') as f:
        f.write(table_html)
    print("✅ HTML saved to test_single_color_output.html")
    
    return passed == len(checks)

def test_comparison_colors():
    """Test color visibility in comparison tables."""
    
    print("\nCOMPARISON TABLES COLOR VISIBILITY TEST")
    print("=" * 50)
    
    # Create comparison data with different NPV outcomes
    project1_params = FinancialParameters(
        project_name="Profitable Project",
        initial_investment=-50000.0,
        period_list=[1, 2, 3],
        cf_list=[25000.0, 30000.0, 35000.0]
    )
    
    project1_results = EvaluationResults(
        npv=15000.0,  # Positive NPV
        irr=0.25,
        discount_rate=0.10
    )
    
    project1_decision = InvestmentDecision(
        recommendation="APPROVE",
        reasoning="Positive NPV",
        npv_status="Positive",
        irr_status="Above hurdle",
        npv_value=15000.0,
        irr_value=0.25
    )
    
    project2_params = FinancialParameters(
        project_name="Loss-Making Project",
        initial_investment=-80000.0,
        period_list=[1, 2, 3],
        cf_list=[20000.0, 25000.0, 30000.0]
    )
    
    project2_results = EvaluationResults(
        npv=-10000.0,  # Negative NPV
        irr=0.05,
        discount_rate=0.10
    )
    
    project2_decision = InvestmentDecision(
        recommendation="REJECT",
        reasoning="Negative NPV",
        npv_status="Negative",
        irr_status="Below hurdle",
        npv_value=-10000.0,
        irr_value=0.05
    )
    
    comparison_result = ComparisonResult(
        alternatives=[
            (project1_params, project1_results, project1_decision),
            (project2_params, project2_results, project2_decision)
        ],
        recommended_alternative=0,
        comparison_summary="Project 1 is recommended"
    )
    
    table_html = CashflowTableGenerator.generate_comparison_tables(comparison_result)
    
    # Check for enhanced CSS in comparison tables
    checks = [
        ("!important declarations", "!important" in table_html),
        ("Enhanced negative color CSS", ".cashflow-table .negative-value" in table_html),
        ("Enhanced positive color CSS", ".cashflow-table .positive-value" in table_html),
        ("TD-specific negative CSS", "td.negative-value" in table_html),
        ("TD-specific positive CSS", "td.positive-value" in table_html),
        ("Red color definition", "#dc3545" in table_html),
        ("Green color definition", "#28a745" in table_html),
        ("Multiple alternative sections", table_html.count('<div class="alternative-section') == 2)
    ]
    
    passed = 0
    for check_name, result in checks:
        status = "✅" if result else "❌"
        print(f"{status} {check_name}")
        if result:
            passed += 1
    
    print(f"\nComparison Tables: {passed}/{len(checks)} checks passed")
    
    # Save for manual inspection
    with open('test_comparison_color_output.html', 'w') as f:
        f.write(table_html)
    print("✅ HTML saved to test_comparison_color_output.html")
    
    return passed == len(checks)

def main():
    """Run all color visibility tests."""
    
    print("CASHFLOW TABLES COLOR VISIBILITY TESTS")
    print("=" * 60)
    
    single_passed = test_single_project_colors()
    comparison_passed = test_comparison_colors()
    
    print("\n" + "=" * 60)
    print("COLOR VISIBILITY TEST RESULTS")
    print("=" * 60)
    
    results = [
        ("Single Project Colors", single_passed),
        ("Comparison Tables Colors", comparison_passed)
    ]
    
    passed_count = 0
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"  {test_name}: {status}")
        if result:
            passed_count += 1
    
    print()
    if passed_count == len(results):
        print("🎉 ALL COLOR VISIBILITY TESTS PASSED!")
        print("Colors should now be visible in the Gradio interface!")
        return True
    else:
        print("❌ SOME COLOR VISIBILITY TESTS FAILED")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)