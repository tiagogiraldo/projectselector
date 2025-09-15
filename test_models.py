"""
Unit tests for data models in the AI Investment Evaluator system.
"""

import pytest
import os
from models import ProjectInput, FinancialParameters, EvaluationResults, InvestmentDecision, Config


class TestProjectInput:
    """Test cases for ProjectInput data model."""
    
    def test_valid_project_input(self):
        """Test creating a valid ProjectInput instance."""
        project = ProjectInput(
            description="Build a new factory with expected returns",
            discount_rate=0.12
        )
        
        assert project.description == "Build a new factory with expected returns"
        assert project.discount_rate == 0.12
    
    def test_default_discount_rate(self):
        """Test ProjectInput with default discount rate."""
        project = ProjectInput(description="Test project")
        
        assert project.discount_rate == 0.10
    
    def test_invalid_description_type(self):
        """Test validation with non-string description."""
        with pytest.raises(ValueError, match="description must be a string"):
            ProjectInput(description=123)
    
    def test_empty_description(self):
        """Test validation with empty description."""
        with pytest.raises(ValueError, match="description cannot be empty"):
            ProjectInput(description="")
        
        with pytest.raises(ValueError, match="description cannot be empty"):
            ProjectInput(description="   ")
    
    def test_invalid_discount_rate_type(self):
        """Test validation with non-numeric discount rate."""
        with pytest.raises(ValueError, match="discount_rate must be numeric"):
            ProjectInput(description="Test", discount_rate="invalid")
    
    def test_extreme_discount_rate(self):
        """Test validation with extreme discount rate."""
        with pytest.raises(ValueError, match="cannot be less than -100%"):
            ProjectInput(description="Test", discount_rate=-1.5)
    
    def test_discount_rate_conversion(self):
        """Test that discount rate is converted to float."""
        project = ProjectInput(description="Test", discount_rate=10)  # int
        assert isinstance(project.discount_rate, float)
        assert project.discount_rate == 10.0


class TestFinancialParameters:
    """Test cases for FinancialParameters data model."""
    
    def test_valid_financial_parameters(self):
        """Test creating valid FinancialParameters instance."""
        params = FinancialParameters(
            project_name="Factory Project",
            initial_investment=-1000.0,
            period_list=[0, 1, 2],
            cf_list=[-1000.0, 600.0, 600.0]
        )
        
        assert params.project_name == "Factory Project"
        assert params.initial_investment == -1000.0
        assert params.period_list == [0, 1, 2]
        assert params.cf_list == [-1000.0, 600.0, 600.0]
    
    def test_type_conversion(self):
        """Test that numeric values are converted to proper types."""
        params = FinancialParameters(
            project_name="Test",
            initial_investment=-1000,  # int
            period_list=[0, 1.0, 2],  # mixed int/float
            cf_list=[-1000, 600.5, 600]  # mixed int/float
        )
        
        assert isinstance(params.initial_investment, float)
        assert all(isinstance(p, int) for p in params.period_list)
        assert all(isinstance(cf, float) for cf in params.cf_list)
    
    def test_invalid_project_name_type(self):
        """Test validation with non-string project name."""
        with pytest.raises(ValueError, match="project_name must be a string"):
            FinancialParameters(
                project_name=123,
                initial_investment=-1000,
                period_list=[0, 1],
                cf_list=[-1000, 600]
            )
    
    def test_empty_project_name(self):
        """Test validation with empty project name."""
        with pytest.raises(ValueError, match="project_name cannot be empty"):
            FinancialParameters(
                project_name="",
                initial_investment=-1000,
                period_list=[0, 1],
                cf_list=[-1000, 600]
            )
    
    def test_invalid_initial_investment_type(self):
        """Test validation with non-numeric initial investment."""
        with pytest.raises(ValueError, match="initial_investment must be numeric"):
            FinancialParameters(
                project_name="Test",
                initial_investment="invalid",
                period_list=[0, 1],
                cf_list=[-1000, 600]
            )
    
    def test_invalid_list_types(self):
        """Test validation with non-list period_list or cf_list."""
        with pytest.raises(ValueError, match="period_list must be a list"):
            FinancialParameters(
                project_name="Test",
                initial_investment=-1000,
                period_list="not a list",
                cf_list=[-1000, 600]
            )
        
        with pytest.raises(ValueError, match="cf_list must be a list"):
            FinancialParameters(
                project_name="Test",
                initial_investment=-1000,
                period_list=[0, 1],
                cf_list="not a list"
            )
    
    def test_length_mismatch(self):
        """Test validation with mismatched list lengths."""
        with pytest.raises(ValueError, match="Length mismatch"):
            FinancialParameters(
                project_name="Test",
                initial_investment=-1000,
                period_list=[0, 1, 2],
                cf_list=[-1000, 600]  # shorter list
            )
    
    def test_empty_lists(self):
        """Test validation with empty lists."""
        with pytest.raises(ValueError, match="cannot be empty"):
            FinancialParameters(
                project_name="Test",
                initial_investment=-1000,
                period_list=[],
                cf_list=[]
            )
    
    def test_non_numeric_periods(self):
        """Test validation with non-numeric periods."""
        with pytest.raises(ValueError, match="All periods must be numeric"):
            FinancialParameters(
                project_name="Test",
                initial_investment=-1000,
                period_list=[0, "invalid"],
                cf_list=[-1000, 600]
            )
    
    def test_non_numeric_cash_flows(self):
        """Test validation with non-numeric cash flows."""
        with pytest.raises(ValueError, match="All cash flows must be numeric"):
            FinancialParameters(
                project_name="Test",
                initial_investment=-1000,
                period_list=[0, 1],
                cf_list=[-1000, "invalid"]
            )


