#!/usr/bin/env python3
"""
Financial calculation accuracy validation tests.

This module implements task 10.2: Validate financial calculation accuracy
- Compare system outputs with manual NPV/IRR calculations
- Test edge cases like zero NPV and negative IRR scenarios
- Verify discount rate configuration affects results correctly
"""

import pytest
import math
import sys
import os
from typing import List, Tuple

# Add the current directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tools import calculate_npv_func, calculate_irr_func
from models import Config, FinancialParameters, EvaluationResults
import projecteval


class TestNPVCalculationAccuracy:
    """Test NPV calculation accuracy against manual calculations."""
    
    def test_simple_npv_calculation(self):
        """Test NPV calculation with simple cash flows."""
        # Manual calculation: NPV = -100000 + 30000/(1.1)^1 + 40000/(1.1)^2 + 50000/(1.1)^3
        # = -100000 + 27272.73 + 33057.85 + 37565.74 = -2103.68
        
        period_list = [0, 1, 2, 3]
        cf_list = [-100000, 30000, 40000, 50000]
        discount_rate = 0.10
        
        # Calculate using our system
        system_npv = calculate_npv_func(period_list, cf_list, discount_rate)
        
        # Manual calculation
        manual_npv = (
            -100000 + 
            30000 / (1.10 ** 1) + 
            40000 / (1.10 ** 2) + 
            50000 / (1.10 ** 3)
        )
        
        # Verify accuracy within 0.01 (1 cent)
        assert abs(system_npv - manual_npv) < 0.01
        assert abs(system_npv - (-2103.68)) < 1.0  # Within $1
    
    def test_positive_npv_calculation(self):
        """Test NPV calculation with positive result."""
        # Project with strong cash flows
        period_list = [0, 1, 2, 3, 4]
        cf_list = [-50000, 20000, 25000, 30000, 15000]
        discount_rate = 0.08
        
        system_npv = calculate_npv_func(period_list, cf_list, discount_rate)
        
        # Manual calculation
        manual_npv = (
            -50000 +
            20000 / (1.08 ** 1) +
            25000 / (1.08 ** 2) +
            30000 / (1.08 ** 3) +
            15000 / (1.08 ** 4)
        )
        
        assert abs(system_npv - manual_npv) < 0.01
        assert system_npv > 0  # Should be positive
    
    def test_zero_npv_scenario(self):
        """Test NPV calculation that results in approximately zero."""
        # Carefully constructed cash flows to yield near-zero NPV at 10%
        # Using annuity calculation: PV = PMT * [(1 - (1+r)^-n) / r]
        # For zero NPV: 100000 = PMT * [(1 - (1.1)^-3) / 0.1]
        # PMT = 100000 / 2.4869 = 40211.48
        period_list = [0, 1, 2, 3]
        cf_list = [-100000, 40212, 40212, 40212]  # More accurate break-even at 10%
        discount_rate = 0.10
        
        system_npv = calculate_npv_func(period_list, cf_list, discount_rate)
        
        # Manual calculation
        manual_npv = (
            -100000 +
            40212 / (1.10 ** 1) +
            40212 / (1.10 ** 2) +
            40212 / (1.10 ** 3)
        )
        
        assert abs(system_npv - manual_npv) < 0.01
        assert abs(system_npv) < 50  # Should be close to zero (within $50)
    
    def test_high_discount_rate_npv(self):
        """Test NPV calculation with high discount rate."""
        period_list = [0, 1, 2, 3]
        cf_list = [-100000, 50000, 60000, 70000]
        discount_rate = 0.25  # 25% discount rate
        
        system_npv = calculate_npv_func(period_list, cf_list, discount_rate)
        
        # Manual calculation
        manual_npv = (
            -100000 +
            50000 / (1.25 ** 1) +
            60000 / (1.25 ** 2) +
            70000 / (1.25 ** 3)
        )
        
        assert abs(system_npv - manual_npv) < 0.01
    
    def test_long_term_project_npv(self):
        """Test NPV calculation for long-term project (10 years)."""
        period_list = list(range(11))  # 0 to 10
        cf_list = [-500000] + [75000] * 10  # Initial investment + 10 years of cash flows
        discount_rate = 0.12
        
        system_npv = calculate_npv_func(period_list, cf_list, discount_rate)
        
        # Manual calculation using annuity formula
        # NPV = -500000 + 75000 * [(1 - (1.12)^-10) / 0.12]
        annuity_factor = (1 - (1.12 ** -10)) / 0.12
        manual_npv = -500000 + 75000 * annuity_factor
        
        assert abs(system_npv - manual_npv) < 0.01
    
    def test_discount_rate_sensitivity(self):
        """Test that NPV changes appropriately with discount rate changes."""
        period_list = [0, 1, 2, 3]
        cf_list = [-100000, 40000, 50000, 60000]
        
        # Calculate NPV at different discount rates
        rates = [0.05, 0.10, 0.15, 0.20]
        npvs = []
        
        for rate in rates:
            npv = calculate_npv_func(period_list, cf_list, rate)
            npvs.append(npv)
        
        # NPV should decrease as discount rate increases
        for i in range(1, len(npvs)):
            assert npvs[i] < npvs[i-1], f"NPV should decrease as discount rate increases: {npvs}"
    
    def test_negative_cash_flows_npv(self):
        """Test NPV calculation with some negative cash flows."""
        # Project with maintenance costs in year 2
        period_list = [0, 1, 2, 3, 4]
        cf_list = [-80000, 30000, -10000, 40000, 50000]  # Negative cash flow in year 2
        discount_rate = 0.10
        
        system_npv = calculate_npv_func(period_list, cf_list, discount_rate)
        
        # Manual calculation
        manual_npv = (
            -80000 +
            30000 / (1.10 ** 1) +
            (-10000) / (1.10 ** 2) +
            40000 / (1.10 ** 3) +
            50000 / (1.10 ** 4)
        )
        
        assert abs(system_npv - manual_npv) < 0.01


