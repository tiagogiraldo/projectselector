#!/usr/bin/env python3
"""
Test export functionality for PDF and Excel reports.
"""

from models import FinancialParameters, EvaluationResults, InvestmentDecision
from agents import InvestmentEvaluationWorkflow
from export_utils import InvestmentReportExporter
import os
import math

def test_single_project_exports():
    """Test PDF and Excel export for single project analysis."""
    
    print("TESTING SINGLE PROJECT EXPORT FUNCTIONALITY")
    print("=" * 60)
    
    # Create test project
    description = "Equipment Purchase requires $25,000 initial investment. Expected returns: Year 1: $10,000, Year 2: $12,000, Year 3: $8,000."
    discount_rate = 0.10
    
    print(f"Test Project: {description}")
    print(f"Discount Rate: {discount_rate:.1%}")
    print()
    
    try:
        # Execute workflow to get results
        workflow = InvestmentEvaluationWorkflow(discount_rate=discount_rate)
        financial_params, evaluation_results, investment_decision = workflow.execute_workflow(description)
        
        print("✅ Workflow execution completed")
        print(f"  Project: {financial_params.project_name}")
        print(f"  NPV: ${evaluation_results.npv:,.2f}")
        
        if math.isnan(evaluation_results.irr):
            print(f"  IRR: Undetermined")
        else:
            print(f"  IRR: {evaluation_results.irr:.2%}")
        
        print(f"  Decision: {investment_decision.recommendation}")
        print()
        
        # Test PDF export
        print("TESTING PDF EXPORT:")
        try:
            pdf_filename = InvestmentReportExporter.export_to_pdf(
                financial_params, evaluation_results, investment_decision
            )
            
            if os.path.exists(pdf_filename):
                file_size = os.path.getsize(pdf_filename)
                print(f"  ✅ PDF exported successfully: {pdf_filename}")
                print(f"  📄 File size: {file_size:,} bytes")
                
                # Clean up test file
                os.remove(pdf_filename)
                print(f"  🗑️  Test file cleaned up")
            else:
                print(f"  ❌ PDF file not found: {pdf_filename}")
                return False
                
        except Exception as e:
            print(f"  ❌ PDF export failed: {e}")
            return False
        
        print()
        
        # Test Excel export
        print("TESTING EXCEL EXPORT:")
        try:
            excel_filename = InvestmentReportExporter.export_to_excel(
                financial_params, evaluation_results, investment_decision
            )
            
            if os.path.exists(excel_filename):
                file_size = os.path.getsize(excel_filename)
                print(f"  ✅ Excel exported successfully: {excel_filename}")
                print(f"  📊 File size: {file_size:,} bytes")
                
                # Verify Excel content by reading it back
                import pandas as pd
                # Check if sheets exist
                sheet_names = pd.ExcelFile(excel_filename).sheet_names
                expected_sheets = ['Summary', 'Cash Flow Analysis', 'Raw Data']
                
                for sheet in expected_sheets:
                    if sheet in sheet_names:
                        print(f"    ✅ Sheet '{sheet}' found")
                    else:
                        print(f"    ❌ Sheet '{sheet}' missing")
                
                # Clean up test file
                os.remove(excel_filename)
                print(f"  🗑️  Test file cleaned up")
            else:
                print(f"  ❌ Excel file not found: {excel_filename}")
                return False
                
        except Exception as e:
            print(f"  ❌ Excel export failed: {e}")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Test setup failed: {e}")
        return False

def test_undetermined_irr_export():
    """Test export functionality with undetermined IRR."""
    
    print("\nTESTING UNDETERMINED IRR EXPORT")
    print("=" * 40)
    
    # Create project with undetermined IRR
    description = "Project with problematic cash flows: Initial investment $1000 (positive), Year 1: $500, Year 2: $600."
    discount_rate = 0.10
    
    print(f"Test Project: {description}")
    print()
    
    try:
        workflow = InvestmentEvaluationWorkflow(discount_rate=discount_rate)
        financial_params, evaluation_results, investment_decision = workflow.execute_workflow(description)
        
        print("✅ Workflow execution completed")
        print(f"  IRR: {'Undetermined' if math.isnan(evaluation_results.irr) else f'{evaluation_results.irr:.2%}'}")
        
        # Test PDF export with undetermined IRR
        pdf_filename = InvestmentReportExporter.export_to_pdf(
            financial_params, evaluation_results, investment_decision
        )
        
        if os.path.exists(pdf_filename):
            print(f"  ✅ PDF with undetermined IRR exported: {pdf_filename}")
            os.remove(pdf_filename)
        else:
            print(f"  ❌ PDF export failed")
            return False
        
        # Test Excel export with undetermined IRR
        excel_filename = InvestmentReportExporter.export_to_excel(
            financial_params, evaluation_results, investment_decision
        )
        
        if os.path.exists(excel_filename):
            print(f"  ✅ Excel with undetermined IRR exported: {excel_filename}")
            os.remove(excel_filename)
        else:
            print(f"  ❌ Excel export failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Undetermined IRR export test failed: {e}")
        return False

