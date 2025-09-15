"""
Unit tests for CrewAI agents in the AI Investment Evaluator system.
"""

import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from agents import InformationExtractorAgent, create_information_extractor, create_ollama_llm
from models import FinancialParameters


class TestInformationExtractorAgent:
    """Test cases for the Information Extractor agent."""
    
    def test_create_ollama_llm(self):
        """Test that Ollama LLM is created with correct configuration."""
        llm = create_ollama_llm()
        
        assert llm.model == "gemma3n:e2b"
        assert llm.verbose == False
        assert llm.temperature == 0.1
    
    def test_agent_initialization(self):
        """Test that the agent is initialized correctly."""
        agent = InformationExtractorAgent()
        
        assert agent.agent is not None
        assert agent.agent.role == "Financial Parameter Extraction Specialist"
        assert "extract structured financial data" in agent.agent.goal.lower()
        assert "expert in parsing investment project descriptions" in agent.agent.backstory.lower()
        assert agent.agent.verbose == False
        assert agent.agent.allow_delegation == False
    
    def test_create_extraction_task(self):
        """Test that extraction task is created with proper description."""
        agent = InformationExtractorAgent()
        project_description = "Invest $100,000 in a new factory that will generate $30,000 annually for 5 years"
        
        task = agent.create_extraction_task(project_description)
        
        assert task.agent == agent.agent
        assert project_description in task.description
        assert "project_name" in task.description
        assert "initial_investment" in task.description
        assert "period_list" in task.description
        assert "cf_list" in task.description
        assert "JSON object" in task.expected_output
    
    @patch('agents.Crew')
    def test_extract_parameters_success(self, mock_crew_class):
        """Test successful parameter extraction."""
        # Mock the crew execution result
        mock_result = Mock()
        mock_result.raw = json.dumps({
            "project_name": "Factory Investment",
            "initial_investment": -100000,
            "period_list": [0, 1, 2, 3, 4, 5],
            "cf_list": [-100000, 30000, 30000, 30000, 30000, 30000]
        })
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = InformationExtractorAgent()
        project_description = "Invest $100,000 in a new factory that will generate $30,000 annually for 5 years"
        
        result = agent.extract_parameters(project_description)
        
        assert isinstance(result, FinancialParameters)
        assert result.project_name == "Factory Investment"
        assert result.initial_investment == -100000
        assert result.period_list == [0, 1, 2, 3, 4, 5]
        assert result.cf_list == [-100000, 30000, 30000, 30000, 30000, 30000]
    
    @patch('agents.Crew')
    def test_extract_parameters_with_json_markdown(self, mock_crew_class):
        """Test parameter extraction when result is wrapped in markdown JSON blocks."""
        # Mock the crew execution result with markdown formatting
        mock_result = Mock()
        mock_result.raw = '''```json
        {
            "project_name": "Solar Panel Project",
            "initial_investment": -50000,
            "period_list": [0, 1, 2, 3],
            "cf_list": [-50000, 15000, 20000, 25000]
        }
        ```'''
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = InformationExtractorAgent()
        project_description = "Solar panel installation costing $50,000"
        
        result = agent.extract_parameters(project_description)
        
        assert isinstance(result, FinancialParameters)
        assert result.project_name == "Solar Panel Project"
        assert result.initial_investment == -50000
        assert result.period_list == [0, 1, 2, 3]
        assert result.cf_list == [-50000, 15000, 20000, 25000]
    
    @patch('agents.Crew')
    def test_extract_parameters_missing_keys(self, mock_crew_class):
        """Test parameter extraction failure when required keys are missing."""
        # Mock the crew execution result with missing keys
        mock_result = Mock()
        mock_result.raw = json.dumps({
            "project_name": "Incomplete Project",
            "initial_investment": -10000
            # Missing period_list and cf_list
        })
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = InformationExtractorAgent()
        project_description = "Some project description"
        
        with pytest.raises(ValueError, match="Missing required parameters"):
            agent.extract_parameters(project_description)
    
    @patch('agents.Crew')
    def test_extract_parameters_invalid_json(self, mock_crew_class):
        """Test parameter extraction failure when result is not valid JSON."""
        # Mock the crew execution result with invalid JSON
        mock_result = Mock()
        mock_result.raw = "This is not valid JSON"
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = InformationExtractorAgent()
        project_description = "Some project description"
        
        with pytest.raises(ValueError, match="Failed to parse extraction result as JSON"):
            agent.extract_parameters(project_description)
    
    @patch('agents.Crew')
    def test_extract_parameters_crew_exception(self, mock_crew_class):
        """Test parameter extraction failure when crew execution fails."""
        # Mock the crew to raise an exception
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.side_effect = Exception("Crew execution failed")
        mock_crew_class.return_value = mock_crew_instance
        
        agent = InformationExtractorAgent()
        project_description = "Some project description"
        
        with pytest.raises(ValueError, match="Parameter extraction failed"):
            agent.extract_parameters(project_description)
    
    def test_create_information_extractor_factory(self):
        """Test the factory function for creating Information Extractor agent."""
        agent = create_information_extractor()
        
        assert isinstance(agent, InformationExtractorAgent)
        assert agent.agent is not None


