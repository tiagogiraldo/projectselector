#!/usr/bin/env python3
"""
Test the demo interface functionality.
"""

import sys
import os

# Add the current directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_demo_interface():
    """Test the demo interface functionality."""
    print("🚀 Testing Demo Interface")
    print("=" * 50)
    
    try:
        from demo_interface import evaluate_project_demo, extract_parameters_manually
        
        # Test parameter extraction
        print("1. Testing parameter extraction...")
        description = """
        Solar Panel Installation Project requires an initial investment of $50,000.
        The project will generate the following cash flows:
        - Year 1: $18,000
        - Year 2: $20,000
        - Year 3: $22,000
        - Year 4: $24,000
        """
        
        params = extract_parameters_manually(description)
        if params:
            print(f"✅ Extracted parameters:")
            print(f"   Project: {params.project_name}")
            print(f"   Investment: ${params.initial_investment:,.2f}")
            print(f"   Periods: {params.period_list}")
            print(f"   Cash flows: {params.cf_list}")
        else:
            print("❌ Parameter extraction failed")
            return False
        
        # Test full evaluation
        print("\n2. Testing full evaluation...")
        result = evaluate_project_demo(description, 10.0)
        
        if result[5]['visible']:  # Error case
            print(f"❌ Evaluation failed: {result[5]['value']}")
            return False
        else:
            print("✅ Evaluation successful:")
            print(f"   Project: {result[0]['value']}")
            print(f"   NPV: ${result[1]['value']:,.2f}")
            print(f"   IRR: {result[2]['value']:.1f}%")
            print(f"   Recommendation: {result[3]['value']}")
        
        # Test interface creation
        print("\n3. Testing interface creation...")
        from demo_interface import create_demo_interface
        interface = create_demo_interface()
        print(f"✅ Interface created: {interface.title}")
        
        return True
        
    except Exception as e:
        print(f"❌ Demo test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_demo_interface()
    if success:
        print("\n🎉 Demo interface test completed successfully!")
        print("\nYou can now run the demo interface with:")
        print("python demo_interface.py")
    else:
        print("\n❌ Demo interface test failed!")
    
    sys.exit(0 if success else 1)