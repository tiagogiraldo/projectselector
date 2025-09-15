"""
Integration tests for the CrewAI workflow orchestration.

This module tests the complete workflow execution from project description
to final investment decision, ensuring proper data flow between agents.
"""

import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from agents import (
    InvestmentEvaluationWorkflow,
    create_workflow,
    evaluate_investment_project,
    evaluate_multiple_projects
)
from models import FinancialParameters, EvaluationResults, InvestmentDecision, Config


class TestInvestmentEvaluationWorkflow:
    """Test cases for the InvestmentEvaluationWorkflow class."""
    
    def test_workflow_initialization_default_discount_rate(self):
        """Test workflow initialization with default discount rate."""
        with patch.object(Config, 'get_discount_rate', return_value=0.10):
            workflow = InvestmentEvaluationWorkflow()
            assert workflow.discount_rate == 0.10
            assert workflow.information_extractor is not None
            assert workflow.evaluator is not None
            assert workflow.decision_maker is not None
    
    def test_workflow_initialization_custom_discount_rate(self):
        """Test workflow initialization with custom discount rate."""
        workflow = InvestmentEvaluationWorkflow(discount_rate=0.15)
        assert workflow.discount_rate == 0.15
    
    def test_workflow_initialization_invalid_discount_rate(self):
        """Test workflow initialization with invalid discount rate."""
        with pytest.raises(ValueError, match="discount_rate cannot be less than -100%"):
            InvestmentEvaluationWorkflow(discount_rate=-1.5)
    
    def test_create_workflow_tasks(self):
        """Test creation of sequential workflow tasks."""
        workflow = InvestmentEvaluationWorkflow(discount_rate=0.12)
        project_description = "A factory expansion costing $100,000 that will generate $30,000 annually for 5 years"
        
        extraction_task, evaluation_task, decision_task = workflow.create_workflow_tasks(project_description)
        
        # Verify task structure
        assert extraction_task.agent == workflow.information_extractor.agent
        assert evaluation_task.agent == workflow.evaluator.agent
        assert decision_task.agent == workflow.decision_maker.agent
        
        # Verify task dependencies
        assert evaluation_task.context == [extraction_task]
        assert decision_task.context == [extraction_task, evaluation_task]
        
        # Verify task descriptions contain expected content
        assert project_description in extraction_task.description
        assert str(workflow.discount_rate) in evaluation_task.description
        assert str(workflow.discount_rate) in decision_task.description
    
    @patch('agents.Crew')
    def test_execute_workflow_success(self, mock_crew_class):
        """Test successful workflow execution with mocked results."""
        # Mock the crew execution results
        mock_extraction_result = Mock()
        mock_extraction_result.raw = '{"project_name": "Factory Expansion", "initial_investment": -100000, "period_list": [0, 1, 2, 3, 4, 5], "cf_list": [-100000, 30000, 30000, 30000, 30000, 30000]}'
        
        mock_evaluation_result = Mock()
        mock_evaluation_result.raw = '{"npv": 10000.50, "irr": 0.1523, "discount_rate": 0.12}'
        
        mock_decision_result = Mock()
        mock_decision_result.raw = '{"recommendation": "APPROVE", "reasoning": "Project has positive NPV", "npv_status": "Positive NPV indicates value creation", "irr_status": "IRR exceeds hurdle rate"}'
        
        # Mock crew results
        mock_crew_result = Mock()
        mock_crew_result.tasks_output = [mock_extraction_result, mock_evaluation_result, mock_decision_result]
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_crew_result
        mock_crew_class.return_value = mock_crew_instance
        
        # Execute workflow
        workflow = InvestmentEvaluationWorkflow(discount_rate=0.12)
        project_description = "A factory expansion costing $100,000 that will generate $30,000 annually for 5 years"
        
        params, results, decision = workflow.execute_workflow(project_description)
        
        # Verify results
        assert isinstance(params, FinancialParameters)
        assert params.project_name == "Factory Expansion"
        assert params.initial_investment == -100000
        assert params.period_list == [0, 1, 2, 3, 4, 5]
        assert params.cf_list == [-100000, 30000, 30000, 30000, 30000, 30000]
        
        assert isinstance(results, EvaluationResults)
        assert results.npv == 10000.50
        assert results.irr == 0.1523
        assert results.discount_rate == 0.12
        
        assert isinstance(decision, InvestmentDecision)
        assert decision.recommendation == "APPROVE"
        assert decision.npv_value == 10000.50
        assert decision.irr_value == 0.1523
    
    @patch('agents.Crew')
    def test_execute_workflow_extraction_failure(self, mock_crew_class):
        """Test workflow execution with extraction failure."""
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.side_effect = Exception("LLM connection failed")
        mock_crew_class.return_value = mock_crew_instance
        
        workflow = InvestmentEvaluationWorkflow(discount_rate=0.12)
        project_description = "Invalid project description"
        
        with pytest.raises(ValueError, match="Workflow execution failed"):
            workflow.execute_workflow(project_description)
    
    @patch('agents.Crew')
    def test_execute_workflow_invalid_json_response(self, mock_crew_class):
        """Test workflow execution with invalid JSON response."""
        mock_extraction_result = Mock()
        mock_extraction_result.raw = 'Invalid JSON response'
        
        mock_crew_result = Mock()
        mock_crew_result.tasks_output = [mock_extraction_result]
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_crew_result
        mock_crew_class.return_value = mock_crew_instance
        
        workflow = InvestmentEvaluationWorkflow(discount_rate=0.12)
        project_description = "Test project"
        
        with pytest.raises(ValueError, match="Workflow execution failed"):
            workflow.execute_workflow(project_description)
    
    def test_clean_json_response(self):
        """Test JSON response cleaning functionality."""
        workflow = InvestmentEvaluationWorkflow(discount_rate=0.12)
        
        # Test markdown code block removal
        json_with_markdown = '```json\n{"test": "value"}\n```'
        cleaned = workflow._clean_json_response(json_with_markdown)
        assert cleaned == '{"test": "value"}'
        
        # Test simple code block removal
        json_with_simple_block = '```\n{"test": "value"}\n```'
        cleaned = workflow._clean_json_response(json_with_simple_block)
        assert cleaned == '{"test": "value"}'
        
        # Test plain JSON (no cleaning needed)
        plain_json = '{"test": "value"}'
        cleaned = workflow._clean_json_response(plain_json)
        assert cleaned == '{"test": "value"}'