class TestParameterExtractionScenarios:
    """Test cases for various project description scenarios."""
    
    @patch('agents.Crew')
    def test_simple_investment_scenario(self, mock_crew_class):
        """Test extraction from a simple investment scenario."""
        expected_result = {
            "project_name": "Equipment Purchase",
            "initial_investment": -25000,
            "period_list": [0, 1, 2, 3],
            "cf_list": [-25000, 8000, 10000, 12000]
        }
        
        mock_result = Mock()
        mock_result.raw = json.dumps(expected_result)
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = InformationExtractorAgent()
        description = "Purchase equipment for $25,000 that will save $8,000 in year 1, $10,000 in year 2, and $12,000 in year 3"
        
        result = agent.extract_parameters(description)
        
        assert result.project_name == "Equipment Purchase"
        assert result.initial_investment == -25000
        assert result.period_list == [0, 1, 2, 3]
        assert result.cf_list == [-25000, 8000, 10000, 12000]
    
    @patch('agents.Crew')
    def test_multi_year_project_scenario(self, mock_crew_class):
        """Test extraction from a multi-year project scenario."""
        expected_result = {
            "project_name": "Retail Store Expansion",
            "initial_investment": -200000,
            "period_list": [0, 1, 2, 3, 4, 5],
            "cf_list": [-200000, 40000, 50000, 60000, 70000, 80000]
        }
        
        mock_result = Mock()
        mock_result.raw = json.dumps(expected_result)
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = InformationExtractorAgent()
        description = """
        Expand retail store operations with an initial investment of $200,000.
        Expected annual cash flows: Year 1: $40,000, Year 2: $50,000, 
        Year 3: $60,000, Year 4: $70,000, Year 5: $80,000
        """
        
        result = agent.extract_parameters(description)
        
        assert result.project_name == "Retail Store Expansion"
        assert result.initial_investment == -200000
        assert result.period_list == [0, 1, 2, 3, 4, 5]
        assert result.cf_list == [-200000, 40000, 50000, 60000, 70000, 80000]
    
    @patch('agents.Crew')
    def test_project_with_immediate_cash_flow(self, mock_crew_class):
        """Test extraction from a project with immediate cash flow in period 0."""
        expected_result = {
            "project_name": "Software License Sale",
            "initial_investment": -10000,
            "period_list": [0, 1, 2],
            "cf_list": [-10000, 15000, 5000]
        }
        
        mock_result = Mock()
        mock_result.raw = json.dumps(expected_result)
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = InformationExtractorAgent()
        description = """
        Develop software for $10,000 upfront cost, sell license immediately for $15,000,
        then receive $5,000 in maintenance fees next year.
        """
        
        result = agent.extract_parameters(description)
        
        assert result.project_name == "Software License Sale"
        assert result.initial_investment == -10000
        assert result.period_list == [0, 1, 2]
        assert result.cf_list == [-10000, 15000, 5000]