class TestEvaluationResults:
    """Test cases for EvaluationResults data model."""
    
    def test_valid_evaluation_results(self):
        """Test creating valid EvaluationResults instance."""
        results = EvaluationResults(
            npv=150.25,
            irr=0.15,
            discount_rate=0.10
        )
        
        assert results.npv == 150.25
        assert results.irr == 0.15
        assert results.discount_rate == 0.10
    
    def test_type_conversion(self):
        """Test that values are converted to float."""
        results = EvaluationResults(
            npv=150,  # int
            irr=15,   # int (will be converted to 15.0, not 0.15)
            discount_rate=10  # int
        )
        
        assert isinstance(results.npv, float)
        assert isinstance(results.irr, float)
        assert isinstance(results.discount_rate, float)
    
    def test_invalid_npv_type(self):
        """Test validation with non-numeric NPV."""
        with pytest.raises(ValueError, match="npv must be numeric"):
            EvaluationResults(npv="invalid", irr=0.15, discount_rate=0.10)
    
    def test_invalid_irr_type(self):
        """Test validation with non-numeric IRR."""
        with pytest.raises(ValueError, match="irr must be numeric"):
            EvaluationResults(npv=150, irr="invalid", discount_rate=0.10)
    
    def test_invalid_discount_rate_type(self):
        """Test validation with non-numeric discount rate."""
        with pytest.raises(ValueError, match="discount_rate must be numeric"):
            EvaluationResults(npv=150, irr=0.15, discount_rate="invalid")
    
    def test_extreme_discount_rate(self):
        """Test validation with extreme discount rate."""
        with pytest.raises(ValueError, match="cannot be less than -100%"):
            EvaluationResults(npv=150, irr=0.15, discount_rate=-1.5)