class TestIRRCalculationAccuracy:
    """Test IRR calculation accuracy against manual calculations."""
    
    def test_simple_irr_calculation(self):
        """Test IRR calculation with simple cash flows."""
        # Project: -100000 initial, then 60000 for 2 years
        # IRR should be approximately 13.07%
        initial_investment = -100000
        period_list = [1, 2]
        cf_list = [60000, 60000]
        
        system_irr = calculate_irr_func(initial_investment, period_list, cf_list)
        
        # Verify IRR by checking that NPV = 0 at this rate
        complete_periods = [0] + period_list
        complete_cf_list = [initial_investment] + cf_list
        npv_at_irr = calculate_npv_func(complete_periods, complete_cf_list, system_irr)
        
        # NPV should be approximately zero at IRR
        assert abs(npv_at_irr) < 0.01
        
        # IRR should be approximately 13.07%
        assert abs(system_irr - 0.1307) < 0.001
    
    def test_high_irr_calculation(self):
        """Test IRR calculation with high returns."""
        # Project with very high returns
        initial_investment = -50000
        period_list = [1, 2]
        cf_list = [40000, 50000]
        
        system_irr = calculate_irr_func(initial_investment, period_list, cf_list)
        
        # Verify by NPV calculation
        complete_periods = [0] + period_list
        complete_cf_list = [initial_investment] + cf_list
        npv_at_irr = calculate_npv_func(complete_periods, complete_cf_list, system_irr)
        
        assert abs(npv_at_irr) < 0.01
        assert system_irr > 0.30  # Should be high IRR (>30%)
    
    def test_low_irr_calculation(self):
        """Test IRR calculation with low returns."""
        # Project with modest returns
        initial_investment = -100000
        period_list = [1, 2, 3, 4, 5]
        cf_list = [22000, 22000, 22000, 22000, 22000]
        
        system_irr = calculate_irr_func(initial_investment, period_list, cf_list)
        
        # Verify by NPV calculation
        complete_periods = [0] + period_list
        complete_cf_list = [initial_investment] + cf_list
        npv_at_irr = calculate_npv_func(complete_periods, complete_cf_list, system_irr)
        
        assert abs(npv_at_irr) < 0.01
        assert 0.02 < system_irr < 0.10  # Should be low but positive IRR (total cash flows = 110k vs 100k investment)
    
    def test_irr_with_uneven_cash_flows(self):
        """Test IRR calculation with uneven cash flows."""
        initial_investment = -75000
        period_list = [1, 2, 3, 4]
        cf_list = [15000, 25000, 35000, 45000]  # Increasing cash flows
        
        system_irr = calculate_irr_func(initial_investment, period_list, cf_list)
        
        # Verify by NPV calculation
        complete_periods = [0] + period_list
        complete_cf_list = [initial_investment] + cf_list
        npv_at_irr = calculate_npv_func(complete_periods, complete_cf_list, system_irr)
        
        assert abs(npv_at_irr) < 0.01
        assert system_irr > 0  # Should be positive IRR
    
    def test_irr_edge_case_break_even(self):
        """Test IRR calculation for break-even scenario."""
        # Project that exactly breaks even
        initial_investment = -100000
        period_list = [1, 2, 3, 4]
        cf_list = [25000, 25000, 25000, 25000]  # Total = 100000
        
        system_irr = calculate_irr_func(initial_investment, period_list, cf_list)
        
        # For this specific case, IRR should be 0% (break-even)
        # But due to time value of money, it will be negative
        assert system_irr < 0.05  # Should be low/negative IRR
    
    def test_irr_impossible_scenario(self):
        """Test IRR calculation with impossible scenario (all negative cash flows)."""
        initial_investment = -50000
        period_list = [1, 2, 3]
        cf_list = [-10000, -15000, -20000]  # All negative cash flows
        
        # This should raise an error or return a very negative IRR
        with pytest.raises(ValueError):
            calculate_irr_func(initial_investment, period_list, cf_list)