class TestEvaluatorAgent:
    """Test cases for the Evaluator agent."""
    
    def test_evaluator_agent_initialization(self):
        """Test that the Evaluator agent is initialized correctly."""
        from agents import EvaluatorAgent
        
        agent = EvaluatorAgent()
        
        assert agent.agent is not None
        assert agent.agent.role == "Financial Analysis Specialist"
        assert "calculate npv and irr" in agent.agent.goal.lower()
        assert "expert in financial modeling" in agent.agent.backstory.lower()
        assert agent.agent.verbose == False
        assert agent.agent.allow_delegation == False
        assert len(agent.agent.tools) == 2  # NPV and IRR tools
    
    def test_create_evaluation_task(self):
        """Test that evaluation task is created with proper description."""
        from agents import EvaluatorAgent
        
        agent = EvaluatorAgent()
        financial_params = FinancialParameters(
            project_name="Test Project",
            initial_investment=-100000,
            period_list=[0, 1, 2, 3],
            cf_list=[-100000, 30000, 40000, 50000]
        )
        discount_rate = 0.10
        
        task = agent.create_evaluation_task(financial_params, discount_rate)
        
        assert task.agent == agent.agent
        assert "Test Project" in task.description
        assert "calculate_npv" in task.description
        assert "calculate_irr" in task.description
        assert str(discount_rate) in task.description
        assert "JSON object" in task.expected_output
    
    @patch('agents.Crew')
    def test_evaluate_project_success(self, mock_crew_class):
        """Test successful project evaluation."""
        from agents import EvaluatorAgent
        from models import EvaluationResults
        
        # Mock the crew execution result
        mock_result = Mock()
        mock_result.raw = json.dumps({
            "npv": 15432.10,
            "irr": 0.1234,
            "discount_rate": 0.10
        })
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = EvaluatorAgent()
        financial_params = FinancialParameters(
            project_name="Test Project",
            initial_investment=-100000,
            period_list=[0, 1, 2, 3],
            cf_list=[-100000, 30000, 40000, 50000]
        )
        discount_rate = 0.10
        
        result = agent.evaluate_project(financial_params, discount_rate)
        
        assert isinstance(result, EvaluationResults)
        assert result.npv == 15432.10
        assert result.irr == 0.1234
        assert result.discount_rate == 0.10
    
    @patch('agents.Crew')
    def test_evaluate_project_with_json_markdown(self, mock_crew_class):
        """Test project evaluation when result is wrapped in markdown JSON blocks."""
        from agents import EvaluatorAgent
        
        # Mock the crew execution result with markdown formatting
        mock_result = Mock()
        mock_result.raw = '''```json
        {
            "npv": -5000.50,
            "irr": 0.0850,
            "discount_rate": 0.12
        }
        ```'''
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = EvaluatorAgent()
        financial_params = FinancialParameters(
            project_name="Marginal Project",
            initial_investment=-50000,
            period_list=[0, 1, 2, 3],
            cf_list=[-50000, 15000, 18000, 20000]
        )
        discount_rate = 0.12
        
        result = agent.evaluate_project(financial_params, discount_rate)
        
        assert result.npv == -5000.50
        assert result.irr == 0.0850
        assert result.discount_rate == 0.12
    
    @patch('agents.Crew')
    def test_evaluate_project_missing_keys(self, mock_crew_class):
        """Test project evaluation failure when required keys are missing."""
        from agents import EvaluatorAgent
        
        # Mock the crew execution result with missing keys
        mock_result = Mock()
        mock_result.raw = json.dumps({
            "npv": 10000,
            # Missing irr and discount_rate
        })
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = EvaluatorAgent()
        financial_params = FinancialParameters(
            project_name="Incomplete Evaluation",
            initial_investment=-25000,
            period_list=[0, 1, 2],
            cf_list=[-25000, 15000, 12000]
        )
        discount_rate = 0.10
        
        with pytest.raises(ValueError, match="Missing required evaluation results"):
            agent.evaluate_project(financial_params, discount_rate)
    
    @patch('agents.Crew')
    def test_evaluate_project_invalid_json(self, mock_crew_class):
        """Test project evaluation failure when result is not valid JSON."""
        from agents import EvaluatorAgent
        
        # Mock the crew execution result with invalid JSON
        mock_result = Mock()
        mock_result.raw = "This is not valid JSON"
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = EvaluatorAgent()
        financial_params = FinancialParameters(
            project_name="Invalid Result Project",
            initial_investment=-30000,
            period_list=[0, 1, 2],
            cf_list=[-30000, 18000, 15000]
        )
        discount_rate = 0.10
        
        with pytest.raises(ValueError, match="Failed to parse evaluation result as JSON"):
            agent.evaluate_project(financial_params, discount_rate)
    
    @patch('agents.Crew')
    def test_evaluate_project_crew_exception(self, mock_crew_class):
        """Test project evaluation failure when crew execution fails."""
        from agents import EvaluatorAgent
        
        # Mock the crew to raise an exception
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.side_effect = Exception("Crew execution failed")
        mock_crew_class.return_value = mock_crew_instance
        
        agent = EvaluatorAgent()
        financial_params = FinancialParameters(
            project_name="Failed Evaluation Project",
            initial_investment=-40000,
            period_list=[0, 1, 2],
            cf_list=[-40000, 20000, 22000]
        )
        discount_rate = 0.10
        
        with pytest.raises(ValueError, match="Financial evaluation failed"):
            agent.evaluate_project(financial_params, discount_rate)
    
    def test_create_evaluator_factory(self):
        """Test the factory function for creating Evaluator agent."""
        from agents import create_evaluator
        
        agent = create_evaluator()
        
        from agents import EvaluatorAgent
        assert isinstance(agent, EvaluatorAgent)
        assert agent.agent is not None


