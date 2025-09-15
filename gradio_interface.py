"""
Gradio web interface for the AI Investment Evaluator system.

This module provides the web interface components for users to input project
descriptions and view investment evaluation results.
"""

import gradio as gr
from typing import Dict, Any, Optional, Tuple
from models import ProjectInput, Config
from cashflow_tables import CashflowTableGenerator
from export_utils import InvestmentReportExporter
import os


def create_gradio_interface() -> gr.Interface:
    """
    Create and configure the Gradio web interface for investment evaluation.
    
    Returns:
        gr.Interface: Configured Gradio interface
    """
    
    # Define placeholder text for project description input
    project_description_placeholder = """Example: 
    
Project Alpha requires an initial investment of $100,000. 
It will generate cash flows of $30,000 in year 1, $40,000 in year 2, 
$50,000 in year 3, and $35,000 in year 4.

Or try:

Manufacturing Equipment Project needs $250,000 upfront investment.
Expected returns: Year 1: $75,000, Year 2: $85,000, Year 3: $95,000, Year 4: $80,000."""
    
    # Create input components
    with gr.Blocks(title="AI Investment Evaluator", theme=gr.themes.Soft()) as interface:
        
        # Header
        gr.Markdown("# AI Investment Evaluator")
        gr.Markdown("Evaluate investment projects using natural language descriptions. The system will calculate NPV and IRR to provide investment recommendations.")
        
        with gr.Row():
            with gr.Column(scale=2):
                # Project description input
                project_description = gr.Textbox(
                    label="Project Description",
                    placeholder=project_description_placeholder,
                    lines=8,
                    max_lines=15,
                    info="Describe your investment project including initial investment and expected cash flows over time."
                )
                
                # Discount rate input
                discount_rate = gr.Number(
                    label="Discount Rate (%)",
                    value=Config.get_discount_rate() * 100,  # Convert to percentage for display
                    minimum=0,
                    maximum=100,
                    step=0.1,
                    info="The hurdle rate for investment decisions (default: 10%)"
                )
                
                # Submit button
                submit_btn = gr.Button("Evaluate Project", variant="primary", size="lg")
                
            with gr.Column(scale=3):
                # Output components
                gr.Markdown("## Evaluation Results")
                
                # Project name display
                project_name_output = gr.Textbox(
                    label="Project Name",
                    interactive=False,
                    visible=False
                )
                
                # Financial metrics display
                with gr.Row():
                    npv_output = gr.Number(
                        label="Net Present Value (NPV)",
                        interactive=False,
                        visible=False,
                        info="NPV > 0 indicates a profitable project"
                    )
                    
                    irr_output = gr.Number(
                        label="Internal Rate of Return (IRR %)",
                        interactive=False,
                        visible=False,
                        info="IRR should exceed the discount rate"
                    )
                
                # Recommendation display
                recommendation_output = gr.Textbox(
                    label="Investment Recommendation",
                    interactive=False,
                    visible=False
                )
                
                # Cashflow table display
                cashflow_table_output = gr.HTML(
                    label="Cashflow Analysis",
                    visible=False
                )
                
                # Detailed analysis display
                analysis_output = gr.Textbox(
                    label="Detailed Analysis",
                    lines=6,
                    max_lines=10,
                    interactive=False,
                    visible=False,
                    info="Comprehensive reasoning behind the investment decision"
                )
                
                # Status/Error display
                status_output = gr.Textbox(
                    label="Status",
                    interactive=False,
                    visible=False
                )
                
                # Export buttons (initially hidden)
                with gr.Row(visible=False) as export_row:
                    export_pdf_btn = gr.Button("📄 Export to PDF", variant="secondary")
                    export_excel_btn = gr.Button("📊 Export to Excel", variant="secondary")
                
                # File download components
                pdf_download = gr.File(label="PDF Report", visible=False)
                excel_download = gr.File(label="Excel Report", visible=False)
        
        # Examples section
        gr.Markdown("## Example Projects")
        
        examples = gr.Examples(
            examples=[
                [
                    "Solar Panel Installation Project requires $50,000 initial investment. Expected cash flows: Year 1: $15,000, Year 2: $18,000, Year 3: $20,000, Year 4: $22,000.",
                    10.0
                ],
                [
                    "Software Development Project needs $75,000 upfront. Projected returns: Year 1: $25,000, Year 2: $30,000, Year 3: $35,000.",
                    12.0
                ],
                [
                    "Equipment Upgrade costs $120,000 initially. Expected benefits: Year 1: $40,000, Year 2: $45,000, Year 3: $50,000, Year 4: $30,000.",
                    8.0
                ]
            ],
            inputs=[project_description, discount_rate],
            label="Click on an example to try it out"
        )
        
        # Main evaluation function that calls the CrewAI workflow
        def evaluate_project(description: str, rate: float) -> Tuple[str, str, str, str, str, str, str]:
            """
            Evaluate an investment project using the CrewAI workflow.
            
            Args:
                description: Project description
                rate: Discount rate as percentage
                
            Returns:
                Tuple of output values for Gradio components
            """
            # Validate inputs
            validation_error = validate_inputs(description, rate)
            if validation_error:
                return show_error_message(validation_error)
            
            # Show processing status
            processing_status = gr.update(value="Processing project evaluation... This may take a moment.", visible=True)
            
            try:
                # Import the workflow and comparison modules here to avoid circular imports
                from agents import InvestmentEvaluationWorkflow
                from comparison import ComparisonDetector
                
                # Convert percentage to decimal for workflow
                discount_rate_decimal = rate / 100.0
                
                # Create workflow
                workflow = InvestmentEvaluationWorkflow(discount_rate=discount_rate_decimal)
                
                # Check if this is a comparison scenario
                if ComparisonDetector.is_comparison_scenario(description):
                    # Execute comparison workflow
                    comparison_result = workflow.execute_comparison_workflow(description)
                    
                    # Format comparison results for display
                    return format_comparison_results(comparison_result)
                else:
                    # Execute single project workflow
                    financial_params, evaluation_results, investment_decision = workflow.execute_workflow(description)
                    
                    # Format single project results for display
                    return format_financial_results(
                        financial_params=financial_params,
                        evaluation_results=evaluation_results,
                        investment_decision=investment_decision
                    )
                
            except Exception as e:
                # Handle any errors during workflow execution
                error_message = f"Evaluation failed: {str(e)}"
                return show_error_message(error_message)
        
        # Store current results for export (using state)
        current_results = gr.State()
        
        # Export functions
        def export_to_pdf_handler(results_data):
            """Handle PDF export request."""
            if not results_data:
                return gr.update(visible=False)
            
            try:
                if results_data.get('is_comparison'):
                    # Export comparison results
                    filename = InvestmentReportExporter.export_comparison_to_pdf(
                        results_data['comparison_result']
                    )
                else:
                    # Export single project results
                    filename = InvestmentReportExporter.export_to_pdf(
                        results_data['financial_params'],
                        results_data['evaluation_results'],
                        results_data['investment_decision']
                    )
                
                return gr.update(value=filename, visible=True)
            except Exception as e:
                print(f"PDF export failed: {e}")
                return gr.update(visible=False)
        
        def export_to_excel_handler(results_data):
            """Handle Excel export request."""
            if not results_data:
                return gr.update(visible=False)
            
            try:
                if results_data.get('is_comparison'):
                    # Export comparison results
                    filename = InvestmentReportExporter.export_comparison_to_excel(
                        results_data['comparison_result']
                    )
                else:
                    # Export single project results
                    filename = InvestmentReportExporter.export_to_excel(
                        results_data['financial_params'],
                        results_data['evaluation_results'],
                        results_data['investment_decision']
                    )
                
                return gr.update(value=filename, visible=True)
            except Exception as e:
                print(f"Excel export failed: {e}")
                return gr.update(visible=False)
        
        # Enhanced evaluation function that also handles export state
        def evaluate_project_with_export(description: str, rate: float):
            """
            Evaluate project and prepare export data.
            
            Returns:
                Tuple of display values plus export row visibility and results state
            """
            # Get evaluation results
            display_results = evaluate_project(description, rate)
            
            # Check if evaluation was successful (no error in status)
            if display_results[6].get('visible', False):  # status_output visible means error
                return display_results + (gr.update(visible=False), None)
            
            try:
                # Re-run evaluation to get raw results for export
                from agents import InvestmentEvaluationWorkflow
                from comparison import ComparisonDetector
                
                discount_rate_decimal = rate / 100.0
                workflow = InvestmentEvaluationWorkflow(discount_rate=discount_rate_decimal)
                
                if ComparisonDetector.is_comparison_scenario(description):
                    comparison_result = workflow.execute_comparison_workflow(description)
                    results_data = {
                        'is_comparison': True,
                        'comparison_result': comparison_result
                    }
                else:
                    financial_params, evaluation_results, investment_decision = workflow.execute_workflow(description)
                    results_data = {
                        'is_comparison': False,
                        'financial_params': financial_params,
                        'evaluation_results': evaluation_results,
                        'investment_decision': investment_decision
                    }
                
                # Show export buttons and store results
                return display_results + (gr.update(visible=True), results_data)
                
            except Exception as e:
                # If we can't prepare export data, hide export buttons
                return display_results + (gr.update(visible=False), None)
        
        # Connect submit button to enhanced evaluation function
        submit_btn.click(
            fn=evaluate_project_with_export,
            inputs=[project_description, discount_rate],
            outputs=[
                project_name_output,
                npv_output,
                irr_output,
                recommendation_output,
                cashflow_table_output,
                analysis_output,
                status_output,
                export_row,
                current_results
            ]
        )
        
        # Connect export buttons
        export_pdf_btn.click(
            fn=export_to_pdf_handler,
            inputs=[current_results],
            outputs=[pdf_download]
        )
        
        export_excel_btn.click(
            fn=export_to_excel_handler,
            inputs=[current_results],
            outputs=[excel_download]
        )
    
    return interface