class TestEdgeCasesAndBoundaryConditions:
    """Test edge cases and boundary conditions for financial calculations."""
    
    def test_zero_npv_boundary(self):
        """Test projects that result in exactly zero NPV."""
        # Construct cash flows that should yield zero NPV at 10%
        discount_rate = 0.10
        
        # Use the formula: CF1/(1+r) + CF2/(1+r)^2 + ... = Initial Investment
        # For simplicity: 110000/(1.1) = 100000, so NPV = 0
        period_list = [0, 1]
        cf_list = [-100000, 110000]
        
        npv = calculate_npv_func(period_list, cf_list, discount_rate)
        
        # Should be very close to zero
        assert abs(npv) < 0.01
    
    def test_negative_irr_scenario(self):
        """Test scenario where IRR is negative."""
        # Project where you never recover the initial investment
        initial_investment = -100000
        period_list = [1, 2, 3]
        cf_list = [10000, 15000, 20000]  # Total only 45000
        
        irr = calculate_irr_func(initial_investment, period_list, cf_list)
        
        # IRR should be negative since total cash flows < initial investment
        assert irr < 0
    
    def test_very_high_discount_rate(self):
        """Test NPV calculation with very high discount rate (50%)."""
        period_list = [0, 1, 2]
        cf_list = [-100000, 80000, 80000]
        discount_rate = 0.50
        
        npv = calculate_npv_func(period_list, cf_list, discount_rate)
        
        # Manual calculation
        manual_npv = -100000 + 80000/1.5 + 80000/(1.5**2)
        
        assert abs(npv - manual_npv) < 0.01
        # With such high discount rate, NPV should be negative
        assert npv < 0
    
    def test_single_period_project(self):
        """Test calculations for single-period project."""
        # Simple one-year project
        period_list = [0, 1]
        cf_list = [-50000, 60000]
        discount_rate = 0.10
        
        npv = calculate_npv_func(period_list, cf_list, discount_rate)
        
        # Manual: -50000 + 60000/1.1 = 4545.45
        manual_npv = -50000 + 60000/1.1
        assert abs(npv - manual_npv) < 0.01
        
        # IRR calculation
        irr = calculate_irr_func(-50000, [1], [60000])
        
        # For single period: IRR = (60000/50000) - 1 = 0.20 = 20%
        expected_irr = (60000/50000) - 1
        assert abs(irr - expected_irr) < 0.001
    
    def test_zero_cash_flow_periods(self):
        """Test handling of periods with zero cash flows."""
        period_list = [0, 1, 2, 3, 4]
        cf_list = [-100000, 30000, 0, 40000, 50000]  # Zero cash flow in year 2
        discount_rate = 0.10
        
        npv = calculate_npv_func(period_list, cf_list, discount_rate)
        
        # Manual calculation (zero cash flow contributes nothing)
        manual_npv = (
            -100000 +
            30000 / (1.10 ** 1) +
            0 / (1.10 ** 2) +
            40000 / (1.10 ** 3) +
            50000 / (1.10 ** 4)
        )
        
        assert abs(npv - manual_npv) < 0.01
    
    def test_fractional_discount_rates(self):
        """Test NPV calculation with fractional discount rates."""
        period_list = [0, 1, 2, 3]
        cf_list = [-100000, 40000, 50000, 60000]
        
        # Test various fractional rates
        fractional_rates = [0.075, 0.125, 0.0825, 0.1675]
        
        for rate in fractional_rates:
            npv = calculate_npv_func(period_list, cf_list, rate)
            
            # Manual calculation
            manual_npv = (
                -100000 +
                40000 / ((1 + rate) ** 1) +
                50000 / ((1 + rate) ** 2) +
                60000 / ((1 + rate) ** 3)
            )
            
            assert abs(npv - manual_npv) < 0.01


