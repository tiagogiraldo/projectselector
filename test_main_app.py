#!/usr/bin/env python3
"""
Test script to directly test the main application components.
"""

import os
import sys

# Set environment variables
os.environ['OTEL_SDK_DISABLED'] = 'true'
os.environ['CREWAI_TELEMETRY_OPT_OUT'] = 'true'
os.environ['DISCOUNT_RATE'] = '0.11'

def test_main_components():
    """Test the main application components."""
    
    print('🔍 Testing Main Application Components')
    print('=' * 50)
    
    try:
        # Test 1: Check Ollama connection
        print('1. Testing Ollama connection...')
        from main import check_ollama_connection
        if check_ollama_connection():
            print('   ✅ Ollama connection successful')
        else:
            print('   ❌ Ollama connection failed')
            return
        
        # Test 2: Test workflow creation
        print('2. Testing workflow creation...')
        from agents import InvestmentEvaluationWorkflow
        
        # Create workflow
        workflow = InvestmentEvaluationWorkflow(discount_rate=0.10)
        print("   ✅ Workflow created successfully")
        
        # Test 3: Test project evaluation
        print('3. Testing project evaluation...')
        description = '''Lethbridge Community College is considering purchasing new industrial photocopier equipment and has narrowed the choices down to two comparable Xerox and Canon machines. The Xerox machine can be acquired for $81,900 today and is expected to have a life of four years with savings of $31,000 in labour and materials each year. A $10,000 maintenance package is expected to be purchased at the beginning of year three, and the machine can be sold for $16,000 after the four years. The Canon machine retails for $74,800 and is forecasted to save $26,000 in labour and materials each year. A $4,000 maintenance procedure is needed at the beginning of both years three and four. The salvage value of the machine is estimated at $11,750. The cost of capital is 11%. Which machine should be purchased, and how much money will it save over the alternative?'''
        
        params, results, decision = workflow.execute_workflow(description)
        
        print(f'   ✅ Project: {params.project_name}')
        print(f'   ✅ NPV: ${results.npv:,.2f}')
        print(f'   ✅ IRR: {results.irr:.1%}')
        print(f'   ✅ Recommendation: {decision.recommendation}')
        
        # Test 4: Test Gradio interface creation
        print('4. Testing Gradio interface creation...')
        from gradio_interface import create_interface
        interface = create_interface()
        print('   ✅ Gradio interface created successfully')
        
        print()
        print('🎉 All tests passed! The application should work correctly.')
        
    except Exception as e:
        print(f'❌ Error in testing: {e}')
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_main_components()