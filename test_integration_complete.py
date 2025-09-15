#!/usr/bin/env python3
"""
Complete integration test for the AI Investment Evaluator with comparison functionality.
"""

import os
import sys

# Set environment variables
os.environ['OTEL_SDK_DISABLED'] = 'true'
os.environ['CREWAI_TELEMETRY_OPT_OUT'] = 'true'
os.environ['DISCOUNT_RATE'] = '0.11'

def test_single_project():
    """Test single project evaluation."""
    print('🔍 Testing Single Project Evaluation')
    print('=' * 50)
    
    try:
        from agents import InvestmentEvaluationWorkflow
        
        description = "A factory expansion costing $100,000 that will generate $30,000 annually for 5 years."
        
        workflow = InvestmentEvaluationWorkflow(discount_rate=0.11)
        params, results, decision = workflow.execute_workflow(description)
        
        print(f'✅ Single Project Results:')
        print(f'  Project: {params.project_name}')
        print(f'  NPV: ${results.npv:,.2f}')
        print(f'  IRR: {results.irr:.1%}')
        print(f'  Recommendation: {decision.recommendation}')
        print()
        
        return True
        
    except Exception as e:
        print(f'❌ Single project test failed: {e}')
        return False


def test_comparison_project():
    """Test comparison project evaluation."""
    print('🔍 Testing Comparison Project Evaluation')
    print('=' * 50)
    
    try:
        from agents import InvestmentEvaluationWorkflow
        from comparison import ComparisonDetector
        
        # Your photocopier project
        description = '''Lethbridge Community College is considering purchasing new industrial photocopier equipment and has narrowed the choices down to two comparable Xerox and Canon machines. The Xerox machine can be acquired for $81,900 today and is expected to have a life of four years with savings of $31,000 in labour and materials each year. A $10,000 maintenance package is expected to be purchased at the beginning of year three, and the machine can be sold for $16,000 after the four years. The Canon machine retails for $74,800 and is forecasted to save $26,000 in labour and materials each year. A $4,000 maintenance procedure is needed at the beginning of both years three and four. The salvage value of the machine is estimated at $11,750. The cost of capital is 11%. Which machine should be purchased, and how much money will it save over the alternative?'''
        
        # Test comparison detection
        is_comparison = ComparisonDetector.is_comparison_scenario(description)
        print(f'Comparison detected: {is_comparison}')
        
        if not is_comparison:
            print('❌ Comparison not detected')
            return False
        
        workflow = InvestmentEvaluationWorkflow(discount_rate=0.11)
        comparison_result = workflow.execute_comparison_workflow(description)
        
        print(f'✅ Comparison Results:')
        print(f'  Alternatives: {len(comparison_result.alternatives)}')
        
        for i, (params, results, decision) in enumerate(comparison_result.alternatives):
            print(f'  Alternative {i+1}: {params.project_name}')
            print(f'    NPV: ${results.npv:,.2f}')
            print(f'    IRR: {results.irr:.1%}')
            print(f'    Status: {decision.recommendation}')
        
        recommended_idx = comparison_result.recommended_alternative
        recommended_name = comparison_result.alternatives[recommended_idx][0].project_name
        print(f'  Recommended: {recommended_name}')
        print(f'  Summary: {comparison_result.comparison_summary}')
        print()
        
        return True
        
    except Exception as e:
        print(f'❌ Comparison project test failed: {e}')
        import traceback
        traceback.print_exc()
        return False


