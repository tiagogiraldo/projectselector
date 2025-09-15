"""
Unit tests for cashflow table generation utilities.
"""

import pytest
from cashflow_tables import CashflowTableGenerator, CashflowTableData
from models import FinancialParameters, EvaluationResults, InvestmentDecision
from comparison import ComparisonResult


class TestCashflowTableGenerator:
    """Test cases for CashflowTableGenerator class."""
    
    def test_calculate_present_value_period_zero(self):
        """Test present value calculation for period 0 (no discounting)."""
        cash_flow = -50000.0
        period = 0
        discount_rate = 0.10
        
        result = CashflowTableGenerator.calculate_present_value(cash_flow, period, discount_rate)
        
        assert result == -50000.0
    
    def test_calculate_present_value_future_periods(self):
        """Test present value calculation for future periods."""
        cash_flow = 15000.0
        period = 1
        discount_rate = 0.10
        
        result = CashflowTableGenerator.calculate_present_value(cash_flow, period, discount_rate)
        expected = 15000.0 / (1.10 ** 1)  # 13636.36
        
        assert abs(result - expected) < 0.01
    
    def test_calculate_present_value_multiple_periods(self):
        """Test present value calculation for multiple periods."""
        test_cases = [
            (20000.0, 2, 0.10, 20000.0 / (1.10 ** 2)),  # 16528.93
            (22000.0, 3, 0.10, 22000.0 / (1.10 ** 3)),  # 16528.93
            (25000.0, 4, 0.15, 25000.0 / (1.15 ** 4)),  # 14290.04
        ]
        
        for cash_flow, period, discount_rate, expected in test_cases:
            result = CashflowTableGenerator.calculate_present_value(cash_flow, period, discount_rate)
            assert abs(result - expected) < 0.01
    
    def test_calculate_cumulative_values_simple(self):
        """Test cumulative values calculation with simple data."""
        cash_flows = [-50000.0, 15000.0, 18000.0, 20000.0]
        present_values = [-50000.0, 13636.36, 14876.03, 15026.30]
        
        cum_cf, cum_pv = CashflowTableGenerator.calculate_cumulative_values(cash_flows, present_values)
        
        expected_cum_cf = [-50000.0, -35000.0, -17000.0, 3000.0]
        expected_cum_pv = [-50000.0, -36363.64, -21487.61, -6461.31]
        
        for i in range(len(expected_cum_cf)):
            assert abs(cum_cf[i] - expected_cum_cf[i]) < 0.01
            assert abs(cum_pv[i] - expected_cum_pv[i]) < 0.01
    
    def test_calculate_cumulative_values_empty_lists(self):
        """Test cumulative values calculation with empty lists."""
        cash_flows = []
        present_values = []
        
        cum_cf, cum_pv = CashflowTableGenerator.calculate_cumulative_values(cash_flows, present_values)
        
        assert cum_cf == []
        assert cum_pv == []
    
    def test_prepare_cashflow_data_complete(self):
        """Test complete cashflow data preparation."""
        # Create test data
        financial_params = FinancialParameters(
            project_name="Solar Panel Project",
            initial_investment=-50000.0,
            period_list=[1, 2, 3, 4],
            cf_list=[15000.0, 18000.0, 20000.0, 22000.0]
        )
        
        evaluation_results = EvaluationResults(
            npv=8538.69,
            irr=0.18,
            discount_rate=0.10
        )
        
        # Prepare data
        table_data = CashflowTableGenerator.prepare_cashflow_data(financial_params, evaluation_results)
        
        # Verify structure
        assert isinstance(table_data, CashflowTableData)
        assert table_data.project_name == "Solar Panel Project"
        assert table_data.discount_rate == 0.10
        
        # Verify periods include initial period 0
        assert table_data.periods == [0, 1, 2, 3, 4]
        
        # Verify cash flows include initial investment
        assert table_data.cash_flows == [-50000.0, 15000.0, 18000.0, 20000.0, 22000.0]
        
        # Verify present values are calculated correctly
        expected_pv = [
            -50000.0,  # Period 0
            15000.0 / 1.10,  # Period 1
            18000.0 / (1.10 ** 2),  # Period 2
            20000.0 / (1.10 ** 3),  # Period 3
            22000.0 / (1.10 ** 4)   # Period 4
        ]
        
        for i, expected in enumerate(expected_pv):
            assert abs(table_data.present_values[i] - expected) < 0.01
        
        # Verify cumulative values
        assert len(table_data.cumulative_cash_flows) == 5
        assert len(table_data.cumulative_present_values) == 5
        
        # Check first and last cumulative values
        assert table_data.cumulative_cash_flows[0] == -50000.0
        assert table_data.cumulative_cash_flows[-1] == 25000.0  # -50000 + 15000 + 18000 + 20000 + 22000
    
    def test_prepare_cashflow_data_single_period(self):
        """Test cashflow data preparation with single period."""
        financial_params = FinancialParameters(
            project_name="Simple Project",
            initial_investment=-10000.0,
            period_list=[1],
            cf_list=[12000.0]
        )
        
        evaluation_results = EvaluationResults(
            npv=909.09,
            irr=0.20,
            discount_rate=0.10
        )
        
        table_data = CashflowTableGenerator.prepare_cashflow_data(financial_params, evaluation_results)
        
        assert table_data.periods == [0, 1]
        assert table_data.cash_flows == [-10000.0, 12000.0]
        assert len(table_data.present_values) == 2
        assert len(table_data.cumulative_cash_flows) == 2
        assert len(table_data.cumulative_present_values) == 2
    
    def test_format_currency_positive(self):
        """Test currency formatting for positive values."""
        result = CashflowTableGenerator.format_currency(15000.50)
        assert result == "$15,000.50"
    
    def test_format_currency_negative(self):
        """Test currency formatting for negative values."""
        result = CashflowTableGenerator.format_currency(-50000.00)
        assert result == "$-50,000.00"
    
    def test_format_currency_large_numbers(self):
        """Test currency formatting for large numbers."""
        result = CashflowTableGenerator.format_currency(1234567.89)
        assert result == "$1,234,567.89"
    
    def test_get_value_css_class_positive(self):
        """Test CSS class for positive values."""
        result = CashflowTableGenerator.get_value_css_class(1000.0)
        assert result == "positive-value"
    
    def test_get_value_css_class_negative(self):
        """Test CSS class for negative values."""
        result = CashflowTableGenerator.get_value_css_class(-1000.0)
        assert result == "negative-value"
    
    def test_get_value_css_class_zero(self):
        """Test CSS class for zero value."""
        result = CashflowTableGenerator.get_value_css_class(0.0)
        assert result == "positive-value"
    
    def test_generate_single_project_table_complete(self):
        """Test complete single project table generation."""
        # Create test data
        financial_params = FinancialParameters(
            project_name="Solar Panel Project",
            initial_investment=-50000.0,
            period_list=[1, 2, 3],
            cf_list=[15000.0, 18000.0, 20000.0]
        )
        
        evaluation_results = EvaluationResults(
            npv=5000.0,
            irr=0.15,
            discount_rate=0.10
        )
        
        # Generate table
        html_table = CashflowTableGenerator.generate_single_project_table(
            financial_params, evaluation_results
        )
        
        # Verify HTML structure
        assert isinstance(html_table, str)
        assert len(html_table) > 0
        
        # Check for key HTML elements
        assert '<style>' in html_table
        assert 'cashflow-table' in html_table
        assert '<table' in html_table
        assert '<thead>' in html_table
        assert '<tbody>' in html_table
        assert 'Solar Panel Project - Cashflow Analysis' in html_table
        
        # Check for table headers
        assert 'Period' in html_table
        assert 'Cash Flow' in html_table
        assert 'Present Value' in html_table
        assert 'Cumulative Cash Flow' in html_table
        assert 'Cumulative Present Value' in html_table
        
        # Check for formatted currency values
        assert '$-50,000.00' in html_table  # Initial investment
        assert '$15,000.00' in html_table   # First cash flow
        
        # Check for CSS classes
        assert 'negative-value' in html_table
        assert 'positive-value' in html_table
    
    def test_generate_single_project_table_single_period(self):
        """Test single project table generation with one period."""
        financial_params = FinancialParameters(
            project_name="Simple Project",
            initial_investment=-10000.0,
            period_list=[1],
            cf_list=[12000.0]
        )
        
        evaluation_results = EvaluationResults(
            npv=909.09,
            irr=0.20,
            discount_rate=0.10
        )
        
        html_table = CashflowTableGenerator.generate_single_project_table(
            financial_params, evaluation_results
        )
        
        # Verify basic structure
        assert isinstance(html_table, str)
        assert 'Simple Project - Cashflow Analysis' in html_table
        assert '$-10,000.00' in html_table
        assert '$12,000.00' in html_table
        
        # Should have 2 rows (period 0 and 1)
        assert html_table.count('<tr>') >= 3  # Header + 2 data rows
    
    def test_generate_single_project_table_error_handling(self):
        """Test error handling in table generation."""
        # Test with None parameters to trigger an error
        html_table = CashflowTableGenerator.generate_single_project_table(
            None, None
        )
        
        # Should return error message
        assert isinstance(html_table, str)
        assert 'Error generating cashflow table' in html_table
        assert 'cashflow-container' in html_table
    
    def test_generate_comparison_tables_complete(self):
        """Test complete comparison tables generation."""
        # Create test alternatives
        xerox_params = FinancialParameters(
            project_name="Xerox Machine",
            initial_investment=-25000.0,
            period_list=[1, 2, 3, 4, 5],
            cf_list=[8000.0, 8000.0, 8000.0, 8000.0, 8000.0]
        )
        
        xerox_results = EvaluationResults(
            npv=5313.0,
            irr=0.20,
            discount_rate=0.10
        )
        
        xerox_decision = InvestmentDecision(
            recommendation="APPROVE",
            reasoning="Positive NPV and IRR above discount rate",
            npv_status="Positive",
            irr_status="Above threshold",
            npv_value=5313.0,
            irr_value=0.20
        )
        
        canon_params = FinancialParameters(
            project_name="Canon Machine",
            initial_investment=-30000.0,
            period_list=[1, 2, 3, 4, 5],
            cf_list=[9000.0, 9000.0, 9000.0, 9000.0, 9000.0]
        )
        
        canon_results = EvaluationResults(
            npv=4117.0,
            irr=0.18,
            discount_rate=0.10
        )
        
        canon_decision = InvestmentDecision(
            recommendation="APPROVE",
            reasoning="Positive NPV and IRR above discount rate",
            npv_status="Positive",
            irr_status="Above threshold",
            npv_value=4117.0,
            irr_value=0.18
        )
        
        # Create comparison result
        comparison_result = ComparisonResult(
            alternatives=[
                (xerox_params, xerox_results, xerox_decision),
                (canon_params, canon_results, canon_decision)
            ],
            recommended_alternative=0,  # Xerox has higher NPV
            comparison_summary="Xerox Machine is recommended with higher NPV"
        )
        
        # Generate comparison tables
        html_tables = CashflowTableGenerator.generate_comparison_tables(comparison_result)
        
        # Verify HTML structure
        assert isinstance(html_tables, str)
        assert len(html_tables) > 0
        
        # Check for key HTML elements
        assert '<style>' in html_tables
        assert 'comparison-container' in html_tables
        assert 'Investment Alternatives Comparison' in html_tables
        assert 'alternative-section' in html_tables
        
        # Check for both project names
        assert 'Xerox Machine' in html_tables
        assert 'Canon Machine' in html_tables
        
        # Check for recommended badge
        assert 'RECOMMENDED' in html_tables
        assert 'recommended-alternative' in html_tables
        
        # Check for table structure for both alternatives
        assert html_tables.count('<table') == 2  # Two tables
        assert html_tables.count('Period') >= 2  # Headers in both tables
        
        # Check for formatted currency values
        assert '$-25,000.00' in html_tables  # Xerox initial investment
        assert '$-30,000.00' in html_tables  # Canon initial investment
        assert '$8,000.00' in html_tables    # Xerox cash flows
        assert '$9,000.00' in html_tables    # Canon cash flows
    
    def test_generate_comparison_tables_single_alternative(self):
        """Test comparison tables generation with single alternative."""
        # Create single alternative
        params = FinancialParameters(
            project_name="Single Project",
            initial_investment=-10000.0,
            period_list=[1, 2],
            cf_list=[6000.0, 7000.0]
        )
        
        results = EvaluationResults(
            npv=1000.0,
            irr=0.15,
            discount_rate=0.10
        )
        
        decision = InvestmentDecision(
            recommendation="APPROVE",
            reasoning="Positive NPV",
            npv_status="Positive",
            irr_status="Above threshold",
            npv_value=1000.0,
            irr_value=0.15
        )
        
        comparison_result = ComparisonResult(
            alternatives=[(params, results, decision)],
            recommended_alternative=0,
            comparison_summary="Only viable option"
        )
        
        html_tables = CashflowTableGenerator.generate_comparison_tables(comparison_result)
        
        # Verify structure
        assert isinstance(html_tables, str)
        assert 'Single Project' in html_tables
        assert 'RECOMMENDED' in html_tables
        assert html_tables.count('<table') == 1  # One table
    
    def test_generate_comparison_tables_different_time_horizons(self):
        """Test comparison tables with different time horizons."""
        # Short-term project
        short_params = FinancialParameters(
            project_name="Short Term Project",
            initial_investment=-5000.0,
            period_list=[1, 2],
            cf_list=[3000.0, 4000.0]
        )
        
        short_results = EvaluationResults(
            npv=1000.0,
            irr=0.25,
            discount_rate=0.10
        )
        
        short_decision = InvestmentDecision(
            recommendation="APPROVE",
            reasoning="High IRR",
            npv_status="Positive",
            irr_status="High",
            npv_value=1000.0,
            irr_value=0.25
        )
        
        # Long-term project
        long_params = FinancialParameters(
            project_name="Long Term Project",
            initial_investment=-20000.0,
            period_list=[1, 2, 3, 4, 5, 6],
            cf_list=[5000.0, 5000.0, 5000.0, 5000.0, 5000.0, 5000.0]
        )
        
        long_results = EvaluationResults(
            npv=1800.0,
            irr=0.15,
            discount_rate=0.10
        )
        
        long_decision = InvestmentDecision(
            recommendation="APPROVE",
            reasoning="Higher NPV",
            npv_status="Positive",
            irr_status="Above threshold",
            npv_value=1800.0,
            irr_value=0.15
        )
        
        comparison_result = ComparisonResult(
            alternatives=[
                (short_params, short_results, short_decision),
                (long_params, long_results, long_decision)
            ],
            recommended_alternative=1,  # Long term has higher NPV
            comparison_summary="Long Term Project recommended"
        )
        
        html_tables = CashflowTableGenerator.generate_comparison_tables(comparison_result)
        
        # Verify both projects are displayed with different periods
        assert 'Short Term Project' in html_tables
        assert 'Long Term Project' in html_tables
        assert html_tables.count('<table') == 2
        
        # The long-term project should have more rows
        # Count periods in each table by looking at period-col class occurrences
        assert html_tables.count('period-col') >= 8  # At least 3 + 7 periods total
    
    def test_generate_comparison_tables_empty_alternatives(self):
        """Test comparison tables generation with empty alternatives."""
        # Since ComparisonResult doesn't allow empty alternatives, 
        # we'll test the method's internal handling by mocking the check
        
        # Create a minimal alternative to satisfy ComparisonResult validation
        params = FinancialParameters(
            project_name="Test Project",
            initial_investment=-1000.0,
            period_list=[1],
            cf_list=[1200.0]
        )
        
        results = EvaluationResults(
            npv=100.0,
            irr=0.15,
            discount_rate=0.10
        )
        
        decision = InvestmentDecision(
            recommendation="APPROVE",
            reasoning="Test",
            npv_status="Positive",
            irr_status="Above threshold",
            npv_value=100.0,
            irr_value=0.15
        )
        
        comparison_result = ComparisonResult(
            alternatives=[(params, results, decision)],
            recommended_alternative=0,
            comparison_summary="Test"
        )
        
        # Manually clear alternatives to test empty handling
        comparison_result.alternatives = []
        
        html_tables = CashflowTableGenerator.generate_comparison_tables(comparison_result)
        
        assert isinstance(html_tables, str)
        assert 'No alternatives to compare' in html_tables
    
    def test_generate_comparison_tables_error_handling(self):
        """Test error handling in comparison tables generation."""
        # Test with None parameter to trigger an error
        html_tables = CashflowTableGenerator.generate_comparison_tables(None)
        
        # Should return error message
        assert isinstance(html_tables, str)
        assert 'Error generating comparison tables' in html_tables
        assert 'cashflow-container' in html_tables


if __name__ == "__main__":
    pytest.main([__file__])