class TestEvaluatorScenarios:
    """Test cases for various financial evaluation scenarios."""
    
    @patch('agents.Crew')
    def test_profitable_project_scenario(self, mock_crew_class):
        """Test evaluation of a profitable project with positive NPV."""
        from agents import EvaluatorAgent
        
        expected_result = {
            "npv": 25000.75,
            "irr": 0.1850,
            "discount_rate": 0.10
        }
        
        mock_result = Mock()
        mock_result.raw = json.dumps(expected_result)
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = EvaluatorAgent()
        financial_params = FinancialParameters(
            project_name="Profitable Equipment",
            initial_investment=-80000,
            period_list=[0, 1, 2, 3, 4],
            cf_list=[-80000, 25000, 30000, 35000, 40000]
        )
        discount_rate = 0.10
        
        result = agent.evaluate_project(financial_params, discount_rate)
        
        assert result.npv == 25000.75
        assert result.irr == 0.1850
        assert result.discount_rate == 0.10
    
    @patch('agents.Crew')
    def test_unprofitable_project_scenario(self, mock_crew_class):
        """Test evaluation of an unprofitable project with negative NPV."""
        from agents import EvaluatorAgent
        
        expected_result = {
            "npv": -12500.25,
            "irr": 0.0650,
            "discount_rate": 0.12
        }
        
        mock_result = Mock()
        mock_result.raw = json.dumps(expected_result)
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = EvaluatorAgent()
        financial_params = FinancialParameters(
            project_name="Unprofitable Venture",
            initial_investment=-100000,
            period_list=[0, 1, 2, 3],
            cf_list=[-100000, 20000, 25000, 30000]
        )
        discount_rate = 0.12
        
        result = agent.evaluate_project(financial_params, discount_rate)
        
        assert result.npv == -12500.25
        assert result.irr == 0.0650
        assert result.discount_rate == 0.12
    
    @patch('agents.Crew')
    def test_breakeven_project_scenario(self, mock_crew_class):
        """Test evaluation of a breakeven project with near-zero NPV."""
        from agents import EvaluatorAgent
        
        expected_result = {
            "npv": 0.15,
            "irr": 0.1001,
            "discount_rate": 0.10
        }
        
        mock_result = Mock()
        mock_result.raw = json.dumps(expected_result)
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = EvaluatorAgent()
        financial_params = FinancialParameters(
            project_name="Breakeven Project",
            initial_investment=-50000,
            period_list=[0, 1, 2],
            cf_list=[-50000, 27500, 27500]
        )
        discount_rate = 0.10
        
        result = agent.evaluate_project(financial_params, discount_rate)
        
        assert result.npv == 0.15
        assert result.irr == 0.1001
        assert result.discount_rate == 0.10
    
    @patch('agents.Crew')
    def test_high_discount_rate_scenario(self, mock_crew_class):
        """Test evaluation with a high discount rate affecting NPV."""
        from agents import EvaluatorAgent
        
        expected_result = {
            "npv": -8750.50,
            "irr": 0.1500,
            "discount_rate": 0.20
        }
        
        mock_result = Mock()
        mock_result.raw = json.dumps(expected_result)
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = EvaluatorAgent()
        financial_params = FinancialParameters(
            project_name="High Discount Rate Test",
            initial_investment=-60000,
            period_list=[0, 1, 2, 3],
            cf_list=[-60000, 25000, 25000, 25000]
        )
        discount_rate = 0.20  # High discount rate
        
        result = agent.evaluate_project(financial_params, discount_rate)
        
        assert result.npv == -8750.50
        assert result.irr == 0.1500
        assert result.discount_rate == 0.20


