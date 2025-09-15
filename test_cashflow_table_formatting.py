#!/usr/bin/env python3
"""
Test cashflow table formatting for comparison scenarios.
"""

from models import FinancialParameters, EvaluationResults, InvestmentDecision
from comparison import ComparisonResult
from cashflow_tables import CashflowTableGenerator

def test_comparison_table_formatting():
    """Test comparison table generation with mock data."""
    
    print("COMPARISON CASHFLOW TABLE FORMATTING TEST")
    print("=" * 50)
    
    # Create mock data for two alternatives
    xerox_params = FinancialParameters(
        project_name="Xerox Machine",
        initial_investment=-25000.0,
        period_list=[1, 2, 3, 4],
        cf_list=[8000.0, 8000.0, 8000.0, 8000.0]
    )
    
    xerox_results = EvaluationResults(
        npv=358.92,
        irr=0.1066,
        discount_rate=0.10
    )
    
    xerox_decision = InvestmentDecision(
        recommendation="APPROVE",
        npv_status="NPV is positive ($358.92), indicating the project creates value.",
        irr_status="IRR (10.7%) exceeds the hurdle rate (10.0%).",
        reasoning="Project meets investment criteria with positive NPV and IRR above hurdle rate.",
        npv_value=358.92,
        irr_value=0.1066
    )
    
    canon_params = FinancialParameters(
        project_name="Canon Machine",
        initial_investment=-30000.0,
        period_list=[1, 2, 3, 4],
        cf_list=[9500.0, 9500.0, 9500.0, 9500.0]
    )
    
    canon_results = EvaluationResults(
        npv=1084.85,
        irr=0.1158,
        discount_rate=0.10
    )
    
    canon_decision = InvestmentDecision(
        recommendation="APPROVE",
        npv_status="NPV is positive ($1,084.85), indicating the project creates value.",
        irr_status="IRR (11.6%) exceeds the hurdle rate (10.0%).",
        reasoning="Project meets investment criteria with positive NPV and IRR above hurdle rate.",
        npv_value=1084.85,
        irr_value=0.1158
    )
    
    # Create comparison result
    alternatives = [
        (xerox_params, xerox_results, xerox_decision),
        (canon_params, canon_results, canon_decision)
    ]
    
    comparison_result = ComparisonResult(
        alternatives=alternatives,
        recommended_alternative=1,  # Canon has higher NPV
        comparison_summary="Canon Machine is recommended with the highest NPV of $1,084.85 and IRR of 11.6%. This provides $725.93 more value than Xerox Machine."
    )
    
    print(f"Number of alternatives: {len(comparison_result.alternatives)}")
    print(f"Recommended alternative: {comparison_result.recommended_alternative}")
    print()
    
    for i, (params, results, decision) in enumerate(comparison_result.alternatives):
        print(f"Alternative {i}: {params.project_name}")
        print(f"  Investment: ${params.initial_investment:,.2f}")
        print(f"  NPV: ${results.npv:,.2f}")
        print(f"  IRR: {results.irr:.2%}")
        print(f"  Recommendation: {decision.recommendation}")
    
    print()
    
    # Generate comparison tables
    try:
        tables_html = CashflowTableGenerator.generate_comparison_tables(comparison_result)
        
        print("✅ Comparison tables generation successful")
        print(f"HTML length: {len(tables_html)} characters")
        
        # Save HTML for manual inspection first
        with open('test_comparison_output.html', 'w') as f:
            f.write(tables_html)
        print("✅ HTML saved to test_comparison_output.html for manual inspection")
        
        # Check for key elements
        required_elements = [
            'comparison-container',
            'Investment Alternatives Comparison',
            'alternative-section',
            'cashflow-table',
            'RECOMMENDED',
            'Xerox Machine',
            'Canon Machine'
        ]
        
        missing_elements = []
        for element in required_elements:
            if element not in tables_html:
                missing_elements.append(element)
        
        if missing_elements:
            print(f"❌ Missing elements: {missing_elements}")
            return False
        else:
            print("✅ All required elements found")
        
        # Check for correct number of alternative sections (count only div elements, not CSS)
        import re
        alternative_divs = re.findall(r'<div class="[^"]*alternative-section[^"]*"', tables_html)
        alternative_count = len(alternative_divs)
        expected_count = len(comparison_result.alternatives)
        
        if alternative_count == expected_count:
            print(f"✅ Found {alternative_count} alternative div sections (expected {expected_count})")
        else:
            print(f"❌ Found {alternative_count} alternative div sections, expected {expected_count}")
            print(f"Debug: Found divs: {alternative_divs}")
            return False
        
        # Check for currency formatting
        if '$' in tables_html and ',' in tables_html:
            print("✅ Currency formatting detected")
        else:
            print("❌ Currency formatting not detected")
            return False
        
        # Check for color coding
        if 'positive-value' in tables_html or 'negative-value' in tables_html:
            print("✅ Color coding classes found")
        else:
            print("❌ Color coding classes not found")
            return False
        
        # Check for recommended badge
        if 'RECOMMENDED' in tables_html:
            print("✅ Recommended badge found")
        else:
            print("❌ Recommended badge not found")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Comparison tables generation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_comparison_table_formatting()
    print()
    if success:
        print("🎉 COMPARISON TABLE FORMATTING TEST PASSED!")
    else:
        print("❌ COMPARISON TABLE FORMATTING TEST FAILED!")