def format_comparison_results(comparison_result) -> Tuple[str, str, str, str, str, str, str]:
    """
    Format comparison evaluation results for display in Gradio components.
    
    Args:
        comparison_result: ComparisonResult object containing multiple alternatives
        
    Returns:
        Tuple of formatted values for Gradio output components
    """
    # Get the recommended alternative
    recommended_idx = comparison_result.recommended_alternative
    recommended_params, recommended_results, recommended_decision = comparison_result.alternatives[recommended_idx]
    
    # Create project name showing it's a comparison
    project_name = f"Comparison: {len(comparison_result.alternatives)} Alternatives"
    
    # Use the recommended alternative's NPV and IRR for the main display
    npv = recommended_results.npv
    
    # Handle undetermined IRR in comparison results
    import math
    if math.isnan(recommended_results.irr):
        irr_percentage = "Undetermined"
    else:
        irr_percentage = recommended_results.irr * 100
    
    # Create recommendation display
    recommendation_display = f"✅ {recommended_params.project_name}"
    
    # Create detailed comparison analysis
    analysis_text = f"""COMPARISON ANALYSIS

{comparison_result.comparison_summary}

DETAILED BREAKDOWN:
"""
    
    for i, (params, results, decision) in enumerate(comparison_result.alternatives):
        status_icon = "✅" if decision.recommendation == "APPROVE" else "❌"
        analysis_text += f"""
{status_icon} {params.project_name}:
  • Investment: ${params.initial_investment:,.2f}
  • NPV: ${results.npv:,.2f}
  • IRR: {results.irr:.1%}
  • Status: {decision.recommendation}
"""
    
    analysis_text += f"""
RECOMMENDATION: {recommended_params.project_name} is the best choice."""
    
    # Generate comparison cashflow tables HTML
    comparison_tables_html = ""
    try:
        comparison_tables_html = CashflowTableGenerator.generate_comparison_tables(comparison_result)
    except Exception as e:
        # If table generation fails, log error but continue
        print(f"Warning: Comparison cashflow tables generation failed: {e}")
        comparison_tables_html = ""
    
    return (
        gr.update(value=project_name, visible=True),  # project_name_output
        gr.update(value=npv, visible=True),  # npv_output (numeric)
        gr.update(value=irr_percentage, visible=True),  # irr_output (percentage)
        gr.update(value=recommendation_display, visible=True),  # recommendation_output
        gr.update(value=comparison_tables_html, visible=bool(comparison_tables_html)),  # cashflow_table_output
        gr.update(value=analysis_text, visible=True),  # analysis_output
        gr.update(visible=False)  # status_output (hide when showing results)
    )


