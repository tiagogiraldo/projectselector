#!/usr/bin/env python3
"""
Test background colors and text visibility in cashflow tables.
"""

from models import FinancialParameters, EvaluationResults
from cashflow_tables import CashflowTableGenerator

def test_background_colors():
    """Test that background colors are applied to ensure text visibility."""
    
    print("BACKGROUND COLORS AND TEXT VISIBILITY TEST")
    print("=" * 60)
    
    # Create test data with mixed values
    financial_params = FinancialParameters(
        project_name="Background Color Test",
        initial_investment=-75000.0,  # Negative
        period_list=[1, 2, 3],
        cf_list=[30000.0, -5000.0, 40000.0]  # Mixed positive/negative
    )
    
    evaluation_results = EvaluationResults(
        npv=2500.0,  # Positive
        irr=0.12,
        discount_rate=0.10
    )
    
    table_html = CashflowTableGenerator.generate_single_project_table(
        financial_params, evaluation_results
    )
    
    # Check for background color definitions
    background_checks = [
        ("White background for all cells", "background-color: white !important" in table_html),
        ("Light red background for negative values", "background-color: #fff5f5 !important" in table_html),
        ("Light green background for positive values", "background-color: #f0fff4 !important" in table_html),
        ("Period column background", "background-color: #f1f3f4 !important" in table_html),
        ("Transparent background override", "background-color: transparent !important" in table_html),
        ("Text shadow removal", "text-shadow: none !important" in table_html),
        ("Default text color", "color: #212529 !important" in table_html),
        ("Period column text color", "color: #495057 !important" in table_html)
    ]
    
    passed = 0
    for check_name, result in background_checks:
        status = "✅" if result else "❌"
        print(f"{status} {check_name}")
        if result:
            passed += 1
    
    print(f"\nBackground Color Checks: {passed}/{len(background_checks)} passed")
    
    # Check for proper class application in HTML
    html_checks = [
        ("Negative value cells", 'class="negative-value"' in table_html),
        ("Positive value cells", 'class="positive-value"' in table_html),
        ("Period column cells", 'class="period-col"' in table_html),
        ("Currency formatting", "$" in table_html and "," in table_html)
    ]
    
    html_passed = 0
    for check_name, result in html_checks:
        status = "✅" if result else "❌"
        print(f"{status} {check_name}")
        if result:
            html_passed += 1
    
    print(f"HTML Structure Checks: {html_passed}/{len(html_checks)} passed")
    
    # Save for manual inspection
    with open('test_background_colors.html', 'w') as f:
        f.write(table_html)
    print("\n✅ HTML saved to test_background_colors.html for manual inspection")
    
    # Extract sample table rows for verification
    print("\nSample table cells with classes:")
    lines = table_html.split('\n')
    for i, line in enumerate(lines):
        if '<td class=' in line and ('negative-value' in line or 'positive-value' in line):
            print(f"  {line.strip()}")
    
    total_checks = len(background_checks) + len(html_checks)
    total_passed = passed + html_passed
    
    print(f"\nOverall: {total_passed}/{total_checks} checks passed")
    
    return total_passed == total_checks

if __name__ == "__main__":
    success = test_background_colors()
    print()
    if success:
        print("🎉 BACKGROUND COLORS TEST PASSED!")
        print("Text should now be visible with proper background colors!")
    else:
        print("❌ BACKGROUND COLORS TEST FAILED!")
    
    exit(0 if success else 1)