class TestInvestmentDecision:
    """Test cases for InvestmentDecision data model."""
    
    def test_valid_investment_decision_approve(self):
        """Test creating valid InvestmentDecision with APPROVE recommendation."""
        decision = InvestmentDecision(
            recommendation="APPROVE",
            reasoning="NPV is positive and IRR exceeds hurdle rate",
            npv_status="Positive NPV of $150.25",
            irr_status="IRR of 15% exceeds hurdle rate of 10%",
            npv_value=150.25,
            irr_value=0.15
        )
        
        assert decision.recommendation == "APPROVE"
        assert decision.reasoning == "NPV is positive and IRR exceeds hurdle rate"
        assert decision.npv_value == 150.25
        assert decision.irr_value == 0.15
    
    def test_valid_investment_decision_reject(self):
        """Test creating valid InvestmentDecision with REJECT recommendation."""
        decision = InvestmentDecision(
            recommendation="REJECT",
            reasoning="NPV is negative",
            npv_status="Negative NPV of -$50.00",
            irr_status="IRR of 8% below hurdle rate of 10%",
            npv_value=-50.0,
            irr_value=0.08
        )
        
        assert decision.recommendation == "REJECT"
        assert decision.npv_value == -50.0
    
    def test_invalid_recommendation_type(self):
        """Test validation with non-string recommendation."""
        with pytest.raises(ValueError, match="recommendation must be a string"):
            InvestmentDecision(
                recommendation=123,
                reasoning="Test",
                npv_status="Test",
                irr_status="Test",
                npv_value=100,
                irr_value=0.1
            )
    
    def test_invalid_recommendation_value(self):
        """Test validation with invalid recommendation value."""
        with pytest.raises(ValueError, match="must be either 'APPROVE' or 'REJECT'"):
            InvestmentDecision(
                recommendation="MAYBE",
                reasoning="Test",
                npv_status="Test",
                irr_status="Test",
                npv_value=100,
                irr_value=0.1
            )
    
    def test_invalid_reasoning_type(self):
        """Test validation with non-string reasoning."""
        with pytest.raises(ValueError, match="reasoning must be a string"):
            InvestmentDecision(
                recommendation="APPROVE",
                reasoning=123,
                npv_status="Test",
                irr_status="Test",
                npv_value=100,
                irr_value=0.1
            )
    
    def test_empty_reasoning(self):
        """Test validation with empty reasoning."""
        with pytest.raises(ValueError, match="reasoning cannot be empty"):
            InvestmentDecision(
                recommendation="APPROVE",
                reasoning="",
                npv_status="Test",
                irr_status="Test",
                npv_value=100,
                irr_value=0.1
            )
    
    def test_invalid_status_types(self):
        """Test validation with non-string status fields."""
        with pytest.raises(ValueError, match="npv_status must be a string"):
            InvestmentDecision(
                recommendation="APPROVE",
                reasoning="Test",
                npv_status=123,
                irr_status="Test",
                npv_value=100,
                irr_value=0.1
            )
        
        with pytest.raises(ValueError, match="irr_status must be a string"):
            InvestmentDecision(
                recommendation="APPROVE",
                reasoning="Test",
                npv_status="Test",
                irr_status=123,
                npv_value=100,
                irr_value=0.1
            )
    
    def test_empty_status_fields(self):
        """Test validation with empty status fields."""
        with pytest.raises(ValueError, match="npv_status cannot be empty"):
            InvestmentDecision(
                recommendation="APPROVE",
                reasoning="Test",
                npv_status="",
                irr_status="Test",
                npv_value=100,
                irr_value=0.1
            )
    
    def test_invalid_value_types(self):
        """Test validation with non-numeric value fields."""
        with pytest.raises(ValueError, match="npv_value must be numeric"):
            InvestmentDecision(
                recommendation="APPROVE",
                reasoning="Test",
                npv_status="Test",
                irr_status="Test",
                npv_value="invalid",
                irr_value=0.1
            )
        
        with pytest.raises(ValueError, match="irr_value must be numeric"):
            InvestmentDecision(
                recommendation="APPROVE",
                reasoning="Test",
                npv_status="Test",
                irr_status="Test",
                npv_value=100,
                irr_value="invalid"
            )
    
    def test_value_type_conversion(self):
        """Test that numeric values are converted to float."""
        decision = InvestmentDecision(
            recommendation="APPROVE",
            reasoning="Test",
            npv_status="Test",
            irr_status="Test",
            npv_value=100,  # int
            irr_value=15    # int
        )
        
        assert isinstance(decision.npv_value, float)
        assert isinstance(decision.irr_value, float)


class TestConfig:
    """Test cases for Config class."""
    
    def test_default_discount_rate(self):
        """Test getting default discount rate when no environment variable is set."""
        # Ensure environment variable is not set
        if 'DISCOUNT_RATE' in os.environ:
            del os.environ['DISCOUNT_RATE']
        
        rate = Config.get_discount_rate()
        assert rate == 0.10
    
    def test_environment_variable_discount_rate(self):
        """Test getting discount rate from environment variable."""
        os.environ['DISCOUNT_RATE'] = '0.15'
        
        try:
            rate = Config.get_discount_rate()
            assert rate == 0.15
        finally:
            del os.environ['DISCOUNT_RATE']
    
    def test_invalid_environment_variable(self):
        """Test handling of invalid environment variable value."""
        os.environ['DISCOUNT_RATE'] = 'invalid'
        
        try:
            with pytest.raises(ValueError, match="Invalid DISCOUNT_RATE environment variable"):
                Config.get_discount_rate()
        finally:
            del os.environ['DISCOUNT_RATE']
    
    def test_extreme_environment_variable(self):
        """Test handling of extreme environment variable value."""
        os.environ['DISCOUNT_RATE'] = '-1.5'
        
        try:
            with pytest.raises(ValueError, match="DISCOUNT_RATE cannot be less than -100%"):
                Config.get_discount_rate()
        finally:
            del os.environ['DISCOUNT_RATE']
    
    def test_validate_discount_rate_valid(self):
        """Test validation of valid discount rate."""
        rate = Config.validate_discount_rate(0.12)
        assert rate == 0.12
        assert isinstance(rate, float)
    
    def test_validate_discount_rate_conversion(self):
        """Test validation converts int to float."""
        rate = Config.validate_discount_rate(12)
        assert rate == 12.0
        assert isinstance(rate, float)
    
    def test_validate_discount_rate_invalid_type(self):
        """Test validation with invalid type."""
        with pytest.raises(ValueError, match="discount_rate must be numeric"):
            Config.validate_discount_rate("invalid")
    
    def test_validate_discount_rate_extreme(self):
        """Test validation with extreme value."""
        with pytest.raises(ValueError, match="cannot be less than -100%"):
            Config.validate_discount_rate(-1.5)