def format_financial_results(
    financial_params,
    evaluation_results,
    investment_decision
) -> Tuple[str, str, str, str, str, str, str]:
    """
    Format financial evaluation results for display in Gradio components.
    
    Args:
        financial_params: FinancialParameters object
        evaluation_results: EvaluationResults object
        investment_decision: InvestmentDecision object
        
    Returns:
        Tuple of formatted values for Gradio output components
    """
    # Extract values from objects
    project_name = financial_params.project_name
    npv = evaluation_results.npv
    irr = evaluation_results.irr
    recommendation = investment_decision.recommendation
    reasoning = investment_decision.reasoning
    npv_status = investment_decision.npv_status
    irr_status = investment_decision.irr_status
    
    # Format IRR as percentage, handling undetermined IRR
    import math
    if math.isnan(irr):
        irr_percentage = "Undetermined"
    else:
        irr_percentage = irr * 100
    
    # Generate cashflow table HTML
    cashflow_table_html = ""
    try:
        cashflow_table_html = CashflowTableGenerator.generate_single_project_table(
            financial_params, evaluation_results
        )
    except Exception as e:
        # If table generation fails, log error but continue
        print(f"Warning: Cashflow table generation failed: {e}")
        cashflow_table_html = ""
    
    # Create comprehensive analysis text
    analysis_text = f"""NPV Analysis: {npv_status}

IRR Analysis: {irr_status}

Decision Reasoning:
{reasoning}"""
    
    # Determine recommendation color/style (will be handled by CSS in future)
    recommendation_display = f"{recommendation}"
    if recommendation == "APPROVE":
        recommendation_display = f"✅ {recommendation}"
    else:
        recommendation_display = f"❌ {recommendation}"
    
    return (
        gr.update(value=project_name, visible=True),  # project_name_output
        gr.update(value=npv, visible=True),  # npv_output (numeric)
        gr.update(value=irr_percentage, visible=True),  # irr_output (percentage)
        gr.update(value=recommendation_display, visible=True),  # recommendation_output
        gr.update(value=cashflow_table_html, visible=bool(cashflow_table_html)),  # cashflow_table_output
        gr.update(value=analysis_text, visible=True),  # analysis_output
        gr.update(visible=False)  # status_output (hide when showing results)
    )


