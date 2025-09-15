#!/usr/bin/env python3
"""
Debug test to check color visibility in cashflow tables.
"""

from models import FinancialParameters, EvaluationResults
from cashflow_tables import CashflowTableGenerator

def debug_color_visibility():
    """Test color visibility in generated tables."""
    
    print("COLOR VISIBILITY DEBUG TEST")
    print("=" * 50)
    
    # Create test data with both positive and negative values
    financial_params = FinancialParameters(
        project_name="Color Test Project",
        initial_investment=-50000.0,  # Negative (should be red)
        period_list=[1, 2, 3],
        cf_list=[15000.0, 20000.0, 25000.0]  # Positive (should be green)
    )
    
    evaluation_results = EvaluationResults(
        npv=5000.0,  # Positive
        irr=0.15,
        discount_rate=0.10
    )
    
    # Generate table
    table_html = CashflowTableGenerator.generate_single_project_table(
        financial_params, evaluation_results
    )
    
    print("Checking for color classes in HTML...")
    
    # Check for color classes
    negative_count = table_html.count('negative-value')
    positive_count = table_html.count('positive-value')
    
    print(f"Found {negative_count} negative-value classes")
    print(f"Found {positive_count} positive-value classes")
    
    # Check for CSS color definitions
    if '#dc3545' in table_html:
        print("✅ Red color (#dc3545) found in CSS")
    else:
        print("❌ Red color (#dc3545) NOT found in CSS")
    
    if '#28a745' in table_html:
        print("✅ Green color (#28a745) found in CSS")
    else:
        print("❌ Green color (#28a745) NOT found in CSS")
    
    # Check for !important declarations
    if '!important' in table_html:
        print("✅ !important declarations found")
    else:
        print("❌ !important declarations NOT found")
    
    # Save HTML for inspection
    with open('debug_color_test.html', 'w') as f:
        f.write(table_html)
    
    print("\n✅ HTML saved to debug_color_test.html for manual inspection")
    
    # Extract a sample of the HTML around color classes
    print("\nSample HTML with color classes:")
    lines = table_html.split('\n')
    for i, line in enumerate(lines):
        if 'negative-value' in line or 'positive-value' in line:
            print(f"Line {i}: {line.strip()}")
            if i < len(lines) - 1:
                print(f"Line {i+1}: {lines[i+1].strip()}")
            break

if __name__ == "__main__":
    debug_color_visibility()