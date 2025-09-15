"""
Unit tests for CrewAI financial calculation tools.
"""

import pytest
from tools import calculate_npv_func as calculate_npv


class TestNPVTool:
    """Test cases for the NPV calculation tool."""
    
    def test_npv_simple_positive(self):
        """Test NPV calculation with simple positive cash flows."""
        period_list = [0, 1, 2]
        cf_list = [-1000, 600, 600]  # Initial investment of 1000, returns of 600 each year
        discount_rate = 0.10
        
        result = calculate_npv(period_list, cf_list, discount_rate)
        expected = -1000 + 600/(1.10)**1 + 600/(1.10)**2  # ≈ 41.32
        
        assert abs(result - expected) < 0.01
    
    def test_npv_simple_negative(self):
        """Test NPV calculation with negative NPV scenario."""
        period_list = [0, 1, 2]
        cf_list = [-1000, 400, 400]  # Lower returns
        discount_rate = 0.15
        
        result = calculate_npv(period_list, cf_list, discount_rate)
        expected = -1000 + 400/(1.15)**1 + 400/(1.15)**2  # ≈ -302.27
        
        assert abs(result - expected) < 0.01
        assert result < 0
    
    def test_npv_zero_discount_rate(self):
        """Test NPV calculation with zero discount rate."""
        period_list = [0, 1, 2]
        cf_list = [-1000, 600, 500]
        discount_rate = 0.0
        
        result = calculate_npv(period_list, cf_list, discount_rate)
        expected = sum(cf_list)  # Should be simple sum: -1000 + 600 + 500 = 100
        
        assert result == expected
    
    def test_npv_single_period(self):
        """Test NPV calculation with single period."""
        period_list = [0]
        cf_list = [-1000]
        discount_rate = 0.10
        
        result = calculate_npv(period_list, cf_list, discount_rate)
        assert result == -1000
    
    def test_npv_validation_empty_lists(self):
        """Test validation with empty lists."""
        with pytest.raises(ValueError, match="cannot be empty"):
            calculate_npv([], [], 0.10)
    
    def test_npv_validation_length_mismatch(self):
        """Test validation with mismatched list lengths."""
        with pytest.raises(ValueError, match="Length mismatch"):
            calculate_npv([0, 1], [-1000], 0.10)
    
    def test_npv_validation_non_list_input(self):
        """Test validation with non-list inputs."""
        with pytest.raises(ValueError, match="must be lists"):
            calculate_npv("not a list", [-1000], 0.10)
    
    def test_npv_validation_non_numeric_periods(self):
        """Test validation with non-numeric periods."""
        with pytest.raises(ValueError, match="All periods must be numeric"):
            calculate_npv([0, "invalid"], [-1000, 500], 0.10)
    
    def test_npv_validation_non_numeric_cash_flows(self):
        """Test validation with non-numeric cash flows."""
        with pytest.raises(ValueError, match="All cash flows must be numeric"):
            calculate_npv([0, 1], [-1000, "invalid"], 0.10)
    
    def test_npv_validation_non_numeric_discount_rate(self):
        """Test validation with non-numeric discount rate."""
        with pytest.raises(ValueError, match="discount_rate must be numeric"):
            calculate_npv([0, 1], [-1000, 500], "invalid")
    
    def test_npv_validation_extreme_discount_rate(self):
        """Test validation with extreme discount rate."""
        with pytest.raises(ValueError, match="cannot be less than -100%"):
            calculate_npv([0, 1], [-1000, 500], -1.5)


from tools import calculate_irr_func as calculate_irr


class TestIRRTool:
    """Test cases for the IRR calculation tool."""
    
    def test_irr_simple_positive(self):
        """Test IRR calculation with simple positive scenario."""
        initial_investment = -1000
        period_list = [1, 2]
        cf_list = [600, 600]  # Returns of 600 each year
        
        result = calculate_irr(initial_investment, period_list, cf_list)
        
        # Expected IRR should be around 13.07% for this scenario
        assert 0.12 < result < 0.14
    
    def test_irr_break_even(self):
        """Test IRR calculation with break-even scenario."""
        initial_investment = -1000
        period_list = [1, 2]
        cf_list = [500, 500]  # Returns exactly equal to investment
        
        result = calculate_irr(initial_investment, period_list, cf_list)
        
        # Should be 0% IRR for break-even
        assert abs(result) < 0.01
    
    def test_irr_single_period(self):
        """Test IRR calculation with single period."""
        initial_investment = -1000
        period_list = [1]
        cf_list = [1200]  # 20% return
        
        result = calculate_irr(initial_investment, period_list, cf_list)
        
        # Should be exactly 20% (0.20)
        assert abs(result - 0.20) < 0.01
    
    def test_irr_validation_empty_lists(self):
        """Test validation with empty lists."""
        with pytest.raises(ValueError, match="cannot be empty"):
            calculate_irr(-1000, [], [])
    
    def test_irr_validation_length_mismatch(self):
        """Test validation with mismatched list lengths."""
        with pytest.raises(ValueError, match="Length mismatch"):
            calculate_irr(-1000, [1, 2], [600])
    
    def test_irr_validation_non_list_input(self):
        """Test validation with non-list inputs."""
        with pytest.raises(ValueError, match="must be lists"):
            calculate_irr(-1000, "not a list", [600])
    
    def test_irr_validation_non_numeric_periods(self):
        """Test validation with non-numeric periods."""
        with pytest.raises(ValueError, match="All periods must be numeric"):
            calculate_irr(-1000, [1, "invalid"], [600, 600])
    
    def test_irr_validation_non_numeric_cash_flows(self):
        """Test validation with non-numeric cash flows."""
        with pytest.raises(ValueError, match="All cash flows must be numeric"):
            calculate_irr(-1000, [1, 2], [600, "invalid"])
    
    def test_irr_validation_non_numeric_initial_investment(self):
        """Test validation with non-numeric initial investment."""
        with pytest.raises(ValueError, match="initial_investment must be numeric"):
            calculate_irr("invalid", [1, 2], [600, 600])
    
    def test_irr_calculation_failure(self):
        """Test handling of IRR calculation failures."""
        # This scenario might cause numerical issues
        initial_investment = -1000
        period_list = [1, 2]
        cf_list = [0, 0]  # No returns - should cause calculation issues
        
        with pytest.raises(ValueError, match="IRR calculation failed"):
            calculate_irr(initial_investment, period_list, cf_list)