def show_error_message(error_message: str) -> Tuple[str, str, str, str, str, str, str]:
    """
    Format error message for display in Gradio interface.
    
    Args:
        error_message: Error message to display
        
    Returns:
        Tuple of values to hide result components and show error
    """
    return (
        gr.update(visible=False),  # project_name_output
        gr.update(visible=False),  # npv_output
        gr.update(visible=False),  # irr_output
        gr.update(visible=False),  # recommendation_output
        gr.update(visible=False),  # cashflow_table_output
        gr.update(visible=False),  # analysis_output
        gr.update(value=f"Error: {error_message}", visible=True)  # status_output
    )


def validate_inputs(description: str, discount_rate: float) -> Optional[str]:
    """
    Validate user inputs before processing.
    
    Args:
        description: Project description
        discount_rate: Discount rate as percentage
        
    Returns:
        Error message if validation fails, None if inputs are valid
    """
    if not description or not description.strip():
        return "Please enter a project description."
    
    if discount_rate < 0:
        return "Discount rate cannot be negative."
    
    if discount_rate > 100:
        return "Discount rate cannot exceed 100%."
    
    return None


# Main interface creation function for external use
def create_interface() -> gr.Interface:
    """
    Main function to create the Gradio interface.
    
    Returns:
        gr.Interface: Configured Gradio interface ready for launch
    """
    return create_gradio_interface()


if __name__ == "__main__":
    # For testing the interface components
    interface = create_gradio_interface()
    interface.launch(debug=True, share=False)