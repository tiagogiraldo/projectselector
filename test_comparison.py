#!/usr/bin/env python3
"""
Unit tests for comparison functionality.
"""

import pytest
from comparison import ComparisonDetector, AlternativeExtractor, ComparisonResult, compare_alternatives
from models import FinancialParameters, EvaluationResults, InvestmentDecision


class TestComparisonDetector:
    """Test cases for ComparisonDetector class."""
    
    def test_is_comparison_scenario_photocopier(self):
        """Test detection of photocopier comparison scenario."""
        description = '''Lethbridge Community College is considering purchasing new industrial photocopier equipment and has narrowed the choices down to two comparable Xerox and Canon machines. The Xerox machine can be acquired for $81,900 today and is expected to have a life of four years with savings of $31,000 in labour and materials each year. A $10,000 maintenance package is expected to be purchased at the beginning of year three, and the machine can be sold for $16,000 after the four years. The Canon machine retails for $74,800 and is forecasted to save $26,000 in labour and materials each year. A $4,000 maintenance procedure is needed at the beginning of both years three and four. The salvage value of the machine is estimated at $11,750. The cost of capital is 11%. Which machine should be purchased, and how much money will it save over the alternative?'''
        
        assert ComparisonDetector.is_comparison_scenario(description) == True
    
    def test_is_comparison_scenario_single_project(self):
        """Test detection with single project (should return False)."""
        description = "A factory expansion costing $100,000 that will generate $30,000 annually for 5 years."
        
        assert ComparisonDetector.is_comparison_scenario(description) == False
    
    def test_is_comparison_scenario_vs_pattern(self):
        """Test detection with 'vs' pattern."""
        description = "Should we choose Project A vs Project B? Project A costs $50,000 and Project B costs $60,000."
        
        assert ComparisonDetector.is_comparison_scenario(description) == True
    
    def test_is_comparison_scenario_versus_pattern(self):
        """Test detection with 'versus' pattern."""
        description = "Comparing Option X versus Option Y for our investment."
        
        assert ComparisonDetector.is_comparison_scenario(description) == True
    
    def test_is_comparison_scenario_which_should_pattern(self):
        """Test detection with 'which should' pattern."""
        description = "We have two machines available. Which machine should we purchase?"
        
        assert ComparisonDetector.is_comparison_scenario(description) == True
    
    def test_is_comparison_scenario_invalid_input(self):
        """Test detection with invalid input."""
        assert ComparisonDetector.is_comparison_scenario(None) == False
        assert ComparisonDetector.is_comparison_scenario("") == False
        assert ComparisonDetector.is_comparison_scenario(123) == False
    
    def test_extract_alternative_names_photocopier(self):
        """Test extraction of alternative names from photocopier scenario."""
        description = '''Lethbridge Community College is considering purchasing new industrial photocopier equipment and has narrowed the choices down to two comparable Xerox and Canon machines.'''
        
        alternatives = ComparisonDetector.extract_alternative_names(description)
        assert "Xerox" in alternatives
        assert "Canon" in alternatives
        assert len(alternatives) == 2
    
    def test_extract_alternative_names_vs_pattern(self):
        """Test extraction with 'vs' pattern."""
        description = "Project Alpha vs Project Beta comparison."
        
        alternatives = ComparisonDetector.extract_alternative_names(description)
        assert "Alpha" in alternatives
        assert "Beta" in alternatives
    
    def test_extract_alternative_names_between_pattern(self):
        """Test extraction with 'between' pattern."""
        description = "Choose between Option1 and Option2."
        
        alternatives = ComparisonDetector.extract_alternative_names(description)
        assert "Option1" in alternatives
        assert "Option2" in alternatives
    
    def test_extract_alternative_names_no_alternatives(self):
        """Test extraction with no alternatives."""
        description = "A single project with no alternatives."
        
        alternatives = ComparisonDetector.extract_alternative_names(description)
        assert len(alternatives) == 0
    
    def test_count_alternatives_photocopier(self):
        """Test counting alternatives in photocopier scenario."""
        description = '''Xerox and Canon machines are being compared.'''
        
        count = ComparisonDetector.count_alternatives(description)
        assert count == 2
    
    def test_count_alternatives_single_project(self):
        """Test counting alternatives in single project."""
        description = "A factory expansion project."
        
        count = ComparisonDetector.count_alternatives(description)
        assert count == 0


