#!/usr/bin/env python3
"""
Simple test for cashflow table formatting without workflow execution.
"""

from models import FinancialParameters, EvaluationResults
from cashflow_tables import CashflowTableGenerator

def test_simple_table_generation():
    """Test basic table generation with known data."""
    
    print("SIMPLE CASHFLOW TABLE GENERATION TEST")
    print("=" * 50)
    
    # Create test data
    financial_params = FinancialParameters(
        project_name="Solar Panel Project",
        initial_investment=-50000.0,
        period_list=[1, 2, 3, 4],
        cf_list=[15000.0, 18000.0, 20000.0, 22000.0]
    )
    
    evaluation_results = EvaluationResults(
        npv=8564.99,
        irr=0.1719,
        discount_rate=0.10
    )
    
    print(f"Project: {financial_params.project_name}")
    print(f"Initial Investment: ${financial_params.initial_investment:,.2f}")
    print(f"Cash Flows: {financial_params.cf_list}")
    print(f"NPV: ${evaluation_results.npv:,.2f}")
    print(f"IRR: {evaluation_results.irr:.2%}")
    print()
    
    # Generate cashflow table
    try:
        table_html = CashflowTableGenerator.generate_single_project_table(
            financial_params, evaluation_results
        )
        
        print("✅ Table generation successful")
        print(f"HTML length: {len(table_html)} characters")
        
        # Check for key elements
        required_elements = [
            'cashflow-table',
            'Period',
            'Cash Flow',
            'Present Value',
            'Cumulative Cash Flow',
            'Cumulative Present Value',
            'Solar Panel Project'
        ]
        
        missing_elements = []
        for element in required_elements:
            if element not in table_html:
                missing_elements.append(element)
        
        if missing_elements:
            print(f"❌ Missing elements: {missing_elements}")
            return False
        else:
            print("✅ All required elements found")
        
        # Check for currency formatting
        if '$' in table_html and ',' in table_html:
            print("✅ Currency formatting detected")
        else:
            print("❌ Currency formatting not detected")
            return False
        
        # Check for color coding
        if 'positive-value' in table_html or 'negative-value' in table_html:
            print("✅ Color coding classes found")
        else:
            print("❌ Color coding classes not found")
            return False
        
        # Save HTML for manual inspection
        with open('test_table_output.html', 'w') as f:
            f.write(table_html)
        print("✅ HTML saved to test_table_output.html for manual inspection")
        
        return True
        
    except Exception as e:
        print(f"❌ Table generation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_simple_table_generation()
    print()
    if success:
        print("🎉 SIMPLE TABLE GENERATION TEST PASSED!")
    else:
        print("❌ SIMPLE TABLE GENERATION TEST FAILED!")