class TestDecisionMakerAgent:
    """Test cases for the Decision Maker agent."""
    
    def test_decision_maker_agent_initialization(self):
        """Test that the Decision Maker agent is initialized correctly."""
        from agents import DecisionMakerAgent
        
        agent = DecisionMakerAgent()
        
        assert agent.agent is not None
        assert agent.agent.role == "Investment Decision Specialist"
        assert "apply investment criteria" in agent.agent.goal.lower()
        assert "senior investment analyst" in agent.agent.backstory.lower()
        assert agent.agent.verbose == False
        assert agent.agent.allow_delegation == False
        assert len(agent.agent.tools) == 0  # No tools for decision making
    
    def test_create_decision_task(self):
        """Test that decision task is created with proper description."""
        from agents import DecisionMakerAgent
        from models import EvaluationResults
        
        agent = DecisionMakerAgent()
        financial_params = FinancialParameters(
            project_name="Test Decision Project",
            initial_investment=-50000,
            period_list=[0, 1, 2, 3],
            cf_list=[-50000, 20000, 25000, 30000]
        )
        evaluation_results = EvaluationResults(
            npv=15000.50,
            irr=0.1850,
            discount_rate=0.10
        )
        
        task = agent.create_decision_task(financial_params, evaluation_results)
        
        assert task.agent == agent.agent
        assert "Test Decision Project" in task.description
        assert "15000.5" in task.description
        assert "0.185" in task.description
        assert "0.1" in task.description
        assert "NPV CRITERIA" in task.description
        assert "IRR CRITERIA" in task.description
        assert "JSON object" in task.expected_output
    
    @patch('agents.Crew')
    def test_make_decision_approve_positive_npv(self, mock_crew_class):
        """Test decision making for a project with positive NPV (should be approved)."""
        from agents import DecisionMakerAgent
        from models import EvaluationResults, InvestmentDecision
        
        # Mock the crew execution result for approval
        mock_result = Mock()
        mock_result.raw = json.dumps({
            "recommendation": "APPROVE",
            "reasoning": "The project has a positive NPV of $15,000.50, indicating it will create value for the organization. The IRR of 18.50% exceeds the hurdle rate of 10.00%, confirming the project meets return requirements.",
            "npv_status": "Positive NPV of $15,000.50 indicates value creation",
            "irr_status": "IRR of 18.50% exceeds hurdle rate of 10.00%"
        })
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = DecisionMakerAgent()
        financial_params = FinancialParameters(
            project_name="Profitable Project",
            initial_investment=-50000,
            period_list=[0, 1, 2, 3],
            cf_list=[-50000, 20000, 25000, 30000]
        )
        evaluation_results = EvaluationResults(
            npv=15000.50,
            irr=0.1850,
            discount_rate=0.10
        )
        
        result = agent.make_decision(financial_params, evaluation_results)
        
        assert isinstance(result, InvestmentDecision)
        assert result.recommendation == "APPROVE"
        assert "positive npv" in result.reasoning.lower()
        assert "value creation" in result.npv_status.lower()
        assert "exceeds hurdle rate" in result.irr_status.lower()
        assert result.npv_value == 15000.50
        assert result.irr_value == 0.1850
    
    @patch('agents.Crew')
    def test_make_decision_reject_negative_npv(self, mock_crew_class):
        """Test decision making for a project with negative NPV (should be rejected)."""
        from agents import DecisionMakerAgent
        from models import EvaluationResults, InvestmentDecision
        
        # Mock the crew execution result for rejection
        mock_result = Mock()
        mock_result.raw = json.dumps({
            "recommendation": "REJECT",
            "reasoning": "The project has a negative NPV of -$8,500.25, indicating it will destroy value for the organization. Although the IRR of 8.50% is positive, it falls below the hurdle rate of 12.00%.",
            "npv_status": "Negative NPV of -$8,500.25 indicates value destruction",
            "irr_status": "IRR of 8.50% is below hurdle rate of 12.00%"
        })
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = DecisionMakerAgent()
        financial_params = FinancialParameters(
            project_name="Unprofitable Project",
            initial_investment=-75000,
            period_list=[0, 1, 2, 3],
            cf_list=[-75000, 20000, 22000, 24000]
        )
        evaluation_results = EvaluationResults(
            npv=-8500.25,
            irr=0.0850,
            discount_rate=0.12
        )
        
        result = agent.make_decision(financial_params, evaluation_results)
        
        assert isinstance(result, InvestmentDecision)
        assert result.recommendation == "REJECT"
        assert "negative npv" in result.reasoning.lower()
        assert "value destruction" in result.npv_status.lower()
        assert "below hurdle rate" in result.irr_status.lower()
        assert result.npv_value == -8500.25
        assert result.irr_value == 0.0850
    
    @patch('agents.Crew')
    def test_make_decision_approve_marginal_positive_npv(self, mock_crew_class):
        """Test decision making for a project with small positive NPV."""
        from agents import DecisionMakerAgent
        from models import EvaluationResults, InvestmentDecision
        
        # Mock the crew execution result for marginal approval
        mock_result = Mock()
        mock_result.raw = json.dumps({
            "recommendation": "APPROVE",
            "reasoning": "The project has a small but positive NPV of $125.75, indicating marginal value creation. The IRR of 10.25% slightly exceeds the hurdle rate of 10.00%, meeting minimum return requirements.",
            "npv_status": "Small positive NPV of $125.75 indicates marginal value creation",
            "irr_status": "IRR of 10.25% slightly exceeds hurdle rate of 10.00%"
        })
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = DecisionMakerAgent()
        financial_params = FinancialParameters(
            project_name="Marginal Project",
            initial_investment=-30000,
            period_list=[0, 1, 2],
            cf_list=[-30000, 16500, 16500]
        )
        evaluation_results = EvaluationResults(
            npv=125.75,
            irr=0.1025,
            discount_rate=0.10
        )
        
        result = agent.make_decision(financial_params, evaluation_results)
        
        assert isinstance(result, InvestmentDecision)
        assert result.recommendation == "APPROVE"
        assert "positive npv" in result.reasoning.lower()
        assert result.npv_value == 125.75
        assert result.irr_value == 0.1025
    
    @patch('agents.Crew')
    def test_make_decision_with_json_markdown(self, mock_crew_class):
        """Test decision making when result is wrapped in markdown JSON blocks."""
        from agents import DecisionMakerAgent
        from models import EvaluationResults
        
        # Mock the crew execution result with markdown formatting
        mock_result = Mock()
        mock_result.raw = '''```json
        {
            "recommendation": "REJECT",
            "reasoning": "Zero NPV indicates the project will neither create nor destroy value, but given the risk and opportunity cost, rejection is recommended.",
            "npv_status": "Zero NPV indicates breakeven project",
            "irr_status": "IRR equals hurdle rate at 10.00%"
        }
        ```'''
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = DecisionMakerAgent()
        financial_params = FinancialParameters(
            project_name="Breakeven Project",
            initial_investment=-40000,
            period_list=[0, 1, 2],
            cf_list=[-40000, 22000, 22000]
        )
        evaluation_results = EvaluationResults(
            npv=0.0,
            irr=0.10,
            discount_rate=0.10
        )
        
        result = agent.make_decision(financial_params, evaluation_results)
        
        assert result.recommendation == "REJECT"
        assert "zero npv" in result.reasoning.lower()
        assert "breakeven" in result.npv_status.lower()
        assert result.npv_value == 0.0
        assert result.irr_value == 0.10
    
    @patch('agents.Crew')
    def test_make_decision_missing_keys(self, mock_crew_class):
        """Test decision making failure when required keys are missing."""
        from agents import DecisionMakerAgent
        from models import EvaluationResults
        
        # Mock the crew execution result with missing keys
        mock_result = Mock()
        mock_result.raw = json.dumps({
            "recommendation": "APPROVE",
            "reasoning": "Good project"
            # Missing npv_status and irr_status
        })
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = DecisionMakerAgent()
        financial_params = FinancialParameters(
            project_name="Incomplete Decision",
            initial_investment=-25000,
            period_list=[0, 1, 2],
            cf_list=[-25000, 15000, 12000]
        )
        evaluation_results = EvaluationResults(
            npv=5000.0,
            irr=0.15,
            discount_rate=0.10
        )
        
        with pytest.raises(ValueError, match="Missing required decision results"):
            agent.make_decision(financial_params, evaluation_results)
    
    @patch('agents.Crew')
    def test_make_decision_invalid_recommendation(self, mock_crew_class):
        """Test decision making failure when recommendation is invalid."""
        from agents import DecisionMakerAgent
        from models import EvaluationResults
        
        # Mock the crew execution result with invalid recommendation
        mock_result = Mock()
        mock_result.raw = json.dumps({
            "recommendation": "MAYBE",  # Invalid recommendation
            "reasoning": "Uncertain about this project",
            "npv_status": "Positive NPV",
            "irr_status": "Good IRR"
        })
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = DecisionMakerAgent()
        financial_params = FinancialParameters(
            project_name="Invalid Decision Project",
            initial_investment=-30000,
            period_list=[0, 1, 2],
            cf_list=[-30000, 18000, 15000]
        )
        evaluation_results = EvaluationResults(
            npv=2000.0,
            irr=0.12,
            discount_rate=0.10
        )
        
        with pytest.raises(ValueError, match="Invalid recommendation"):
            agent.make_decision(financial_params, evaluation_results)
    
    @patch('agents.Crew')
    def test_make_decision_invalid_json(self, mock_crew_class):
        """Test decision making failure when result is not valid JSON."""
        from agents import DecisionMakerAgent
        from models import EvaluationResults
        
        # Mock the crew execution result with invalid JSON
        mock_result = Mock()
        mock_result.raw = "This is not valid JSON"
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = DecisionMakerAgent()
        financial_params = FinancialParameters(
            project_name="Invalid JSON Project",
            initial_investment=-35000,
            period_list=[0, 1, 2],
            cf_list=[-35000, 20000, 18000]
        )
        evaluation_results = EvaluationResults(
            npv=1500.0,
            irr=0.11,
            discount_rate=0.10
        )
        
        with pytest.raises(ValueError, match="Failed to parse decision result as JSON"):
            agent.make_decision(financial_params, evaluation_results)
    
    @patch('agents.Crew')
    def test_make_decision_crew_exception(self, mock_crew_class):
        """Test decision making failure when crew execution fails."""
        from agents import DecisionMakerAgent
        from models import EvaluationResults
        
        # Mock the crew to raise an exception
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.side_effect = Exception("Crew execution failed")
        mock_crew_class.return_value = mock_crew_instance
        
        agent = DecisionMakerAgent()
        financial_params = FinancialParameters(
            project_name="Failed Decision Project",
            initial_investment=-45000,
            period_list=[0, 1, 2],
            cf_list=[-45000, 25000, 23000]
        )
        evaluation_results = EvaluationResults(
            npv=3000.0,
            irr=0.13,
            discount_rate=0.10
        )
        
        with pytest.raises(ValueError, match="Investment decision making failed"):
            agent.make_decision(financial_params, evaluation_results)
    
    def test_create_decision_maker_factory(self):
        """Test the factory function for creating Decision Maker agent."""
        from agents import create_decision_maker
        
        agent = create_decision_maker()
        
        from agents import DecisionMakerAgent
        assert isinstance(agent, DecisionMakerAgent)
        assert agent.agent is not None