class TestAlternativeExtractor:
    """Test cases for AlternativeExtractor class."""
    
    def test_split_description_by_alternative(self):
        """Test splitting description by alternatives."""
        description = "The Xerox machine costs $81,900. The Canon machine costs $74,800."
        alternative_names = ["Xerox", "Canon"]
        
        result = AlternativeExtractor.split_description_by_alternative(description, alternative_names)
        
        assert "Xerox" in result
        assert "Canon" in result
        assert "81,900" in result["Xerox"]
        assert "74,800" in result["Canon"]
    
    def test_split_description_empty_alternatives(self):
        """Test splitting with empty alternatives list."""
        description = "Some project description."
        alternative_names = []
        
        result = AlternativeExtractor.split_description_by_alternative(description, alternative_names)
        
        assert result == {}
    
    def test_create_focused_description(self):
        """Test creating focused description for specific alternative."""
        description = "The Xerox machine costs $81,900 and saves $31,000 annually. The Canon machine costs $74,800."
        
        focused = AlternativeExtractor._create_focused_description(description, "Xerox")
        
        assert "Xerox" in focused
        assert "81,900" in focused
        assert "31,000" in focused


class TestComparisonResult:
    """Test cases for ComparisonResult class."""
    
    def test_comparison_result_creation(self):
        """Test creating a valid ComparisonResult."""
        # Create sample data
        params1 = FinancialParameters("Project A", -100000, [0, 1, 2], [-100000, 60000, 60000])
        results1 = EvaluationResults(15000, 0.15, 0.10)
        decision1 = InvestmentDecision("APPROVE", "Good project", "Positive NPV", "Good IRR", 15000, 0.15)
        
        params2 = FinancialParameters("Project B", -80000, [0, 1, 2], [-80000, 50000, 50000])
        results2 = EvaluationResults(10000, 0.12, 0.10)
        decision2 = InvestmentDecision("APPROVE", "Decent project", "Positive NPV", "Good IRR", 10000, 0.12)
        
        alternatives = [(params1, results1, decision1), (params2, results2, decision2)]
        
        comparison = ComparisonResult(
            alternatives=alternatives,
            recommended_alternative=0,
            comparison_summary="Project A is better"
        )
        
        assert len(comparison.alternatives) == 2
        assert comparison.recommended_alternative == 0
        assert comparison.comparison_summary == "Project A is better"
    
    def test_comparison_result_validation_empty_alternatives(self):
        """Test validation with empty alternatives."""
        with pytest.raises(ValueError, match="alternatives cannot be empty"):
            ComparisonResult(
                alternatives=[],
                recommended_alternative=0,
                comparison_summary="Test"
            )
    
    def test_comparison_result_validation_invalid_index(self):
        """Test validation with invalid recommended_alternative index."""
        params = FinancialParameters("Project A", -100000, [0, 1, 2], [-100000, 60000, 60000])
        results = EvaluationResults(15000, 0.15, 0.10)
        decision = InvestmentDecision("APPROVE", "Good project", "Positive NPV", "Good IRR", 15000, 0.15)
        
        alternatives = [(params, results, decision)]
        
        with pytest.raises(ValueError, match="recommended_alternative index is out of range"):
            ComparisonResult(
                alternatives=alternatives,
                recommended_alternative=1,  # Index 1 doesn't exist
                comparison_summary="Test"
            )
    
    def test_comparison_result_validation_empty_summary(self):
        """Test validation with empty comparison summary."""
        params = FinancialParameters("Project A", -100000, [0, 1, 2], [-100000, 60000, 60000])
        results = EvaluationResults(15000, 0.15, 0.10)
        decision = InvestmentDecision("APPROVE", "Good project", "Positive NPV", "Good IRR", 15000, 0.15)
        
        alternatives = [(params, results, decision)]
        
        with pytest.raises(ValueError, match="comparison_summary cannot be empty"):
            ComparisonResult(
                alternatives=alternatives,
                recommended_alternative=0,
                comparison_summary=""
            )


