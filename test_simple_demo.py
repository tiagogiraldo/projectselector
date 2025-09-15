#!/usr/bin/env python3
"""
Simple demo of the AI Investment Evaluator using the Gradio interface.
"""

import sys
import os

# Add the current directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_gradio_interface():
    """Test the Gradio interface with a simple evaluation function."""
    print("🚀 Testing Gradio Interface Demo")
    print("=" * 50)
    
    try:
        from gradio_interface import create_interface, validate_inputs, format_financial_results
        from models import FinancialParameters, EvaluationResults, InvestmentDecision
        from tools import calculate_npv_func, calculate_irr_func
        
        # Test input validation
        print("1. Testing input validation...")
        validation_result = validate_inputs("Solar panel project costs $50,000 and generates $20,000 annually for 3 years", 10.0)
        if validation_result is None:
            print("✅ Input validation passed")
        else:
            print(f"❌ Input validation failed: {validation_result}")
            return False
        
        # Test manual calculation (simulating what the agents should do)
        print("\n2. Testing manual financial calculations...")
        
        # Manual parameter extraction (what the agent should extract)
        params = FinancialParameters(
            project_name="Solar Panel Project",
            initial_investment=-50000,
            period_list=[0, 1, 2, 3],
            cf_list=[-50000, 20000, 20000, 20000]
        )
        print(f"✅ Parameters: {params.project_name}, Investment: ${params.initial_investment:,.2f}")
        
        # Manual NPV calculation
        npv = calculate_npv_func(params.period_list, params.cf_list, 0.10)
        print(f"✅ NPV calculated: ${npv:,.2f}")
        
        # Manual IRR calculation
        irr = calculate_irr_func(params.initial_investment, [1, 2, 3], [20000, 20000, 20000])
        print(f"✅ IRR calculated: {irr:.2%}")
        
        # Create evaluation results
        results = EvaluationResults(npv=npv, irr=irr, discount_rate=0.10)
        
        # Create investment decision
        if npv > 0:
            recommendation = "APPROVE"
            reasoning = f"Project should be approved with positive NPV of ${npv:,.2f} and IRR of {irr:.1%} exceeding the 10% hurdle rate."
            npv_status = f"NPV is positive (${npv:,.2f}), indicating value creation."
            irr_status = f"IRR ({irr:.1%}) exceeds the hurdle rate (10.0%)."
        else:
            recommendation = "REJECT"
            reasoning = f"Project should be rejected with negative NPV of ${npv:,.2f}."
            npv_status = f"NPV is negative (${npv:,.2f}), indicating value destruction."
            irr_status = f"IRR ({irr:.1%}) analysis secondary to negative NPV."
        
        decision = InvestmentDecision(
            recommendation=recommendation,
            reasoning=reasoning,
            npv_status=npv_status,
            irr_status=irr_status,
            npv_value=npv,
            irr_value=irr
        )
        print(f"✅ Decision: {decision.recommendation}")
        
        # Test result formatting
        print("\n3. Testing result formatting...")
        formatted_results = format_financial_results(
            project_name=params.project_name,
            npv=results.npv,
            irr=results.irr,
            recommendation=decision.recommendation,
            reasoning=decision.reasoning,
            npv_status=decision.npv_status,
            irr_status=decision.irr_status
        )
        print("✅ Results formatted successfully")
        
        # Test interface creation
        print("\n4. Testing interface creation...")
        interface = create_interface()
        print("✅ Gradio interface created successfully")
        print(f"   Interface title: {interface.title}")
        
        print("\n" + "=" * 50)
        print("🎉 Demo Results:")
        print(f"  Project: {params.project_name}")
        print(f"  Investment: ${params.initial_investment:,.2f}")
        print(f"  NPV: ${results.npv:,.2f}")
        print(f"  IRR: {results.irr:.1%}")
        print(f"  Recommendation: {decision.recommendation}")
        print(f"  Reasoning: {decision.reasoning}")
        
        return True
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_gradio_interface()
    if success:
        print("\n🎉 Gradio interface demo completed successfully!")
        print("\nThe system components work correctly. The issue is with agent responses.")
        print("You can now use the system by:")
        print("1. Running 'python main.py' to start the web interface")
        print("2. Or using the individual components programmatically")
    else:
        print("\n❌ Demo failed!")
    
    sys.exit(0 if success else 1)