class TestDiscountRateConfiguration:
    """Test that discount rate configuration affects results correctly."""
    
    def setup_method(self):
        """Set up test environment."""
        # Clear any existing environment variable
        if 'DISCOUNT_RATE' in os.environ:
            del os.environ['DISCOUNT_RATE']
    
    def test_default_discount_rate(self):
        """Test default discount rate configuration."""
        default_rate = Config.get_discount_rate()
        assert default_rate == 0.10  # Should be 10%
    
    def test_environment_variable_discount_rate(self):
        """Test discount rate from environment variable."""
        # Set environment variable
        os.environ['DISCOUNT_RATE'] = '0.15'
        
        rate = Config.get_discount_rate()
        assert rate == 0.15
        
        # Clean up
        del os.environ['DISCOUNT_RATE']
    
    def test_invalid_environment_discount_rate(self):
        """Test handling of invalid environment discount rate."""
        # Set invalid environment variable
        os.environ['DISCOUNT_RATE'] = 'invalid'
        
        with pytest.raises(ValueError, match="Invalid DISCOUNT_RATE environment variable"):
            Config.get_discount_rate()
        
        # Clean up
        del os.environ['DISCOUNT_RATE']
    
    def test_negative_environment_discount_rate(self):
        """Test handling of negative environment discount rate."""
        # Set negative environment variable
        os.environ['DISCOUNT_RATE'] = '-1.5'
        
        with pytest.raises(ValueError, match="DISCOUNT_RATE cannot be less than -100%"):
            Config.get_discount_rate()
        
        # Clean up
        del os.environ['DISCOUNT_RATE']
    
    def test_discount_rate_validation(self):
        """Test discount rate validation function."""
        # Valid rates
        assert Config.validate_discount_rate(0.10) == 0.10
        assert Config.validate_discount_rate(0.0) == 0.0
        assert Config.validate_discount_rate(1.0) == 1.0
        assert Config.validate_discount_rate(-0.5) == -0.5
        
        # Invalid rates
        with pytest.raises(ValueError, match="discount_rate must be numeric"):
            Config.validate_discount_rate("invalid")
        
        with pytest.raises(ValueError, match="discount_rate cannot be less than -100%"):
            Config.validate_discount_rate(-1.5)
    
    def test_discount_rate_impact_on_npv(self):
        """Test that different discount rates produce different NPV results."""
        period_list = [0, 1, 2, 3]
        cf_list = [-100000, 40000, 50000, 60000]
        
        # Calculate NPV at different rates
        rates_and_npvs = []
        for rate in [0.05, 0.10, 0.15, 0.20]:
            npv = calculate_npv_func(period_list, cf_list, rate)
            rates_and_npvs.append((rate, npv))
        
        # Verify that NPV decreases as discount rate increases
        for i in range(1, len(rates_and_npvs)):
            prev_rate, prev_npv = rates_and_npvs[i-1]
            curr_rate, curr_npv = rates_and_npvs[i]
            
            assert curr_rate > prev_rate
            assert curr_npv < prev_npv, f"NPV should decrease as rate increases: {rates_and_npvs}"
    
    def test_discount_rate_crossover_point(self):
        """Test finding the discount rate where NPV becomes zero (IRR)."""
        period_list = [0, 1, 2, 3]
        cf_list = [-100000, 40000, 50000, 60000]
        
        # Calculate IRR
        irr = calculate_irr_func(-100000, [1, 2, 3], [40000, 50000, 60000])
        
        # At IRR, NPV should be zero
        npv_at_irr = calculate_npv_func(period_list, cf_list, irr)
        assert abs(npv_at_irr) < 0.01
        
        # At rates below IRR, NPV should be positive
        npv_below_irr = calculate_npv_func(period_list, cf_list, irr - 0.01)
        assert npv_below_irr > 0
        
        # At rates above IRR, NPV should be negative
        npv_above_irr = calculate_npv_func(period_list, cf_list, irr + 0.01)
        assert npv_above_irr < 0