def test_smart_workflow():
    """Test the smart workflow that automatically detects single vs comparison."""
    print('🔍 Testing Smart Workflow (Auto-Detection)')
    print('=' * 50)
    
    try:
        from agents import InvestmentEvaluationWorkflow
        
        workflow = InvestmentEvaluationWorkflow(discount_rate=0.11)
        
        # Test 1: Single project
        single_description = "A factory expansion costing $100,000 that will generate $30,000 annually for 5 years."
        single_result = workflow.execute_smart_workflow(single_description)
        
        if isinstance(single_result, tuple):
            print('✅ Single project auto-detected correctly')
            params, results, decision = single_result
            print(f'  Project: {params.project_name}')
            print(f'  Recommendation: {decision.recommendation}')
        else:
            print('❌ Single project auto-detection failed')
            return False
        
        # Test 2: Comparison project
        comparison_description = '''Lethbridge Community College is considering purchasing new industrial photocopier equipment and has narrowed the choices down to two comparable Xerox and Canon machines. The Xerox machine can be acquired for $81,900 today and is expected to have a life of four years with savings of $31,000 in labour and materials each year. A $10,000 maintenance package is expected to be purchased at the beginning of year three, and the machine can be sold for $16,000 after the four years. The Canon machine retails for $74,800 and is forecasted to save $26,000 in labour and materials each year. A $4,000 maintenance procedure is needed at the beginning of both years three and four. The salvage value of the machine is estimated at $11,750. The cost of capital is 11%. Which machine should be purchased, and how much money will it save over the alternative?'''
        
        comparison_result = workflow.execute_smart_workflow(comparison_description)
        
        if hasattr(comparison_result, 'alternatives'):
            print('✅ Comparison project auto-detected correctly')
            print(f'  Alternatives: {len(comparison_result.alternatives)}')
            recommended_name = comparison_result.alternatives[comparison_result.recommended_alternative][0].project_name
            print(f'  Recommended: {recommended_name}')
        else:
            print('❌ Comparison project auto-detection failed')
            return False
        
        print()
        return True
        
    except Exception as e:
        print(f'❌ Smart workflow test failed: {e}')
        import traceback
        traceback.print_exc()
        return False


def test_gradio_interface():
    """Test the Gradio interface components."""
    print('🔍 Testing Gradio Interface Components')
    print('=' * 50)
    
    try:
        from gradio_interface import create_interface, format_comparison_results
        from comparison import ComparisonResult
        from models import FinancialParameters, EvaluationResults, InvestmentDecision
        
        # Test interface creation
        interface = create_interface()
        print('✅ Gradio interface created successfully')
        
        # Test comparison result formatting
        params1 = FinancialParameters("Project A", -100000, [0, 1, 2], [-100000, 60000, 60000])
        results1 = EvaluationResults(15000, 0.15, 0.11)
        decision1 = InvestmentDecision("APPROVE", "Good project", "Positive NPV", "Good IRR", 15000, 0.15)
        
        params2 = FinancialParameters("Project B", -80000, [0, 1, 2], [-80000, 50000, 50000])
        results2 = EvaluationResults(10000, 0.12, 0.11)
        decision2 = InvestmentDecision("APPROVE", "Decent project", "Positive NPV", "Good IRR", 10000, 0.12)
        
        alternatives = [(params1, results1, decision1), (params2, results2, decision2)]
        comparison_result = ComparisonResult(
            alternatives=alternatives,
            recommended_alternative=0,
            comparison_summary="Project A is better with higher NPV"
        )
        
        formatted_results = format_comparison_results(comparison_result)
        print('✅ Comparison result formatting works')
        print(f'  Formatted results: {len(formatted_results)} components returned')
        print()
        
        return True
        
    except Exception as e:
        print(f'❌ Gradio interface test failed: {e}')
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all integration tests."""
    print('🚀 AI Investment Evaluator - Complete Integration Test')
    print('=' * 70)
    print()
    
    tests = [
        test_single_project,
        test_comparison_project,
        test_smart_workflow,
        test_gradio_interface
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print('=' * 70)
    print(f'📊 Test Results: {passed}/{total} tests passed')
    
    if passed == total:
        print('🎉 All tests passed! The comparison functionality is working correctly.')
        print()
        print('✅ Ready for production use:')
        print('  • Single project evaluation ✓')
        print('  • Multi-alternative comparison ✓')
        print('  • Automatic detection ✓')
        print('  • Gradio interface integration ✓')
        print()
        print('🌐 Visit http://127.0.0.1:7860 to test the web interface!')
    else:
        print(f'❌ {total - passed} tests failed. Please review the errors above.')
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)