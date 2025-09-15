#!/usr/bin/env python3
"""
Test export functionality integration with Gradio interface.
"""

from gradio_interface import validate_inputs, format_financial_results
from agents import InvestmentEvaluationWorkflow
from export_utils import InvestmentReportExporter
import os

def test_gradio_export_integration():
    """Test that export functionality works through the Gradio interface workflow."""
    
    print("GRADIO EXPORT INTEGRATION TEST")
    print("=" * 50)
    
    # Test single project export through Gradio workflow
    description = "Equipment Purchase requires $25,000 initial investment. Expected returns: Year 1: $10,000, Year 2: $12,000, Year 3: $8,000."
    discount_rate = 10.0
    
    print(f"Test Project: {description}")
    print(f"Discount Rate: {discount_rate}%")
    print()
    
    # Validate inputs (as Gradio would)
    validation_error = validate_inputs(description, discount_rate)
    if validation_error:
        print(f"❌ Input validation failed: {validation_error}")
        return False
    
    print("✅ Input validation passed")
    
    try:
        # Execute workflow (as Gradio would)
        workflow = InvestmentEvaluationWorkflow(discount_rate=discount_rate/100.0)
        financial_params, evaluation_results, investment_decision = workflow.execute_workflow(description)
        
        print("✅ Workflow execution completed")
        print(f"  Project: {financial_params.project_name}")
        print(f"  NPV: ${evaluation_results.npv:,.2f}")
        print(f"  Decision: {investment_decision.recommendation}")
        print()
        
        # Format results (as Gradio would)
        result_tuple = format_financial_results(
            financial_params=financial_params,
            evaluation_results=evaluation_results,
            investment_decision=investment_decision
        )
        
        print("✅ Results formatted for Gradio display")
        
        # Test export functionality (as export buttons would)
        print("TESTING EXPORT FUNCTIONALITY:")
        
        # Test PDF export
        try:
            pdf_filename = InvestmentReportExporter.export_to_pdf(
                financial_params, evaluation_results, investment_decision
            )
            
            if os.path.exists(pdf_filename):
                file_size = os.path.getsize(pdf_filename)
                print(f"  ✅ PDF export successful: {pdf_filename}")
                print(f"  📄 File size: {file_size:,} bytes")
                
                # Verify file can be opened (basic validation)
                with open(pdf_filename, 'rb') as f:
                    header = f.read(4)
                    if header == b'%PDF':
                        print(f"  ✅ PDF file format validated")
                    else:
                        print(f"  ❌ Invalid PDF format")
                        return False
                
                os.remove(pdf_filename)
                print(f"  🗑️  Test file cleaned up")
            else:
                print(f"  ❌ PDF file not created")
                return False
                
        except Exception as e:
            print(f"  ❌ PDF export failed: {e}")
            return False
        
        # Test Excel export
        try:
            excel_filename = InvestmentReportExporter.export_to_excel(
                financial_params, evaluation_results, investment_decision
            )
            
            if os.path.exists(excel_filename):
                file_size = os.path.getsize(excel_filename)
                print(f"  ✅ Excel export successful: {excel_filename}")
                print(f"  📊 File size: {file_size:,} bytes")
                
                # Verify Excel file structure
                import pandas as pd
                try:
                    sheet_names = pd.ExcelFile(excel_filename).sheet_names
                    expected_sheets = ['Summary', 'Cash Flow Analysis', 'Raw Data']
                    
                    all_sheets_present = all(sheet in sheet_names for sheet in expected_sheets)
                    if all_sheets_present:
                        print(f"  ✅ Excel file structure validated")
                    else:
                        print(f"  ❌ Missing expected sheets")
                        return False
                        
                except Exception as e:
                    print(f"  ❌ Excel file validation failed: {e}")
                    return False
                
                os.remove(excel_filename)
                print(f"  🗑️  Test file cleaned up")
            else:
                print(f"  ❌ Excel file not created")
                return False
                
        except Exception as e:
            print(f"  ❌ Excel export failed: {e}")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        return False

def test_export_button_simulation():
    """Simulate what happens when users click export buttons in Gradio."""
    
    print("\nEXPORT BUTTON SIMULATION TEST")
    print("=" * 40)
    
    # Simulate the data structure that would be stored in Gradio state
    description = "Software Development Project needs $75,000 upfront. Projected returns: Year 1: $25,000, Year 2: $30,000, Year 3: $35,000."
    discount_rate = 0.12
    
    print(f"Simulating export for: {description[:50]}...")
    print()
    
    try:
        # Get results (as would be stored in Gradio state)
        workflow = InvestmentEvaluationWorkflow(discount_rate=discount_rate)
        financial_params, evaluation_results, investment_decision = workflow.execute_workflow(description)
        
        # Create the results data structure as it would be in Gradio
        results_data = {
            'is_comparison': False,
            'financial_params': financial_params,
            'evaluation_results': evaluation_results,
            'investment_decision': investment_decision
        }
        
        print("✅ Results data prepared")
        
        # Simulate PDF export button click
        print("SIMULATING PDF EXPORT BUTTON CLICK:")
        try:
            if results_data and not results_data.get('is_comparison'):
                filename = InvestmentReportExporter.export_to_pdf(
                    results_data['financial_params'],
                    results_data['evaluation_results'],
                    results_data['investment_decision']
                )
                
                if os.path.exists(filename):
                    print(f"  ✅ PDF export button simulation successful")
                    os.remove(filename)
                else:
                    print(f"  ❌ PDF export button simulation failed")
                    return False
            else:
                print(f"  ❌ Invalid results data for PDF export")
                return False
                
        except Exception as e:
            print(f"  ❌ PDF export button simulation error: {e}")
            return False
        
        # Simulate Excel export button click
        print("SIMULATING EXCEL EXPORT BUTTON CLICK:")
        try:
            if results_data and not results_data.get('is_comparison'):
                filename = InvestmentReportExporter.export_to_excel(
                    results_data['financial_params'],
                    results_data['evaluation_results'],
                    results_data['investment_decision']
                )
                
                if os.path.exists(filename):
                    print(f"  ✅ Excel export button simulation successful")
                    os.remove(filename)
                else:
                    print(f"  ❌ Excel export button simulation failed")
                    return False
            else:
                print(f"  ❌ Invalid results data for Excel export")
                return False
                
        except Exception as e:
            print(f"  ❌ Excel export button simulation error: {e}")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Export button simulation failed: {e}")
        return False

def main():
    """Run all Gradio export integration tests."""
    
    print("TESTING GRADIO EXPORT INTEGRATION")
    print("=" * 70)
    
    tests = [
        ("Gradio Export Integration", test_gradio_export_integration),
        ("Export Button Simulation", test_export_button_simulation)
    ]
    
    passed_count = 0
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            if result:
                print(f"\n✅ {test_name}: PASSED")
                passed_count += 1
            else:
                print(f"\n❌ {test_name}: FAILED")
        except Exception as e:
            print(f"\n❌ {test_name}: ERROR - {e}")
    
    print("\n" + "=" * 70)
    print("GRADIO EXPORT INTEGRATION TEST RESULTS")
    print("=" * 70)
    
    if passed_count == len(tests):
        print("🎉 ALL GRADIO EXPORT INTEGRATION TESTS PASSED!")
        print("✅ Export functionality fully integrated with Gradio interface")
        print("✅ PDF and Excel export buttons ready for user interaction")
        print("✅ File generation and download functionality working")
        print("\nUsers can now export professional reports directly from the web interface!")
        return True
    else:
        print(f"❌ {len(tests) - passed_count} out of {len(tests)} tests failed")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)