def test_comparison_exports():
    """Test PDF and Excel export for comparison analysis."""
    
    print("\nTESTING COMPARISON EXPORT FUNCTIONALITY")
    print("=" * 50)
    
    # Create comparison scenario that matches the detection patterns
    description = """Choose between Alpha and Beta projects for our investment.

Alpha project costs $50,000 initially. Returns: Year 1: $20,000, Year 2: $25,000, Year 3: $15,000.

Beta project needs $30,000 upfront. Expected: Year 1: $12,000, Year 2: $15,000, Year 3: $18,000.

Which alternative should we choose?"""
    
    discount_rate = 0.10
    
    print(f"Test Comparison: {description[:100]}...")
    print()
    
    try:
        workflow = InvestmentEvaluationWorkflow(discount_rate=discount_rate)
        comparison_result = workflow.execute_comparison_workflow(description)
        
        print("✅ Comparison workflow execution completed")
        print(f"  Alternatives: {len(comparison_result.alternatives)}")
        
        # Get the recommended alternative using the index
        recommended_idx = comparison_result.recommended_alternative
        recommended_params, recommended_results, recommended_decision = comparison_result.alternatives[recommended_idx]
        print(f"  Recommended: {recommended_params.project_name}")
        print()
        
        # Test comparison PDF export
        print("TESTING COMPARISON PDF EXPORT:")
        try:
            pdf_filename = InvestmentReportExporter.export_comparison_to_pdf(comparison_result)
            
            if os.path.exists(pdf_filename):
                file_size = os.path.getsize(pdf_filename)
                print(f"  ✅ Comparison PDF exported: {pdf_filename}")
                print(f"  📄 File size: {file_size:,} bytes")
                os.remove(pdf_filename)
            else:
                print(f"  ❌ Comparison PDF export failed")
                return False
                
        except Exception as e:
            print(f"  ❌ Comparison PDF export failed: {e}")
            return False
        
        # Test comparison Excel export
        print("TESTING COMPARISON EXCEL EXPORT:")
        try:
            excel_filename = InvestmentReportExporter.export_comparison_to_excel(comparison_result)
            
            if os.path.exists(excel_filename):
                file_size = os.path.getsize(excel_filename)
                print(f"  ✅ Comparison Excel exported: {excel_filename}")
                print(f"  📊 File size: {file_size:,} bytes")
                os.remove(excel_filename)
            else:
                print(f"  ❌ Comparison Excel export failed")
                return False
                
        except Exception as e:
            print(f"  ❌ Comparison Excel export failed: {e}")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Comparison export test failed: {e}")
        return False

def main():
    """Run all export functionality tests."""
    
    print("TESTING EXPORT FUNCTIONALITY")
    print("=" * 70)
    
    tests = [
        ("Single Project Export", test_single_project_exports),
        ("Undetermined IRR Export", test_undetermined_irr_export),
        ("Comparison Export", test_comparison_exports)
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
    print("EXPORT FUNCTIONALITY TEST RESULTS")
    print("=" * 70)
    
    if passed_count == len(tests):
        print("🎉 ALL EXPORT TESTS PASSED!")
        print("✅ PDF export functionality working")
        print("✅ Excel export functionality working") 
        print("✅ Single project export working")
        print("✅ Comparison export working")
        print("✅ Undetermined IRR handling in exports working")
        print("\nThe Gradio interface now supports professional report generation!")
        return True
    else:
        print(f"❌ {len(tests) - passed_count} out of {len(tests)} tests failed")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)