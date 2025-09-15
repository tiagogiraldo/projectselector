#!/usr/bin/env python3
"""
Test script to simulate what the Gradio interface does.
"""

import os
import sys

# Set environment variables
os.environ['OTEL_SDK_DISABLED'] = 'true'
os.environ['CREWAI_TELEMETRY_OPT_OUT'] = 'true'
os.environ['DISCOUNT_RATE'] = '0.11'

def test_gradio_simulation():
    """Test the same workflow that Gradio interface uses."""
    
    # Your photocopier project
    description = '''Lethbridge Community College is considering purchasing new industrial photocopier equipment and has narrowed the choices down to two comparable Xerox and Canon machines. The Xerox machine can be acquired for $81,900 today and is expected to have a life of four years with savings of $31,000 in labour and materials each year. A $10,000 maintenance package is expected to be purchased at the beginning of year three, and the machine can be sold for $16,000 after the four years. The Canon machine retails for $74,800 and is forecasted to save $26,000 in labour and materials each year. A $4,000 maintenance procedure is needed at the beginning of both years three and four. The salvage value of the machine is estimated at $11,750. The cost of capital is 11%. Which machine should be purchased, and how much money will it save over the alternative?'''
    
    rate = 11.0  # 11% as entered in Gradio
    
    print('🔍 Testing Gradio Interface Simulation')
    print('=' * 50)
    print(f'Description length: {len(description)} characters')
    print(f'Discount rate: {rate}%')
    print()
    
    try:
        # Import the workflow (same as Gradio does)
        from agents import InvestmentEvaluationWorkflow
        
        # Convert percentage to decimal for workflow (same as Gradio does)
        discount_rate_decimal = rate / 100.0
        print(f'Discount rate decimal: {discount_rate_decimal}')
        
        # Create and execute workflow (same as Gradio does)
        workflow = InvestmentEvaluationWorkflow(discount_rate=discount_rate_decimal)
        financial_params, evaluation_results, investment_decision = workflow.execute_workflow(description)
        
        print('📊 Results:')
        print(f'  Project: {financial_params.project_name}')
        print(f'  Investment: ${financial_params.initial_investment:,.2f}')
        print(f'  Cash Flows: {financial_params.cf_list}')
        print(f'  NPV: ${evaluation_results.npv:,.2f}')
        print(f'  IRR: {evaluation_results.irr:.1%}')
        print(f'  Discount Rate: {evaluation_results.discount_rate:.1%}')
        print(f'  Recommendation: {investment_decision.recommendation}')
        print()
        print('✅ Gradio simulation successful!')
        
    except Exception as e:
        print(f'❌ Error in Gradio simulation: {e}')
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_gradio_simulation()