class TestDecisionMakerScenarios:
    """Test cases for various investment decision scenarios."""
    
    @patch('agents.Crew')
    def test_high_npv_high_irr_scenario(self, mock_crew_class):
        """Test decision for a highly profitable project."""
        from agents import DecisionMakerAgent
        from models import EvaluationResults
        
        expected_result = {
            "recommendation": "APPROVE",
            "reasoning": "Excellent investment opportunity with high NPV of $45,000.00 and IRR of 25.50% significantly exceeding the hurdle rate of 10.00%.",
            "npv_status": "High positive NPV of $45,000.00 indicates strong value creation",
            "irr_status": "IRR of 25.50% significantly exceeds hurdle rate of 10.00%"
        }
        
        mock_result = Mock()
        mock_result.raw = json.dumps(expected_result)
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = DecisionMakerAgent()
        financial_params = FinancialParameters(
            project_name="High Return Project",
            initial_investment=-100000,
            period_list=[0, 1, 2, 3, 4],
            cf_list=[-100000, 40000, 45000, 50000, 55000]
        )
        evaluation_results = EvaluationResults(
            npv=45000.00,
            irr=0.2550,
            discount_rate=0.10
        )
        
        result = agent.make_decision(financial_params, evaluation_results)
        
        assert result.recommendation == "APPROVE"
        assert "excellent investment" in result.reasoning.lower()
        assert "strong value creation" in result.npv_status.lower()
        assert "significantly exceeds" in result.irr_status.lower()
    
    @patch('agents.Crew')
    def test_low_npv_low_irr_scenario(self, mock_crew_class):
        """Test decision for a poor investment project."""
        from agents import DecisionMakerAgent
        from models import EvaluationResults
        
        expected_result = {
            "recommendation": "REJECT",
            "reasoning": "Poor investment with negative NPV of -$15,000.00 and low IRR of 5.50% well below the hurdle rate of 12.00%.",
            "npv_status": "Negative NPV of -$15,000.00 indicates value destruction",
            "irr_status": "IRR of 5.50% is well below hurdle rate of 12.00%"
        }
        
        mock_result = Mock()
        mock_result.raw = json.dumps(expected_result)
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = DecisionMakerAgent()
        financial_params = FinancialParameters(
            project_name="Poor Investment",
            initial_investment=-80000,
            period_list=[0, 1, 2, 3],
            cf_list=[-80000, 20000, 22000, 24000]
        )
        evaluation_results = EvaluationResults(
            npv=-15000.00,
            irr=0.0550,
            discount_rate=0.12
        )
        
        result = agent.make_decision(financial_params, evaluation_results)
        
        assert result.recommendation == "REJECT"
        assert "poor investment" in result.reasoning.lower()
        assert "value destruction" in result.npv_status.lower()
        assert "well below" in result.irr_status.lower()
    
    @patch('agents.Crew')
    def test_positive_npv_low_irr_scenario(self, mock_crew_class):
        """Test decision for a project with positive NPV but low IRR."""
        from agents import DecisionMakerAgent
        from models import EvaluationResults
        
        expected_result = {
            "recommendation": "APPROVE",
            "reasoning": "Despite low IRR of 8.00% below hurdle rate of 10.00%, the positive NPV of $2,500.00 indicates value creation and warrants approval.",
            "npv_status": "Positive NPV of $2,500.00 indicates value creation",
            "irr_status": "IRR of 8.00% is below hurdle rate of 10.00%"
        }
        
        mock_result = Mock()
        mock_result.raw = json.dumps(expected_result)
        
        mock_crew_instance = Mock()
        mock_crew_instance.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew_instance
        
        agent = DecisionMakerAgent()
        financial_params = FinancialParameters(
            project_name="Mixed Signals Project",
            initial_investment=-60000,
            period_list=[0, 1, 2, 3, 4, 5],
            cf_list=[-60000, 15000, 15000, 15000, 15000, 15000]
        )
        evaluation_results = EvaluationResults(
            npv=2500.00,
            irr=0.0800,
            discount_rate=0.10
        )
        
        result = agent.make_decision(financial_params, evaluation_results)
        
        assert result.recommendation == "APPROVE"
        assert "positive npv" in result.reasoning.lower()
        assert "value creation" in result.npv_status.lower()
        assert "below hurdle rate" in result.irr_status.lower()


