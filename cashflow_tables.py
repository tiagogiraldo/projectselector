"""
Cashflow table generation utilities for the AI Investment Evaluator system.

This module provides functionality to generate HTML tables for cashflow analysis,
including present value calculations, cumulative analysis, and comparison tables.
"""

from typing import List, Tuple
from dataclasses import dataclass
from models import FinancialParameters, EvaluationResults
from comparison import ComparisonResult


@dataclass
class CashflowTableData:
    """Internal data structure for table generation."""
    periods: List[int]
    cash_flows: List[float]
    present_values: List[float]
    cumulative_cash_flows: List[float]
    cumulative_present_values: List[float]
    project_name: str
    discount_rate: float


class CashflowTableGenerator:
    """Generates HTML tables for cashflow analysis display."""
    
    @staticmethod
    def calculate_present_value(cash_flow: float, period: int, discount_rate: float) -> float:
        """
        Calculate present value of a cash flow.
        
        Args:
            cash_flow: Cash flow amount
            period: Time period (0, 1, 2, ...)
            discount_rate: Discount rate as decimal (e.g., 0.10 for 10%)
            
        Returns:
            float: Present value of the cash flow
        """
        if period == 0:
            return cash_flow
        return cash_flow / ((1 + discount_rate) ** period)
    
    @staticmethod
    def calculate_cumulative_values(
        cash_flows: List[float], 
        present_values: List[float]
    ) -> Tuple[List[float], List[float]]:
        """
        Calculate cumulative cash flows and present values.
        
        Args:
            cash_flows: List of cash flows for each period
            present_values: List of present values for each period
            
        Returns:
            Tuple[List[float], List[float]]: Cumulative cash flows and cumulative present values
        """
        cumulative_cf = []
        cumulative_pv = []
        running_cf = 0.0
        running_pv = 0.0
        
        for cf, pv in zip(cash_flows, present_values):
            running_cf += cf
            running_pv += pv
            cumulative_cf.append(running_cf)
            cumulative_pv.append(running_pv)
        
        return cumulative_cf, cumulative_pv
    
    @staticmethod
    def prepare_cashflow_data(
        financial_params: FinancialParameters, 
        evaluation_results: EvaluationResults
    ) -> CashflowTableData:
        """
        Prepare cashflow data for table generation.
        
        Args:
            financial_params: Financial parameters containing cash flows and periods
            evaluation_results: Evaluation results containing discount rate
            
        Returns:
            CashflowTableData: Prepared data for table generation
        """
        # The financial_params already include period 0 and initial investment
        # No need to add them separately
        periods = financial_params.period_list
        cash_flows = financial_params.cf_list
        
        # Calculate present values for all periods
        present_values = []
        for i, cf in enumerate(cash_flows):
            pv = CashflowTableGenerator.calculate_present_value(
                cf, periods[i], evaluation_results.discount_rate
            )
            present_values.append(pv)
        
        # Calculate cumulative values
        cumulative_cf, cumulative_pv = CashflowTableGenerator.calculate_cumulative_values(
            cash_flows, present_values
        )
        
        return CashflowTableData(
            periods=periods,
            cash_flows=cash_flows,
            present_values=present_values,
            cumulative_cash_flows=cumulative_cf,
            cumulative_present_values=cumulative_pv,
            project_name=financial_params.project_name,
            discount_rate=evaluation_results.discount_rate
        )
    
    @staticmethod
    def format_currency(value: float) -> str:
        """
        Format a currency value with proper thousands separators and decimal places.
        
        Args:
            value: Currency value to format
            
        Returns:
            str: Formatted currency string
        """
        return f"${value:,.2f}"
    
    @staticmethod
    def get_value_css_class(value: float) -> str:
        """
        Get CSS class for positive/negative value color coding.
        
        Args:
            value: Value to check
            
        Returns:
            str: CSS class name
        """
        return "positive-value" if value >= 0 else "negative-value"
    
    @staticmethod
    def get_enhanced_color_css() -> str:
        """
        Get enhanced CSS with stronger color definitions to override Gradio defaults.
        
        Returns:
            str: Enhanced CSS for color visibility with maximum specificity
        """
        return """
            /* Maximum specificity CSS to override all Gradio styles */
            .cashflow-table td.negative-value,
            .cashflow-table .negative-value,
            .negative-value,
            td.negative-value {
                color: #dc3545 !important;
                font-weight: 600 !important;
                background-color: transparent !important;
                text-shadow: none !important;
            }
            .cashflow-table td.positive-value,
            .cashflow-table .positive-value,
            .positive-value,
            td.positive-value {
                color: #28a745 !important;
                font-weight: 600 !important;
                background-color: transparent !important;
                text-shadow: none !important;
            }
            /* Force text visibility for all table cells */
            .cashflow-table td {
                color: #212529 !important;
                background-color: white !important;
            }
            .cashflow-table td.negative-value {
                color: #dc3545 !important;
                background-color: #fff5f5 !important;
            }
            .cashflow-table td.positive-value {
                color: #28a745 !important;
                background-color: #f0fff4 !important;
            }
            /* Ensure period column is always visible */
            .cashflow-table td.period-col {
                color: #495057 !important;
                background-color: #f1f3f4 !important;
                font-weight: bold !important;
            }
            /* Force visibility for table headers */
            .cashflow-table th {
                color: #495057 !important;
                background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%) !important;
                font-weight: 600 !important;
                text-align: center !important;
                border: 1px solid #dee2e6 !important;
                padding: 12px 16px !important;
            }
            /* Force visibility for project titles */
            .project-title {
                color: #495057 !important;
                background: linear-gradient(135deg, #e3f2fd 0%, #f3e5f5 100%) !important;
                font-weight: 700 !important;
                text-align: center !important;
                border-left: 4px solid #2196f3 !important;
                padding: 10px !important;
                margin-bottom: 15px !important;
            }
            /* Force visibility for comparison titles */
            .comparison-title {
                color: #495057 !important;
                background: linear-gradient(135deg, #e8f5e8 0%, #f0f8ff 100%) !important;
                font-weight: 700 !important;
                text-align: center !important;
                border-left: 5px solid #28a745 !important;
                padding: 15px !important;
                margin-bottom: 25px !important;
            }
            /* Force visibility for alternative titles */
            .alternative-title {
                color: #495057 !important;
                font-weight: 700 !important;
                margin: 0 !important;
            }
            /* High contrast alternatives */
            @media (prefers-contrast: high) {
                .cashflow-table td.negative-value,
                .cashflow-table .negative-value,
                .negative-value {
                    color: #b71c1c !important;
                    font-weight: 700 !important;
                    background-color: #ffebee !important;
                }
                .cashflow-table td.positive-value,
                .cashflow-table .positive-value,
                .positive-value {
                    color: #1b5e20 !important;
                    font-weight: 700 !important;
                    background-color: #e8f5e8 !important;
                }
            }
        """
    
    @staticmethod
    def generate_single_project_table(
        financial_params: FinancialParameters, 
        evaluation_results: EvaluationResults
    ) -> str:
        """
        Generate HTML table for single project cashflow analysis.
        
        Args:
            financial_params: Financial parameters containing cash flows and periods
            evaluation_results: Evaluation results containing discount rate
            
        Returns:
            str: HTML table string for cashflow analysis
        """
        try:
            # Prepare cashflow data
            table_data = CashflowTableGenerator.prepare_cashflow_data(
                financial_params, evaluation_results
            )
            
            # Generate CSS styles with enhanced color visibility
            css_styles = f"""
            <style>
            .cashflow-container {{
                margin: 15px 0;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                overflow-x: auto;
            }}
            .cashflow-table-wrapper {{
                overflow-x: auto;
                margin: 10px 0;
                border-radius: 8px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            }}
            .cashflow-table {{
                width: 100%;
                min-width: 600px;
                border-collapse: collapse;
                background-color: white;
            }}
            .cashflow-table th, .cashflow-table td {{
                border: 1px solid #dee2e6;
                padding: 12px 16px;
                text-align: right;
                white-space: nowrap;
            }}
            .cashflow-table th {{
                background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
                font-weight: 600;
                text-align: center;
                color: #495057;
                position: sticky;
                top: 0;
                z-index: 10;
            }}
            .cashflow-table .period-col {{
                text-align: center;
                font-weight: bold;
                background-color: #f1f3f4;
                min-width: 80px;
            }}
            .cashflow-table tbody tr:nth-child(even) {{
                background-color: #f8f9fa;
            }}
            .cashflow-table tbody tr:hover {{
                background-color: #e3f2fd;
                transform: scale(1.01);
                transition: all 0.2s ease;
            }}
            .project-title {{
                color: #495057;
                margin-bottom: 15px;
                font-size: 1.2em;
                font-weight: 700;
                text-align: center;
                padding: 10px;
                background: linear-gradient(135deg, #e3f2fd 0%, #f3e5f5 100%);
                border-radius: 8px;
                border-left: 4px solid #2196f3;
            }}
            {CashflowTableGenerator.get_enhanced_color_css()}
            /* Responsive design for mobile devices */
            @media (max-width: 768px) {{
                .cashflow-container {{
                    margin: 10px 0;
                }}
                .cashflow-table {{
                    font-size: 0.85em;
                    min-width: 500px;
                }}
                .cashflow-table th, .cashflow-table td {{
                    padding: 8px 10px;
                }}
                .project-title {{
                    font-size: 1.1em;
                    padding: 8px;
                }}
            }}
            @media (max-width: 480px) {{
                .cashflow-table {{
                    font-size: 0.8em;
                    min-width: 450px;
                }}
                .cashflow-table th, .cashflow-table td {{
                    padding: 6px 8px;
                }}
                .project-title {{
                    font-size: 1em;
                    padding: 6px;
                }}
            }}
            /* Print styles */
            @media print {{
                .cashflow-container {{
                    break-inside: avoid;
                }}
                .cashflow-table {{
                    font-size: 0.8em;
                }}
                .project-title {{
                    background: none;
                    border: 1px solid #333;
                }}
            }}
            </style>
            """
            
            # Generate table HTML
            html = css_styles
            html += '<div class="cashflow-container">'
            html += f'<div class="project-title">{table_data.project_name} - Cashflow Analysis</div>'
            html += '<div class="cashflow-table-wrapper">'
            html += '<table class="cashflow-table">'
            
            # Table header
            html += '<thead><tr>'
            html += '<th>Period</th>'
            html += '<th>Cash Flow</th>'
            html += '<th>Present Value</th>'
            html += '<th>Cumulative Cash Flow</th>'
            html += '<th>Cumulative Present Value</th>'
            html += '</tr></thead>'
            
            # Table body
            html += '<tbody>'
            for i in range(len(table_data.periods)):
                period = table_data.periods[i]
                cash_flow = table_data.cash_flows[i]
                present_value = table_data.present_values[i]
                cum_cash_flow = table_data.cumulative_cash_flows[i]
                cum_present_value = table_data.cumulative_present_values[i]
                
                html += '<tr>'
                html += f'<td class="period-col">{period}</td>'
                
                # Cash flow with color coding
                cf_class = CashflowTableGenerator.get_value_css_class(cash_flow)
                cf_formatted = CashflowTableGenerator.format_currency(cash_flow)
                html += f'<td class="{cf_class}">{cf_formatted}</td>'
                
                # Present value with color coding
                pv_class = CashflowTableGenerator.get_value_css_class(present_value)
                pv_formatted = CashflowTableGenerator.format_currency(present_value)
                html += f'<td class="{pv_class}">{pv_formatted}</td>'
                
                # Cumulative cash flow with color coding
                ccf_class = CashflowTableGenerator.get_value_css_class(cum_cash_flow)
                ccf_formatted = CashflowTableGenerator.format_currency(cum_cash_flow)
                html += f'<td class="{ccf_class}">{ccf_formatted}</td>'
                
                # Cumulative present value with color coding
                cpv_class = CashflowTableGenerator.get_value_css_class(cum_present_value)
                cpv_formatted = CashflowTableGenerator.format_currency(cum_present_value)
                html += f'<td class="{cpv_class}">{cpv_formatted}</td>'
                
                html += '</tr>'
            
            html += '</tbody></table>'
            html += '</div>'  # Close cashflow-table-wrapper
            html += '</div>'  # Close cashflow-container
            
            return html
            
        except Exception as e:
            # Return error message in case of failure
            return f'<div class="cashflow-container"><p style="color: #d32f2f;">Error generating cashflow table: {str(e)}</p></div>'
    
    @staticmethod
    def generate_comparison_tables(comparison_result: ComparisonResult) -> str:
        """
        Generate HTML tables for multiple project comparison.
        
        Args:
            comparison_result: Comparison result containing multiple alternatives
            
        Returns:
            str: HTML string containing multiple cashflow tables for comparison
        """
        try:
            if not comparison_result.alternatives:
                return '<div class="cashflow-container"><p>No alternatives to compare.</p></div>'
            
            # Generate CSS styles (enhanced with responsive design and horizontal scrolling)
            css_styles = """
            <style>
            .cashflow-container {
                margin: 15px 0;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                overflow-x: auto;
            }
            .comparison-container {
                margin: 20px 0;
            }
            .comparison-title {
                color: #495057 !important;
                margin-bottom: 25px;
                font-size: 1.4em;
                font-weight: 700 !important;
                text-align: center !important;
                padding: 15px;
                background: linear-gradient(135deg, #e8f5e8 0%, #f0f8ff 100%) !important;
                border-radius: 12px;
                border-left: 5px solid #28a745 !important;
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            }
            .alternative-section {
                margin-bottom: 35px;
                border: 2px solid #dee2e6;
                border-radius: 12px;
                padding: 20px;
                background-color: #f8f9fa;
                box-shadow: 0 4px 12px rgba(0,0,0,0.1);
                transition: all 0.3s ease;
            }
            .alternative-section:hover {
                transform: translateY(-2px);
                box-shadow: 0 6px 20px rgba(0,0,0,0.15);
            }
            .recommended-alternative {
                border-color: #28a745;
                background: linear-gradient(135deg, #f8fff9 0%, #e8f5e8 100%);
                box-shadow: 0 4px 16px rgba(40, 167, 69, 0.2);
            }
            .alternative-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 20px;
                padding-bottom: 10px;
                border-bottom: 1px solid #dee2e6;
            }
            .alternative-title {
                color: #495057 !important;
                font-size: 1.2em;
                font-weight: 700 !important;
                margin: 0 !important;
            }
            .recommended-badge {
                background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
                color: white;
                padding: 6px 16px;
                border-radius: 25px;
                font-size: 0.85em;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: 0.5px;
                box-shadow: 0 2px 6px rgba(40, 167, 69, 0.3);
            }
            .cashflow-table-wrapper {
                overflow-x: auto;
                margin: 10px 0;
                border-radius: 8px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            }
            .cashflow-table {
                width: 100%;
                min-width: 600px;
                border-collapse: collapse;
                background-color: white;
            }
            .cashflow-table th, .cashflow-table td {
                border: 1px solid #dee2e6;
                padding: 12px 16px;
                text-align: right;
                white-space: nowrap;
            }
            .cashflow-table th {
                background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%) !important;
                font-weight: 600 !important;
                text-align: center !important;
                color: #495057 !important;
                position: sticky;
                top: 0;
                z-index: 10;
                border: 1px solid #dee2e6 !important;
                padding: 12px 16px !important;
            }
            .cashflow-table .period-col {
                text-align: center;
                font-weight: bold;
                background-color: #f1f3f4;
                min-width: 80px;
            }
            .negative-value {
                color: #dc3545 !important;
                font-weight: 600 !important;
            }
            .positive-value {
                color: #28a745 !important;
                font-weight: 600 !important;
            }
            .cashflow-table .negative-value {
                color: #dc3545 !important;
                font-weight: 600 !important;
            }
            .cashflow-table .positive-value {
                color: #28a745 !important;
                font-weight: 600 !important;
            }
            .cashflow-table td.negative-value {
                color: #dc3545 !important;
                font-weight: 600 !important;
            }
            .cashflow-table td.positive-value {
                color: #28a745 !important;
                font-weight: 600 !important;
            }
            .cashflow-table tbody tr:nth-child(even) {
                background-color: #f8f9fa;
            }
            .cashflow-table tbody tr:hover {
                background-color: #e3f2fd;
                transform: scale(1.01);
                transition: all 0.2s ease;
            }
            /* Responsive design for mobile devices */
            @media (max-width: 768px) {
                .comparison-container {
                    margin: 15px 0;
                }
                .comparison-title {
                    font-size: 1.2em;
                    padding: 12px;
                    margin-bottom: 20px;
                }
                .alternative-section {
                    margin-bottom: 25px;
                    padding: 15px;
                }
                .alternative-header {
                    flex-direction: column;
                    align-items: flex-start;
                    gap: 10px;
                }
                .alternative-title {
                    font-size: 1.1em;
                }
                .recommended-badge {
                    align-self: flex-end;
                    padding: 4px 12px;
                    font-size: 0.8em;
                }
                .cashflow-table {
                    font-size: 0.85em;
                    min-width: 500px;
                }
                .cashflow-table th, .cashflow-table td {
                    padding: 8px 10px;
                }
            }
            @media (max-width: 480px) {
                .comparison-title {
                    font-size: 1.1em;
                    padding: 10px;
                }
                .alternative-section {
                    padding: 12px;
                    margin-bottom: 20px;
                }
                .alternative-title {
                    font-size: 1em;
                }
                .cashflow-table {
                    font-size: 0.8em;
                    min-width: 450px;
                }
                .cashflow-table th, .cashflow-table td {
                    padding: 6px 8px;
                }
            }
            /* High contrast mode support */
            @media (prefers-contrast: high) {
                .negative-value {
                    color: #b71c1c;
                    font-weight: 700;
                }
                .positive-value {
                    color: #1b5e20;
                    font-weight: 700;
                }
                .cashflow-table th, .cashflow-table td {
                    border: 2px solid #333;
                }
                .recommended-alternative {
                    border-color: #1b5e20;
                    border-width: 3px;
                }
            }
            /* Print styles */
            @media print {
                .alternative-section {
                    break-inside: avoid;
                    margin-bottom: 20px;
                }
                .cashflow-table {
                    font-size: 0.8em;
                }
                .comparison-title, .alternative-title {
                    background: none;
                    border: 1px solid #333;
                }
                .recommended-badge {
                    background: #333;
                    color: white;
                }
            }
            /* Enhanced color CSS for comparison tables */
            .cashflow-table td.negative-value,
            .cashflow-table .negative-value,
            .negative-value,
            td.negative-value {
                color: #dc3545 !important;
                font-weight: 600 !important;
                background-color: #fff5f5 !important;
                text-shadow: none !important;
            }
            .cashflow-table td.positive-value,
            .cashflow-table .positive-value,
            .positive-value,
            td.positive-value {
                color: #28a745 !important;
                font-weight: 600 !important;
                background-color: #f0fff4 !important;
                text-shadow: none !important;
            }
            .cashflow-table td {
                color: #212529 !important;
                background-color: white !important;
            }
            .cashflow-table td.period-col {
                color: #495057 !important;
                background-color: #f1f3f4 !important;
                font-weight: bold !important;
            }
            </style>
            """
            
            # Start building HTML
            html = css_styles
            html += '<div class="comparison-container">'
            html += '<div class="comparison-title">Investment Alternatives Comparison</div>'
            
            # Generate table for each alternative
            for i, (financial_params, evaluation_results, investment_decision) in enumerate(comparison_result.alternatives):
                # Determine if this is the recommended alternative
                is_recommended = (i == comparison_result.recommended_alternative)
                
                # Create section for this alternative
                section_class = "alternative-section"
                if is_recommended:
                    section_class += " recommended-alternative"
                
                html += f'<div class="{section_class}">'
                
                # Alternative header with title and recommendation badge
                html += '<div class="alternative-header">'
                html += f'<h4 class="alternative-title">{financial_params.project_name}</h4>'
                if is_recommended:
                    html += '<span class="recommended-badge">RECOMMENDED</span>'
                html += '</div>'
                
                # Generate cashflow table for this alternative
                table_data = CashflowTableGenerator.prepare_cashflow_data(
                    financial_params, evaluation_results
                )
                
                html += '<div class="cashflow-table-wrapper">'
                html += '<table class="cashflow-table">'
                
                # Table header
                html += '<thead><tr>'
                html += '<th>Period</th>'
                html += '<th>Cash Flow</th>'
                html += '<th>Present Value</th>'
                html += '<th>Cumulative Cash Flow</th>'
                html += '<th>Cumulative Present Value</th>'
                html += '</tr></thead>'
                
                # Table body
                html += '<tbody>'
                for j in range(len(table_data.periods)):
                    period = table_data.periods[j]
                    cash_flow = table_data.cash_flows[j]
                    present_value = table_data.present_values[j]
                    cum_cash_flow = table_data.cumulative_cash_flows[j]
                    cum_present_value = table_data.cumulative_present_values[j]
                    
                    html += '<tr>'
                    html += f'<td class="period-col">{period}</td>'
                    
                    # Cash flow with color coding
                    cf_class = CashflowTableGenerator.get_value_css_class(cash_flow)
                    cf_formatted = CashflowTableGenerator.format_currency(cash_flow)
                    html += f'<td class="{cf_class}">{cf_formatted}</td>'
                    
                    # Present value with color coding
                    pv_class = CashflowTableGenerator.get_value_css_class(present_value)
                    pv_formatted = CashflowTableGenerator.format_currency(present_value)
                    html += f'<td class="{pv_class}">{pv_formatted}</td>'
                    
                    # Cumulative cash flow with color coding
                    ccf_class = CashflowTableGenerator.get_value_css_class(cum_cash_flow)
                    ccf_formatted = CashflowTableGenerator.format_currency(cum_cash_flow)
                    html += f'<td class="{ccf_class}">{ccf_formatted}</td>'
                    
                    # Cumulative present value with color coding
                    cpv_class = CashflowTableGenerator.get_value_css_class(cum_present_value)
                    cpv_formatted = CashflowTableGenerator.format_currency(cum_present_value)
                    html += f'<td class="{cpv_class}">{cpv_formatted}</td>'
                    
                    html += '</tr>'
                
                html += '</tbody></table>'
                html += '</div>'  # Close cashflow-table-wrapper
                html += '</div>'  # Close alternative-section
            
            html += '</div>'  # Close comparison-container
            
            return html
            
        except Exception as e:
            # Return error message in case of failure
            return f'<div class="cashflow-container"><p style="color: #d32f2f;">Error generating comparison tables: {str(e)}</p></div>'