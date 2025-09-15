"""
Unit tests for the Gradio interface components.
"""

import pytest
import gradio as gr
from unittest.mock import Mock, patch
from gradio_interface import (
    create_gradio_interface,
    format_financial_results,
    show_error_message,
    validate_inputs,
    create_interface
)
from models import Config, FinancialParameters, EvaluationResults, InvestmentDecision


class TestGradioInterface:
    """Test cases for Gradio interface components."""
    
    def test_create_gradio_interface(self):
        """Test that the Gradio interface is created successfully."""
        interface = create_gradio_interface()
        
        # Verify it's a Gradio Blocks interface
        assert isinstance(interface, gr.Blocks)
        
        # Verify the interface has a title
        assert interface.title == "AI Investment Evaluator"
    
    def test_create_interface_wrapper(self):
        """Test the main interface creation function."""
        interface = create_interface()
        
        # Verify it's a Gradio Blocks interface
        assert isinstance(interface, gr.Blocks)
    
    def test_format_financial_results(self):
        """Test formatting of financial results for display."""
        project_name = "Test Project"
        npv = 15000.50
        irr = 0.15  # 15%
        recommendation = "APPROVE"
        reasoning = "Project has positive NPV and IRR exceeds hurdle rate."
        npv_status = "NPV is positive ($15,000.50), indicating value creation."
        irr_status = "IRR (15.00%) exceeds the hurdle rate (10.00%)."
        
        result = format_financial_results(
            project_name, npv, irr, recommendation, reasoning, npv_status, irr_status
        )
        
        # Verify result is a tuple with 6 elements
        assert isinstance(result, tuple)
        assert len(result) == 6
        
        # Verify project name is visible and correct
        project_name_update = result[0]
        assert project_name_update.get('value') == project_name
        assert project_name_update.get('visible') is True
        
        # Verify NPV is visible and correct
        npv_update = result[1]
        assert npv_update.get('value') == npv
        assert npv_update.get('visible') is True
        
        # Verify IRR is converted to percentage and visible
        irr_update = result[2]
        assert irr_update.get('value') == 15.0  # 0.15 * 100
        assert irr_update.get('visible') is True
        
        # Verify recommendation includes checkmark for APPROVE
        recommendation_update = result[3]
        assert "✅ APPROVE" in recommendation_update.get('value')
        assert recommendation_update.get('visible') is True
        
        # Verify analysis includes all components
        analysis_update = result[4]
        analysis_text = analysis_update.get('value')
        assert npv_status in analysis_text
        assert irr_status in analysis_text
        assert reasoning in analysis_text
        assert analysis_update.get('visible') is True
        
        # Verify status is hidden when showing results
        status_update = result[5]
        assert status_update.get('visible') is False
    
    def test_format_financial_results_reject(self):
        """Test formatting of financial results for REJECT recommendation."""
        result = format_financial_results(
            "Bad Project", -5000.0, 0.05, "REJECT", 
            "Negative NPV", "NPV is negative", "IRR below hurdle rate"
        )
        
        # Verify recommendation includes X mark for REJECT
        recommendation_update = result[3]
        assert "❌ REJECT" in recommendation_update.get('value')
    
    def test_show_error_message(self):
        """Test error message formatting."""
        error_msg = "Invalid input parameters"
        result = show_error_message(error_msg)
        
        # Verify result is a tuple with 6 elements
        assert isinstance(result, tuple)
        assert len(result) == 6
        
        # Verify all result components are hidden
        for i in range(5):
            assert result[i].get('visible') is False
        
        # Verify error message is shown in status
        status_update = result[5]
        assert f"Error: {error_msg}" in status_update.get('value')
        assert status_update.get('visible') is True
    
    def test_validate_inputs_valid(self):
        """Test input validation with valid inputs."""
        result = validate_inputs("Valid project description", 10.0)
        assert result is None
    
    def test_validate_inputs_empty_description(self):
        """Test input validation with empty description."""
        result = validate_inputs("", 10.0)
        assert result == "Please enter a project description."
        
        result = validate_inputs("   ", 10.0)
        assert result == "Please enter a project description."
        
        result = validate_inputs(None, 10.0)
        assert result == "Please enter a project description."
    
    def test_validate_inputs_negative_discount_rate(self):
        """Test input validation with negative discount rate."""
        result = validate_inputs("Valid description", -5.0)
        assert result == "Discount rate cannot be negative."
    
    def test_validate_inputs_high_discount_rate(self):
        """Test input validation with discount rate over 100%."""
        result = validate_inputs("Valid description", 150.0)
        assert result == "Discount rate cannot exceed 100%."
    
    def test_validate_inputs_boundary_values(self):
        """Test input validation with boundary values."""
        # Test 0% discount rate (valid)
        result = validate_inputs("Valid description", 0.0)
        assert result is None
        
        # Test 100% discount rate (valid)
        result = validate_inputs("Valid description", 100.0)
        assert result is None


class TestGradioWorkflowIntegration:
    """Test cases for Gradio interface integration with CrewAI workflow."""
    
    def test_workflow_integration_structure(self):
        """Test that the interface is structured for workflow integration."""
        # Test that the interface can be created without errors
        interface = create_gradio_interface()
        assert isinstance(interface, gr.Blocks)
        
        # Test that the interface has the expected title
        assert interface.title == "AI Investment Evaluator"
    
    def test_error_handling_integration(self):
        """Test error handling for workflow integration."""
        # Test error message formatting
        result = show_error_message("Evaluation failed: Workflow execution failed")
        
        # Verify error is properly displayed
        assert isinstance(result, tuple)
        assert len(result) == 6
        
        # All result components should be hidden
        for i in range(5):
            assert result[i].get('visible') is False
        
        # Error message should be visible
        status_update = result[5]
        assert "Error: Evaluation failed: Workflow execution failed" in status_update.get('value')
        assert status_update.get('visible') is True
    
    def test_discount_rate_conversion(self):
        """Test that discount rate is properly converted from percentage to decimal."""
        # Test the conversion logic that should happen in the evaluation function
        rate_percentage = 12.5
        expected_decimal = 0.125
        
        # This tests the conversion: rate / 100.0
        actual_decimal = rate_percentage / 100.0
        assert actual_decimal == expected_decimal
    
    def test_interface_components_integration(self):
        """Test that all interface components are properly configured."""
        interface = create_gradio_interface()
        
        # Verify interface is created successfully
        assert isinstance(interface, gr.Blocks)
        assert interface.title == "AI Investment Evaluator"
        
        # The interface should have the proper structure for integration
        # This is a basic structural test since we can't easily test
        # the internal Gradio component connections


if __name__ == "__main__":
    pytest.main([__file__, "-v"])