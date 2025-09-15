#!/usr/bin/env python3
"""
Complete visibility test for all elements in cashflow tables.
"""

from models import FinancialParameters, EvaluationResults, InvestmentDecision
from cashflow_tables import CashflowTableGenerator
from comparison import ComparisonResult

def test_complete_visibility():
    """Test complete visibility of all table elements."""
    
    print("COMPLETE CASHFLOW TABLE VISIBILITY TEST")
    print("=" * 60)
    
    # Test single project table
    print("\n1. SINGLE PROJECT TABLE")
    print("-" * 30)
    
    financial_params = FinancialParameters(
        project_name="Complete Visibility Test Project",
        initial_investment=-100000.0,  # Negative (should be red)
        period_list=[1, 2, 3, 4],
        cf_list=[30000.0, -10000.0, 40000.0, 50000.0]  # Mixed values
    )
    
    evaluation_results = EvaluationResults(
        npv=5000.0,  # Positive
        irr=0.12,
        discount_rate=0.10
    )
    
    single_html = CashflowTableGenerator.generate_single_project_table(
        financial_params, evaluation_results
    )
    
    # Comprehensive checks for single project
    single_checks = [
        # Headers and titles
        ("Project title visible", "color: #495057 !important" in single_html and "Complete Visibility Test Project" in single_html),
        ("Table headers visible", ".cashflow-table th" in single_html and "color: #495057 !important" in single_html),
        ("Header background", "background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%) !important" in single_html),
        
        # Data cells
        ("Negative values (red)", "color: #dc3545 !important" in single_html and 'class="negative-value"' in single_html),
        ("Positive values (green)", "color: #28a745 !important" in single_html and 'class="positive-value"' in single_html),
        ("Period column visible", "color: #495057 !important" in single_html and 'class="period-col"' in single_html),
        
        # Background colors
        ("Negative backgrounds", "background-color: #fff5f5 !important" in single_html),
        ("Positive backgrounds", "background-color: #f0fff4 !important" in single_html),
        ("Period backgrounds", "background-color: #f1f3f4 !important" in single_html),
        
        # Structure
        ("All column headers", all(header in single_html for header in ["Period", "Cash Flow", "Present Value", "Cumulative"])),
        ("Currency formatting", "$" in single_html and "," in single_html),
        ("Mixed positive/negative values", "$-100,000.00" in single_html and "$30,000.00" in single_html)
    ]
    
    single_passed = 0
    for check_name, result in single_checks:
        status = "✅" if result else "❌"
        print(f"{status} {check_name}")
        if result:
            single_passed += 1
    
    print(f"\nSingle Project: {single_passed}/{len(single_checks)} checks passed")
    
    # Test comparison table
    print("\n2. COMPARISON TABLES")
    print("-" * 30)
    
    # Create comparison data
    project1_params = FinancialParameters(
        project_name="Profitable Option",
        initial_investment=-50000.0,
        period_list=[1, 2, 3],
        cf_list=[25000.0, 30000.0, 35000.0]
    )
    
    project1_results = EvaluationResults(npv=15000.0, irr=0.25, discount_rate=0.10)
    project1_decision = InvestmentDecision(
        recommendation="APPROVE", reasoning="High NPV", npv_status="Positive", 
        irr_status="Above hurdle", npv_value=15000.0, irr_value=0.25
    )
    
    project2_params = FinancialParameters(
        project_name="Marginal Option",
        initial_investment=-60000.0,
        period_list=[1, 2, 3],
        cf_list=[20000.0, 25000.0, 30000.0]
    )
    
    project2_results = EvaluationResults(npv=-2000.0, irr=0.08, discount_rate=0.10)
    project2_decision = InvestmentDecision(
        recommendation="REJECT", reasoning="Negative NPV", npv_status="Negative", 
        irr_status="Below hurdle", npv_value=-2000.0, irr_value=0.08
    )
    
    comparison_result = ComparisonResult(
        alternatives=[(project1_params, project1_results, project1_decision),
                     (project2_params, project2_results, project2_decision)],
        recommended_alternative=0,
        comparison_summary="Profitable Option is recommended"
    )
    
    comparison_html = CashflowTableGenerator.generate_comparison_tables(comparison_result)
    
    # Comprehensive checks for comparison
    comparison_checks = [
        # Titles and headers
        ("Main comparison title visible", "color: #495057 !important" in comparison_html and "Investment Alternatives Comparison" in comparison_html),
        ("Alternative titles visible", "color: #495057 !important" in comparison_html and "Profitable Option" in comparison_html),
        ("Table headers in comparison", ".cashflow-table th" in comparison_html and "color: #495057 !important" in comparison_html),
        
        # Structure
        ("Multiple alternatives", comparison_html.count('<div class="alternative-section') == 2),
        ("Recommended badge", "RECOMMENDED" in comparison_html),
        ("Both project names", "Profitable Option" in comparison_html and "Marginal Option" in comparison_html),
        
        # Data visibility
        ("Negative values in comparison", "color: #dc3545 !important" in comparison_html),
        ("Positive values in comparison", "color: #28a745 !important" in comparison_html),
        ("Background colors in comparison", "background-color: #fff5f5 !important" in comparison_html),
        
        # Multiple tables
        ("Multiple table headers", comparison_html.count("<th>Period</th>") >= 2),
        ("Multiple cashflow tables", comparison_html.count("cashflow-table") >= 2)
    ]
    
    comparison_passed = 0
    for check_name, result in comparison_checks:
        status = "✅" if result else "❌"
        print(f"{status} {check_name}")
        if result:
            comparison_passed += 1
    
    print(f"\nComparison Tables: {comparison_passed}/{len(comparison_checks)} checks passed")
    
    # Save HTML files for manual inspection
    with open('test_complete_single.html', 'w') as f:
        f.write(single_html)
    
    with open('test_complete_comparison.html', 'w') as f:
        f.write(comparison_html)
    
    print(f"\n✅ HTML files saved for manual inspection:")
    print(f"  - test_complete_single.html")
    print(f"  - test_complete_comparison.html")
    
    # Overall results
    total_checks = len(single_checks) + len(comparison_checks)
    total_passed = single_passed + comparison_passed
    
    print(f"\n" + "=" * 60)
    print(f"OVERALL RESULTS: {total_passed}/{total_checks} checks passed")
    
    if total_passed == total_checks:
        print("🎉 COMPLETE VISIBILITY TEST PASSED!")
        print("All headers, titles, and data should be clearly visible!")
        return True
    else:
        print("❌ SOME VISIBILITY ISSUES REMAIN")
        return False

if __name__ == "__main__":
    success = test_complete_visibility()
    exit(0 if success else 1)