class TestWorkflowFactoryFunctions:
    """Test cases for workflow factory functions."""
    
    def test_create_workflow_default(self):
        """Test create_workflow factory function with default parameters."""
        with patch.object(Config, 'get_discount_rate', return_value=0.10):
            workflow = create_workflow()
            assert isinstance(workflow, InvestmentEvaluationWorkflow)
            assert workflow.discount_rate == 0.10
    
    def test_create_workflow_custom_discount_rate(self):
        """Test create_workflow factory function with custom discount rate."""
        workflow = create_workflow(discount_rate=0.15)
        assert isinstance(workflow, InvestmentEvaluationWorkflow)
        assert workflow.discount_rate == 0.15
    
    @patch('agents.InvestmentEvaluationWorkflow')
    def test_evaluate_investment_project(self, mock_workflow_class):
        """Test evaluate_investment_project main workflow function."""
        # Mock workflow instance and execution
        mock_workflow = Mock()
        mock_workflow.execute_workflow.return_value = (
            FinancialParameters("Test Project", -50000, [0, 1, 2], [-50000, 25000, 30000]),
            EvaluationResults(5000.0, 0.15, 0.10),
            InvestmentDecision("APPROVE", "Positive NPV", "NPV > 0", "IRR > hurdle", 5000.0, 0.15)
        )
        mock_workflow_class.return_value = mock_workflow
        
        # Execute function
        project_description = "Test project description"
        params, results, decision = evaluate_investment_project(project_description, 0.10)
        
        # Verify workflow was created and executed correctly
        mock_workflow_class.assert_called_once_with(0.10)
        mock_workflow.execute_workflow.assert_called_once_with(project_description)
        
        # Verify results
        assert isinstance(params, FinancialParameters)
        assert isinstance(results, EvaluationResults)
        assert isinstance(decision, InvestmentDecision)
    
    @patch('agents.evaluate_investment_project')
    def test_evaluate_multiple_projects(self, mock_evaluate_single):
        """Test evaluate_multiple_projects function."""
        # Mock single project evaluation results
        project1_results = (
            FinancialParameters("Project 1", -100000, [0, 1, 2], [-100000, 60000, 70000]),
            EvaluationResults(15000.0, 0.18, 0.10),
            InvestmentDecision("APPROVE", "High NPV", "NPV > 0", "IRR > hurdle", 15000.0, 0.18)
        )
        
        project2_results = (
            FinancialParameters("Project 2", -50000, [0, 1, 2], [-50000, 25000, 30000]),
            EvaluationResults(5000.0, 0.15, 0.10),
            InvestmentDecision("APPROVE", "Positive NPV", "NPV > 0", "IRR > hurdle", 5000.0, 0.15)
        )
        
        project3_results = (
            FinancialParameters("Project 3", -80000, [0, 1, 2], [-80000, 20000, 25000]),
            EvaluationResults(-10000.0, 0.08, 0.10),
            InvestmentDecision("REJECT", "Negative NPV", "NPV < 0", "IRR < hurdle", -10000.0, 0.08)
        )
        
        mock_evaluate_single.side_effect = [project1_results, project2_results, project3_results]
        
        # Test multiple project evaluation
        projects = [
            ("Project 1 description", None),
            ("Project 2 description", 0.12),  # Custom discount rate
            ("Project 3 description", None)
        ]
        
        results = evaluate_multiple_projects(projects, 0.10)
        
        # Verify all projects were evaluated
        assert mock_evaluate_single.call_count == 3
        
        # Verify calls with correct parameters
        mock_evaluate_single.assert_any_call("Project 1 description", 0.10)
        mock_evaluate_single.assert_any_call("Project 2 description", 0.12)
        mock_evaluate_single.assert_any_call("Project 3 description", 0.10)
        
        # Verify results are prioritized (only approved projects, highest NPV first)
        assert len(results) == 2  # Only approved projects
        assert results[0][1].npv == 15000.0  # Project 1 (highest NPV)
        assert results[1][1].npv == 5000.0   # Project 2 (lower NPV)
    
    @patch('agents.evaluate_investment_project')
    def test_evaluate_multiple_projects_with_failure(self, mock_evaluate_single):
        """Test evaluate_multiple_projects with one project failing."""
        # Mock first project success, second project failure
        project1_results = (
            FinancialParameters("Project 1", -50000, [0, 1, 2], [-50000, 25000, 30000]),
            EvaluationResults(5000.0, 0.15, 0.10),
            InvestmentDecision("APPROVE", "Positive NPV", "NPV > 0", "IRR > hurdle", 5000.0, 0.15)
        )
        
        mock_evaluate_single.side_effect = [project1_results, ValueError("Extraction failed")]
        
        projects = [
            ("Project 1 description", None),
            ("Invalid project description", None)
        ]
        
        with pytest.raises(ValueError, match="Failed to evaluate project 'Invalid project description"):
            evaluate_multiple_projects(projects, 0.10)


class TestWorkflowIntegration:
    """Integration tests for complete workflow scenarios."""
    
    @pytest.mark.integration
    def test_workflow_integration_positive_npv_project(self):
        """Integration test for a project with positive NPV (requires Ollama)."""
        # This test would require actual Ollama connection
        # For now, we'll skip it unless specifically running integration tests
        pytest.skip("Integration test requires Ollama connection")
    
    @pytest.mark.integration
    def test_workflow_integration_negative_npv_project(self):
        """Integration test for a project with negative NPV (requires Ollama)."""
        # This test would require actual Ollama connection
        # For now, we'll skip it unless specifically running integration tests
        pytest.skip("Integration test requires Ollama connection")
    
    @pytest.mark.integration
    def test_workflow_integration_multiple_projects(self):
        """Integration test for multiple project evaluation (requires Ollama)."""
        # This test would require actual Ollama connection
        # For now, we'll skip it unless specifically running integration tests
        pytest.skip("Integration test requires Ollama connection")


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v"])