class TestCompareAlternatives:
    """Test cases for compare_alternatives function."""
    
    def test_compare_alternatives_both_approved(self):
        """Test comparison when both alternatives are approved."""
        # Project A: Higher NPV
        params1 = FinancialParameters("Project A", -100000, [0, 1, 2], [-100000, 70000, 70000])
        results1 = EvaluationResults(20000, 0.18, 0.10)
        decision1 = InvestmentDecision("APPROVE", "Excellent project", "Positive NPV", "High IRR", 20000, 0.18)
        
        # Project B: Lower NPV
        params2 = FinancialParameters("Project B", -80000, [0, 1, 2], [-80000, 50000, 50000])
        results2 = EvaluationResults(10000, 0.12, 0.10)
        decision2 = InvestmentDecision("APPROVE", "Good project", "Positive NPV", "Good IRR", 10000, 0.12)
        
        alternatives = [(params1, results1, decision1), (params2, results2, decision2)]
        
        result = compare_alternatives(alternatives)
        
        assert result.recommended_alternative == 0  # Project A has higher NPV
        assert "Project A" in result.comparison_summary
        assert "highest NPV" in result.comparison_summary
    
    def test_compare_alternatives_one_approved(self):
        """Test comparison when only one alternative is approved."""
        # Project A: Approved
        params1 = FinancialParameters("Project A", -100000, [0, 1, 2], [-100000, 70000, 70000])
        results1 = EvaluationResults(20000, 0.18, 0.10)
        decision1 = InvestmentDecision("APPROVE", "Excellent project", "Positive NPV", "High IRR", 20000, 0.18)
        
        # Project B: Rejected
        params2 = FinancialParameters("Project B", -100000, [0, 1, 2], [-100000, 40000, 40000])
        results2 = EvaluationResults(-10000, 0.08, 0.10)
        decision2 = InvestmentDecision("REJECT", "Poor project", "Negative NPV", "Low IRR", -10000, 0.08)
        
        alternatives = [(params1, results1, decision1), (params2, results2, decision2)]
        
        result = compare_alternatives(alternatives)
        
        assert result.recommended_alternative == 0  # Project A is the only viable option
        assert "only viable option" in result.comparison_summary
    
    def test_compare_alternatives_none_approved(self):
        """Test comparison when no alternatives are approved."""
        # Project A: Rejected
        params1 = FinancialParameters("Project A", -100000, [0, 1, 2], [-100000, 40000, 40000])
        results1 = EvaluationResults(-10000, 0.08, 0.10)
        decision1 = InvestmentDecision("REJECT", "Poor project", "Negative NPV", "Low IRR", -10000, 0.08)
        
        # Project B: Rejected
        params2 = FinancialParameters("Project B", -100000, [0, 1, 2], [-100000, 35000, 35000])
        results2 = EvaluationResults(-15000, 0.06, 0.10)
        decision2 = InvestmentDecision("REJECT", "Poor project", "Negative NPV", "Low IRR", -15000, 0.06)
        
        alternatives = [(params1, results1, decision1), (params2, results2, decision2)]
        
        result = compare_alternatives(alternatives)
        
        assert result.recommended_alternative == 0  # Default to first
        assert "None of the alternatives meet" in result.comparison_summary
    
    def test_compare_alternatives_empty_list(self):
        """Test comparison with empty alternatives list."""
        with pytest.raises(ValueError, match="alternatives list cannot be empty"):
            compare_alternatives([])
    
    def test_compare_alternatives_single_alternative(self):
        """Test comparison with single alternative."""
        params = FinancialParameters("Project A", -100000, [0, 1, 2], [-100000, 70000, 70000])
        results = EvaluationResults(20000, 0.18, 0.10)
        decision = InvestmentDecision("APPROVE", "Excellent project", "Positive NPV", "High IRR", 20000, 0.18)
        
        alternatives = [(params, results, decision)]
        
        with pytest.raises(ValueError, match="comparison requires at least 2 alternatives"):
            compare_alternatives(alternatives)


if __name__ == "__main__":
    pytest.main([__file__])