class TestProjectPrioritization:
    """Test cases for project prioritization functionality."""
    
    def test_prioritize_projects_by_npv(self):
        """Test that projects are prioritized by highest NPV first."""
        from agents import prioritize_projects
        from models import EvaluationResults, InvestmentDecision
        
        # Create test projects with different NPVs
        project1 = (
            FinancialParameters("Project A", -50000, [0, 1, 2], [-50000, 30000, 35000]),
            EvaluationResults(5000.0, 0.12, 0.10),
            InvestmentDecision("APPROVE", "Good project", "Positive NPV", "Good IRR", 5000.0, 0.12)
        )
        
        project2 = (
            FinancialParameters("Project B", -40000, [0, 1, 2], [-40000, 25000, 30000]),
            EvaluationResults(10000.0, 0.15, 0.10),
            InvestmentDecision("APPROVE", "Better project", "Higher NPV", "Better IRR", 10000.0, 0.15)
        )
        
        project3 = (
            FinancialParameters("Project C", -30000, [0, 1, 2], [-30000, 20000, 22000]),
            EvaluationResults(2000.0, 0.11, 0.10),
            InvestmentDecision("APPROVE", "Marginal project", "Small NPV", "Low IRR", 2000.0, 0.11)
        )
        
        projects = [project1, project2, project3]
        prioritized = prioritize_projects(projects)
        
        # Should be ordered by NPV: Project B (10000), Project A (5000), Project C (2000)
        assert len(prioritized) == 3
        assert prioritized[0][0].project_name == "Project B"
        assert prioritized[1][0].project_name == "Project A"
        assert prioritized[2][0].project_name == "Project C"
    
    def test_prioritize_projects_by_capital_investment_tiebreaker(self):
        """Test that projects with same NPV are prioritized by lowest capital investment."""
        from agents import prioritize_projects
        from models import EvaluationResults, InvestmentDecision
        
        # Create test projects with same NPV but different capital investments
        project1 = (
            FinancialParameters("High Capital", -100000, [0, 1, 2], [-100000, 60000, 65000]),
            EvaluationResults(5000.0, 0.12, 0.10),
            InvestmentDecision("APPROVE", "High capital project", "Same NPV", "Good IRR", 5000.0, 0.12)
        )
        
        project2 = (
            FinancialParameters("Low Capital", -50000, [0, 1, 2], [-50000, 30000, 32500]),
            EvaluationResults(5000.0, 0.15, 0.10),
            InvestmentDecision("APPROVE", "Low capital project", "Same NPV", "Better IRR", 5000.0, 0.15)
        )
        
        projects = [project1, project2]
        prioritized = prioritize_projects(projects)
        
        # Should prioritize lower capital investment (less negative initial_investment)
        assert len(prioritized) == 2
        assert prioritized[0][0].project_name == "Low Capital"
        assert prioritized[1][0].project_name == "High Capital"
    
    def test_prioritize_projects_filters_rejected(self):
        """Test that rejected projects are filtered out of prioritization."""
        from agents import prioritize_projects
        from models import EvaluationResults, InvestmentDecision
        
        # Create mix of approved and rejected projects
        approved_project = (
            FinancialParameters("Good Project", -50000, [0, 1, 2], [-50000, 30000, 35000]),
            EvaluationResults(5000.0, 0.12, 0.10),
            InvestmentDecision("APPROVE", "Good project", "Positive NPV", "Good IRR", 5000.0, 0.12)
        )
        
        rejected_project = (
            FinancialParameters("Bad Project", -60000, [0, 1, 2], [-60000, 20000, 25000]),
            EvaluationResults(-8000.0, 0.08, 0.10),
            InvestmentDecision("REJECT", "Bad project", "Negative NPV", "Low IRR", -8000.0, 0.08)
        )
        
        projects = [approved_project, rejected_project]
        prioritized = prioritize_projects(projects)
        
        # Should only include approved projects
        assert len(prioritized) == 1
        assert prioritized[0][0].project_name == "Good Project"
    
    def test_prioritize_projects_empty_list(self):
        """Test prioritization with empty project list."""
        from agents import prioritize_projects
        
        projects = []
        prioritized = prioritize_projects(projects)
        
        assert len(prioritized) == 0
        assert prioritized == []
    
    def test_prioritize_projects_all_rejected(self):
        """Test prioritization when all projects are rejected."""
        from agents import prioritize_projects
        from models import EvaluationResults, InvestmentDecision
        
        # Create only rejected projects
        rejected_project1 = (
            FinancialParameters("Bad Project 1", -50000, [0, 1, 2], [-50000, 15000, 20000]),
            EvaluationResults(-10000.0, 0.06, 0.10),
            InvestmentDecision("REJECT", "Poor returns", "Negative NPV", "Low IRR", -10000.0, 0.06)
        )
        
        rejected_project2 = (
            FinancialParameters("Bad Project 2", -40000, [0, 1, 2], [-40000, 12000, 18000]),
            EvaluationResults(-5000.0, 0.07, 0.10),
            InvestmentDecision("REJECT", "Insufficient returns", "Negative NPV", "Low IRR", -5000.0, 0.07)
        )
        
        projects = [rejected_project1, rejected_project2]
        prioritized = prioritize_projects(projects)
        
        # Should return empty list since all projects are rejected
        assert len(prioritized) == 0
        assert prioritized == []
    
    def test_prioritize_projects_complex_scenario(self):
        """Test prioritization with a complex mix of projects."""
        from agents import prioritize_projects
        from models import EvaluationResults, InvestmentDecision
        
        # Create a complex scenario with multiple projects
        projects = [
            # High NPV, high capital
            (
                FinancialParameters("Enterprise System", -200000, [0, 1, 2, 3], [-200000, 80000, 90000, 100000]),
                EvaluationResults(25000.0, 0.18, 0.10),
                InvestmentDecision("APPROVE", "High value project", "High NPV", "Excellent IRR", 25000.0, 0.18)
            ),
            # Medium NPV, low capital
            (
                FinancialParameters("Small Upgrade", -30000, [0, 1, 2], [-30000, 18000, 20000]),
                EvaluationResults(3000.0, 0.14, 0.10),
                InvestmentDecision("APPROVE", "Efficient project", "Good NPV", "Good IRR", 3000.0, 0.14)
            ),
            # Rejected project
            (
                FinancialParameters("Failed Venture", -80000, [0, 1, 2], [-80000, 25000, 30000]),
                EvaluationResults(-12000.0, 0.05, 0.10),
                InvestmentDecision("REJECT", "Poor investment", "Negative NPV", "Low IRR", -12000.0, 0.05)
            ),
            # Same NPV as Small Upgrade but higher capital
            (
                FinancialParameters("Medium Project", -60000, [0, 1, 2], [-60000, 35000, 40000]),
                EvaluationResults(3000.0, 0.13, 0.10),
                InvestmentDecision("APPROVE", "Same NPV project", "Good NPV", "Good IRR", 3000.0, 0.13)
            )
        ]
        
        prioritized = prioritize_projects(projects)
        
        # Should be: Enterprise System (highest NPV), Small Upgrade (lower capital), Medium Project (higher capital)
        assert len(prioritized) == 3
        assert prioritized[0][0].project_name == "Enterprise System"
        assert prioritized[1][0].project_name == "Small Upgrade"
        assert prioritized[2][0].project_name == "Medium Project"


if __name__ == "__main__":
    pytest.main([__file__])