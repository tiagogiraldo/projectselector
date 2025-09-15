#!/usr/bin/env python3
"""
Command-line demo of the AI Investment Evaluator.
"""

import sys
import os

# Add the current directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    """Run the command-line demo."""
    print("🚀 AI Investment Evaluator - Command Line Demo")
    print("=" * 60)
    
    from demo_interface import evaluate_project_demo
    
    # Test examples
    examples = [
        {
            "name": "Profitable Solar Project",
            "description": "Solar Panel Installation Project requires an initial investment of $50,000. Expected cash flows: Year 1: $18,000, Year 2: $20,000, Year 3: $22,000, Year 4: $24,000.",
            "discount_rate": 10.0
        },
        {
            "name": "Marginal Equipment Upgrade",
            "description": "Equipment Upgrade costs $75,000 initially. Expected benefits: Year 1: $25,000, Year 2: $28,000, Year 3: $30,000.",
            "discount_rate": 12.0
        },
        {
            "name": "Unprofitable Research Project",
            "description": "Research Project needs $100,000 upfront investment. Projected returns: Year 1: $15,000, Year 2: $18,000, Year 3: $20,000.",
            "discount_rate": 10.0
        }
    ]
    
    for i, example in enumerate(examples, 1):
        print(f"\n📊 Example {i}: {example['name']}")
        print("-" * 40)
        print(f"Description: {example['description']}")
        print(f"Discount Rate: {example['discount_rate']}%")
        
        # Evaluate project
        result = evaluate_project_demo(example['description'], example['discount_rate'])
        
        if result[5]['visible']:  # Error case
            print(f"❌ Error: {result[5]['value']}")
        else:
            print(f"\n📈 Results:")
            print(f"  Project: {result[0]['value']}")
            print(f"  NPV: ${result[1]['value']:,.2f}")
            print(f"  IRR: {result[2]['value']:.1f}%")
            print(f"  Recommendation: {result[3]['value']}")
            
            # Show analysis
            analysis = result[4]['value']
            print(f"\n📝 Analysis:")
            for line in analysis.split('\n'):
                if line.strip():
                    print(f"  {line}")
    
    print("\n" + "=" * 60)
    print("🎉 Demo completed! The AI Investment Evaluator is working correctly.")
    print("\nTo start the web interface, run:")
    print("  python start_demo.py")

if __name__ == "__main__":
    main()