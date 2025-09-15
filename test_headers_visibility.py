#!/usr/bin/env python3
"""
Test headers and titles visibility in cashflow tables.
"""

from models import FinancialParameters, EvaluationResults, InvestmentDecision
from cashflow_tables import CashflowTableGenerator
from comparison import ComparisonResult

def test_single_project_headers():
    """Test header and title visibility in single project tables."""
    
    print("SINGLE PROJECT HEADERS VISIBILITY TEST")
    print("=" * 50)
    
    financial_params = FinancialParameters(
        project_name="Header Visibility Test Project",
        initial_investment=-50000.0,
        period_list=[1, 2, 3],
        cf_list=[20000.0, 25000.0, 30000.0]
    )
    
    evaluation_results = EvaluationResults(
        npv=5000.0,
        irr=0.15,
        discount_rate=0.10
    )
    
    table_html = CashflowTableGenerator.generate_single_project_table(
        financial_params, evaluation_results
    )
    
    # Check for header and title CSS
    header_checks = [
        ("Table header color", ".cashflow-table th" in table_html and "color: #495057 !important" in table_html),
        ("Table header background", "background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%) !important" in table_html),
        ("Project title color", ".project-title" in table_html and "color: #495057 !important" in table_html),
        ("Project title background", "background: linear-gradient(135deg, #e3f2fd 0%, #f3e5f5 100%) !important" in table_html),
        ("Header font weight", "font-weight: 600 !important" in table_html),
        ("Title font weight", "font-weight: 700 !important" in table_html),
        ("Header text alignment", "text-align: center !important" in table_html),
        ("Header border", "border: 1px solid #dee2e6 !important" in table_html)
    ]
    
    passed = 0
    for check_name, result in header_checks:
        status = "✅" if result else "❌"
        print(f"{status} {check_name}")
        if result:
            passed += 1
    
    print(f"\nHeader CSS Checks: {passed}/{len(header_checks)} passed")
    
    # Check for actual HTML elements
    html_checks = [
        ("Project title element", '<div class="project-title">' in table_html),
        ("Table header row", '<thead><tr>' in table_html),
        ("Period header", '<th>Period</th>' in table_html),
        ("Cash Flow header", '<th>Cash Flow</th>' in table_html),
        ("Present Value header", '<th>Present Value</th>' in table_html),
        ("Cumulative headers", '<th>Cumulative' in table_html),
        ("Project name in title", financial_params.project_name in table_html)
    ]
    
    html_passed = 0
    for check_name, result in html_checks:
        status = "✅" if result else "❌"
        print(f"{status} {check_name}")
        if result:
            html_passed += 1
    
    print(f"HTML Structure Checks: {html_passed}/{len(html_checks)} passed")
    
    total_checks = len(header_checks) + len(html_checks)
    total_passed = passed + html_passed
    
    return total_passed == total_checks

def test_comparison_headers():
    """Test header and title visibility in comparison tables."""
    
    print("\nCOMPARISON HEADERS VISIBILITY TEST")
    print("=" * 50)
    
    # Create comparison data
    project1_params = FinancialParameters(
        project_name="Project Alpha",
        initial_investment=-40000.0,
        period_list=[1, 2],
        cf_list=[25000.0, 30000.0]
    )
    
    project1_results = EvaluationResults(npv=8000.0, irr=0.20, discount_rate=0.10)
    project1_decision = InvestmentDecision(
        recommendation="APPROVE", reasoning="Good NPV", npv_status="Positive", 
        irr_status="Above hurdle", npv_value=8000.0, irr_value=0.20
    )
    
    project2_params = FinancialParameters(
        project_name="Project Beta",
        initial_investment=-35000.0,
        period_list=[1, 2],
        cf_list=[20000.0, 25000.0]
    )
    
    project2_results = EvaluationResults(npv=5000.0, irr=0.18, discount_rate=0.10)
    project2_decision = InvestmentDecision(
        recommendation="APPROVE", reasoning="Good NPV", npv_status="Positive", 
        irr_status="Above hurdle", npv_value=5000.0, irr_value=0.18
    )
    
    comparison_result = ComparisonResult(
        alternatives=[(project1_params, project1_results, project1_decision),
                     (project2_params, project2_results, project2_decision)],
        recommended_alternative=0,
        comparison_summary="Alpha is better"
    )
    
    table_html = CashflowTableGenerator.generate_comparison_tables(comparison_result)
    
    # Check for comparison-specific CSS
    comparison_checks = [
        ("Comparison title color", ".comparison-title" in table_html and "color: #495057 !important" in table_html),
        ("Comparison title background", "background: linear-gradient(135deg, #e8f5e8 0%, #f0f8ff 100%) !important" in table_html),
        ("Alternative title color", ".alternative-title" in table_html and "color: #495057 !important" in table_html),
        ("Alternative title font weight", "font-weight: 700 !important" in table_html),
        ("Table headers in comparison", ".cashflow-table th" in table_html),
        ("Header visibility CSS", "color: #495057 !important" in table_html)
    ]
    
    passed = 0
    for check_name, result in comparison_checks:
        status = "✅" if result else "❌"
        print(f"{status} {check_name}")
        if result:
            passed += 1
    
    print(f"\nComparison CSS Checks: {passed}/{len(comparison_checks)} passed")
    
    # Check for actual HTML elements
    html_checks = [
        ("Main comparison title", "Investment Alternatives Comparison" in table_html),
        ("Alternative sections", '<div class="alternative-section' in table_html),
        ("Alternative titles", '<h4 class="alternative-title">' in table_html),
        ("Project names in titles", "Project Alpha" in table_html and "Project Beta" in table_html),
        ("Table headers in each alternative", table_html.count('<th>Period</th>') >= 2),
        ("Recommended badge", "RECOMMENDED" in table_html)
    ]
    
    html_passed = 0
    for check_name, result in html_checks:
        status = "✅" if result else "❌"
        print(f"{status} {check_name}")
        if result:
            html_passed += 1
    
    print(f"HTML Structure Checks: {html_passed}/{len(html_checks)} passed")
    
    total_checks = len(comparison_checks) + len(html_checks)
    total_passed = passed + html_passed
    
    return total_passed == total_checks

def main():
    """Run all header visibility tests."""
    
    print("CASHFLOW TABLES HEADERS VISIBILITY TESTS")
    print("=" * 60)
    
    single_passed = test_single_project_headers()
    comparison_passed = test_comparison_headers()
    
    print("\n" + "=" * 60)
    print("HEADERS VISIBILITY TEST RESULTS")
    print("=" * 60)
    
    results = [
        ("Single Project Headers", single_passed),
        ("Comparison Headers", comparison_passed)
    ]
    
    passed_count = 0
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"  {test_name}: {status}")
        if result:
            passed_count += 1
    
    print()
    if passed_count == len(results):
        print("🎉 ALL HEADERS VISIBILITY TESTS PASSED!")
        print("Headers and titles should now be clearly visible!")
        return True
    else:
        print("❌ SOME HEADERS VISIBILITY TESTS FAILED")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)