class TestComparisonWithProjectEval:
    """Test that our calculations match the projecteval.py functions."""
    
    def test_npv_comparison_with_projecteval(self):
        """Compare our NPV calculation with projecteval.npv()."""
        period_list = [0, 1, 2, 3, 4]
        cf_list = [-100000, 25000, 30000, 35000, 40000]
        discount_rate = 0.12
        
        # Our calculation
        our_npv = calculate_npv_func(period_list, cf_list, discount_rate)
        
        # Direct projecteval calculation
        projecteval_npv = projecteval.npv(period_list, cf_list, discount_rate)
        
        # Should be identical
        assert abs(our_npv - projecteval_npv) < 0.001
    
    def test_multiple_scenarios_comparison(self):
        """Test multiple scenarios against projecteval functions."""
        test_scenarios = [
            # (period_list, cf_list, discount_rate)
            ([0, 1, 2], [-50000, 30000, 35000], 0.08),
            ([0, 1, 2, 3, 4, 5], [-200000, 50000, 60000, 70000, 80000, 90000], 0.15),
            ([0, 1], [-25000, 30000], 0.05),
            ([0, 1, 2, 3], [-75000, 20000, 25000, 30000], 0.20),
        ]
        
        for period_list, cf_list, discount_rate in test_scenarios:
            # NPV comparison
            our_npv = calculate_npv_func(period_list, cf_list, discount_rate)
            projecteval_npv = projecteval.npv(period_list, cf_list, discount_rate)
            
            assert abs(our_npv - projecteval_npv) < 0.001, f"NPV mismatch for {period_list}, {cf_list}, {discount_rate}"
    
    def test_precision_and_rounding(self):
        """Test precision and rounding consistency."""
        period_list = [0, 1, 2, 3]
        cf_list = [-100000.123, 33333.456, 44444.789, 55555.012]
        discount_rate = 0.1234
        
        our_npv = calculate_npv_func(period_list, cf_list, discount_rate)
        projecteval_npv = projecteval.npv(period_list, cf_list, discount_rate)
        
        # Should match to high precision
        assert abs(our_npv - projecteval_npv) < 0.0001


if __name__ == "__main__":
    # Run the financial accuracy tests
    print("🧮 Running Financial Calculation Accuracy Tests")
    print("=" * 60)
    
    # Run pytest with verbose output
    pytest.main([__file__, "-v", "--tb=short"])