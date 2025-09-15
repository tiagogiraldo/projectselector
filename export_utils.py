#!/usr/bin/env python3
"""
Export utilities for generating PDF and Excel reports from investment analysis results.
"""

from typing import List, Tuple, Optional
from models import FinancialParameters, EvaluationResults, InvestmentDecision
from comparison import ComparisonResult
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from datetime import datetime
import math
import io
import os

class InvestmentReportExporter:
    """
    Handles export of investment analysis results to PDF and Excel formats.
    """
    
    @staticmethod
    def export_to_pdf(
        financial_params: FinancialParameters,
        evaluation_results: EvaluationResults, 
        investment_decision: InvestmentDecision,
        filename: Optional[str] = None
    ) -> str:
        """
        Export investment analysis to PDF.
        
        Returns:
            str: Path to generated PDF file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_name = financial_params.project_name.replace(' ', '_').replace('/', '_')
            filename = f"investment_report_{safe_name}_{timestamp}.pdf"
        
        # Create PDF document
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=1  # Center alignment
        )
        story.append(Paragraph("Investment Analysis Report", title_style))
        story.append(Spacer(1, 20))
        
        # Project Information
        story.append(Paragraph("Project Information", styles['Heading2']))
        project_info = [
            ["Project Name:", financial_params.project_name],
            ["Analysis Date:", datetime.now().strftime("%B %d, %Y")],
            ["Discount Rate:", f"{evaluation_results.discount_rate:.1%}"],
            ["Time Horizon:", f"{len(financial_params.period_list)} periods"]
        ]
        
        project_table = Table(project_info, colWidths=[2*inch, 3*inch])
        project_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('BACKGROUND', (1, 0), (1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(project_table)
        story.append(Spacer(1, 20))
        
        # Financial Results
        story.append(Paragraph("Financial Analysis Results", styles['Heading2']))
        
        irr_display = "Undetermined" if math.isnan(evaluation_results.irr) else f"{evaluation_results.irr:.2%}"
        
        results_info = [
            ["Net Present Value (NPV):", f"${evaluation_results.npv:,.2f}"],
            ["Internal Rate of Return (IRR):", irr_display],
            ["Investment Decision:", investment_decision.recommendation],
            ["NPV Status:", investment_decision.npv_status],
            ["IRR Status:", investment_decision.irr_status]
        ]
        
        results_table = Table(results_info, colWidths=[2.5*inch, 3.5*inch])
        results_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightblue),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('BACKGROUND', (1, 0), (1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP')
        ]))
        story.append(results_table)
        story.append(Spacer(1, 20))
        
        # Cash Flow Analysis
        story.append(Paragraph("Cash Flow Analysis", styles['Heading2']))
        
        # Prepare cashflow data
        cashflow_data = [["Period", "Cash Flow", "Present Value", "Cumulative CF", "Cumulative PV"]]
        
        cumulative_cf = 0
        cumulative_pv = 0
        
        for i, period in enumerate(financial_params.period_list):
            cash_flow = financial_params.cf_list[i]
            present_value = cash_flow / ((1 + evaluation_results.discount_rate) ** period)
            cumulative_cf += cash_flow
            cumulative_pv += present_value
            
            cashflow_data.append([
                str(period),
                f"${cash_flow:,.2f}",
                f"${present_value:,.2f}",
                f"${cumulative_cf:,.2f}",
                f"${cumulative_pv:,.2f}"
            ])
        
        cashflow_table = Table(cashflow_data, colWidths=[0.8*inch, 1.2*inch, 1.2*inch, 1.2*inch, 1.2*inch])
        cashflow_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(cashflow_table)
        story.append(Spacer(1, 20))
        
        # Investment Recommendation
        story.append(Paragraph("Investment Recommendation", styles['Heading2']))
        recommendation_text = f"""
        <b>Decision:</b> {investment_decision.recommendation}<br/><br/>
        <b>Reasoning:</b> {investment_decision.reasoning}<br/><br/>
        This analysis was conducted using a discount rate of {evaluation_results.discount_rate:.1%} 
        and considers the time value of money in evaluating the project's financial viability.
        """
        story.append(Paragraph(recommendation_text, styles['Normal']))
        
        # Build PDF
        doc.build(story)
        return filename
    
    @staticmethod
    def export_to_excel(
        financial_params: FinancialParameters,
        evaluation_results: EvaluationResults,
        investment_decision: InvestmentDecision,
        filename: Optional[str] = None
    ) -> str:
        """
        Export investment analysis to Excel.
        
        Returns:
            str: Path to generated Excel file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_name = financial_params.project_name.replace(' ', '_').replace('/', '_')
            filename = f"investment_analysis_{safe_name}_{timestamp}.xlsx"
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Summary Sheet
            irr_display = "Undetermined" if math.isnan(evaluation_results.irr) else evaluation_results.irr
            
            summary_data = {
                'Metric': [
                    'Project Name',
                    'Analysis Date', 
                    'Discount Rate',
                    'Time Horizon (periods)',
                    'Net Present Value (NPV)',
                    'Internal Rate of Return (IRR)',
                    'Investment Decision',
                    'NPV Status',
                    'IRR Status',
                    'Reasoning'
                ],
                'Value': [
                    financial_params.project_name,
                    datetime.now().strftime("%Y-%m-%d"),
                    f"{evaluation_results.discount_rate:.2%}",
                    len(financial_params.period_list),
                    evaluation_results.npv,
                    irr_display,
                    investment_decision.recommendation,
                    investment_decision.npv_status,
                    investment_decision.irr_status,
                    investment_decision.reasoning
                ]
            }
            
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            # Cash Flow Analysis Sheet
            cashflow_data = []
            cumulative_cf = 0
            cumulative_pv = 0
            
            for i, period in enumerate(financial_params.period_list):
                cash_flow = financial_params.cf_list[i]
                present_value = cash_flow / ((1 + evaluation_results.discount_rate) ** period)
                cumulative_cf += cash_flow
                cumulative_pv += present_value
                
                cashflow_data.append({
                    'Period': period,
                    'Cash Flow': cash_flow,
                    'Present Value': present_value,
                    'Cumulative Cash Flow': cumulative_cf,
                    'Cumulative Present Value': cumulative_pv
                })
            
            cashflow_df = pd.DataFrame(cashflow_data)
            cashflow_df.to_excel(writer, sheet_name='Cash Flow Analysis', index=False)
            
            # Raw Data Sheet for further analysis
            raw_data = {
                'Parameter': ['Project Name', 'Discount Rate'] + [f'Period {p}' for p in financial_params.period_list],
                'Value': [financial_params.project_name, evaluation_results.discount_rate] + financial_params.cf_list
            }
            
            raw_df = pd.DataFrame(raw_data)
            raw_df.to_excel(writer, sheet_name='Raw Data', index=False)
        
        return filename

    @staticmethod
    def export_comparison_to_pdf(
        comparison_result: ComparisonResult,
        filename: Optional[str] = None
    ) -> str:
        """
        Export comparison analysis to PDF.
        
        Returns:
            str: Path to generated PDF file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"investment_comparison_{timestamp}.pdf"
        
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=1
        )
        story.append(Paragraph("Investment Comparison Report", title_style))
        story.append(Spacer(1, 20))
        
        # Comparison Summary
        story.append(Paragraph("Comparison Summary", styles['Heading2']))
        
        comparison_data = [["Alternative", "NPV", "IRR", "Decision"]]
        
        for financial_params, evaluation_results, investment_decision in comparison_result.alternatives:
            irr_display = "Undetermined" if math.isnan(evaluation_results.irr) else f"{evaluation_results.irr:.2%}"
            comparison_data.append([
                financial_params.project_name,
                f"${evaluation_results.npv:,.2f}",
                irr_display,
                investment_decision.recommendation
            ])
        
        comparison_table = Table(comparison_data, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1.5*inch])
        comparison_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(comparison_table)
        story.append(Spacer(1, 20))
        
        # Recommendation
        story.append(Paragraph("Recommendation", styles['Heading2']))
        
        # Get recommended alternative using index
        recommended_idx = comparison_result.recommended_alternative
        recommended_params, recommended_results, recommended_decision = comparison_result.alternatives[recommended_idx]
        
        rec_text = f"""
        <b>Recommended Alternative:</b> {recommended_params.project_name}<br/><br/>
        <b>Reasoning:</b> {comparison_result.comparison_summary}<br/><br/>
        Analysis Date: {datetime.now().strftime("%B %d, %Y")}
        """
        story.append(Paragraph(rec_text, styles['Normal']))
        
        doc.build(story)
        return filename

    @staticmethod
    def export_comparison_to_excel(
        comparison_result: ComparisonResult,
        filename: Optional[str] = None
    ) -> str:
        """
        Export comparison analysis to Excel.
        
        Returns:
            str: Path to generated Excel file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"investment_comparison_{timestamp}.xlsx"
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Comparison Summary
            comparison_data = []
            for financial_params, evaluation_results, investment_decision in comparison_result.alternatives:
                irr_display = "Undetermined" if math.isnan(evaluation_results.irr) else evaluation_results.irr
                comparison_data.append({
                    'Alternative': financial_params.project_name,
                    'NPV': evaluation_results.npv,
                    'IRR': irr_display,
                    'Discount Rate': evaluation_results.discount_rate,
                    'Decision': investment_decision.recommendation,
                    'NPV Status': investment_decision.npv_status,
                    'IRR Status': investment_decision.irr_status,
                    'Reasoning': investment_decision.reasoning
                })
            
            comparison_df = pd.DataFrame(comparison_data)
            comparison_df.to_excel(writer, sheet_name='Comparison Summary', index=False)
            
            # Recommended Alternative Details
            recommended_idx = comparison_result.recommended_alternative
            rec_params, rec_results, rec_decision = comparison_result.alternatives[recommended_idx]
            
            rec_data = {
                'Metric': [
                    'Recommended Alternative',
                    'NPV',
                    'IRR', 
                    'Decision',
                    'Overall Reasoning',
                    'Analysis Date'
                ],
                'Value': [
                    rec_params.project_name,
                    rec_results.npv,
                    "Undetermined" if math.isnan(rec_results.irr) else rec_results.irr,
                    rec_decision.recommendation,
                    comparison_result.comparison_summary,
                    datetime.now().strftime("%Y-%m-%d")
                ]
            }
            
            rec_df = pd.DataFrame(rec_data)
            rec_df.to_excel(writer, sheet_name='Recommendation', index=False)
        
        return filename