#!/usr/bin/env python3
"""
Demo interface for the AI Investment Evaluator with manual parameter extraction.

This provides a working interface while the agent issues are being resolved.
"""

import gradio as gr
import re
from typing import Tuple, Optional
from models import FinancialParameters, EvaluationResults, InvestmentDecision, Config
from tools import calculate_npv_func, calculate_irr_func


def word_to_number(word: str) -> int:
    """Convert word numbers to digits."""
    word_to_num = {
        'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
        'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10
    }
    return word_to_num.get(word.lower(), int(word) if word.isdigit() else 0)


def extract_parameters_manually(description: str) -> Optional[FinancialParameters]:
    """
    Extract financial parameters from description using regex patterns.
    This is a fallback while the AI agent issues are resolved.
    """
    try:
        # Extract project name (first sentence or first meaningful phrase)
        project_name = "Investment Project"
        lines = description.strip().split('\n')
        for line in lines:
            line = line.strip()
            if line and not line.startswith('-'):
                # Take first meaningful line as project name
                project_name = line.split('.')[0].strip()
                if 'project' not in project_name.lower():
                    project_name += " Project"
                break
        
        # Extract initial investment
        investment_patterns = [
            r'initial investment of \$?([\d,]+(?:\.\d+)?)\s*(million|thousand)?',
            r'costs? \$?([\d,]+(?:\.\d+)?)\s*(million|thousand)?',
            r'requires? \$?([\d,]+(?:\.\d+)?)\s*(million|thousand)?',
            r'needs? \$?([\d,]+(?:\.\d+)?)\s*(million|thousand)?',
            r'investment[:\s]+\$?([\d,]+(?:\.\d+)?)\s*(million|thousand)?',
        ]
        
        initial_investment = None
        for pattern in investment_patterns:
            match = re.search(pattern, description, re.IGNORECASE)
            if match:
                amount = float(match.group(1).replace(',', ''))
                unit = match.group(2).lower() if match.group(2) else None
                
                # Apply unit multiplier
                if unit == 'million':
                    amount *= 1_000_000
                elif unit == 'thousand':
                    amount *= 1_000
                
                initial_investment = -amount
                break
        
        if initial_investment is None:
            raise ValueError("Could not extract initial investment amount")
        
        # Extract cash flows - try multiple patterns
        cash_flows = {}
        
        # Pattern 1: Year X: $Y format
        year_patterns = [
            r'Year (\d+)[:\s]*\$?([\d,]+(?:\.\d+)?)\s*(million|thousand)?',
            r'year (\d+)[:\s]*\$?([\d,]+(?:\.\d+)?)\s*(million|thousand)?',
        ]
        
        for pattern in year_patterns:
            matches = re.findall(pattern, description, re.IGNORECASE)
            for match in matches:
                year = int(match[0])
                amount = float(match[1].replace(',', ''))
                unit = match[2].lower() if match[2] else None
                
                if unit == 'million':
                    amount *= 1_000_000
                elif unit == 'thousand':
                    amount *= 1_000
                
                cash_flows[year] = amount
        
        # Pattern 2: Annual benefit over X years + terminal value
        if not cash_flows:
            # Look for annual benefit pattern
            annual_patterns = [
                r'annual.*?benefit.*?\$?([\d,]+(?:\.\d+)?)\s*(million|thousand)?.*?over.*?(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s*years?',
                r'annual.*?return.*?\$?([\d,]+(?:\.\d+)?)\s*(million|thousand)?.*?over.*?(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s*years?',
                r'annual.*?cash.*?flow.*?\$?([\d,]+(?:\.\d+)?)\s*(million|thousand)?.*?over.*?(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s*years?',
                r'produce.*?annual.*?benefit.*?\$?([\d,]+(?:\.\d+)?)\s*(million|thousand)?.*?over.*?(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s*years?',
                r'annual.*?\$?([\d,]+(?:\.\d+)?)\s*(million|thousand)?.*?over.*?(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s*years?',
            ]
            
            annual_amount = None
            years = None
            
            for pattern in annual_patterns:
                match = re.search(pattern, description, re.IGNORECASE)
                if match:
                    annual_amount = float(match.group(1).replace(',', ''))
                    unit = match.group(2).lower() if match.group(2) else None
                    years_str = match.group(3)
                    years = word_to_number(years_str)
                    
                    if unit == 'million':
                        annual_amount *= 1_000_000
                    elif unit == 'thousand':
                        annual_amount *= 1_000
                    
                    break
            
            # Look for terminal/salvage value
            terminal_patterns = [
                r'net proceeds.*?\$?([\d,]+(?:\.\d+)?)\s*(million|thousand)?',
                r'salvage.*?value.*?\$?([\d,]+(?:\.\d+)?)\s*(million|thousand)?',
                r'terminal.*?value.*?\$?([\d,]+(?:\.\d+)?)\s*(million|thousand)?',
                r'sale.*?assets.*?\$?([\d,]+(?:\.\d+)?)\s*(million|thousand)?',
            ]
            
            terminal_value = 0
            for pattern in terminal_patterns:
                match = re.search(pattern, description, re.IGNORECASE)
                if match:
                    terminal_value = float(match.group(1).replace(',', ''))
                    unit = match.group(2).lower() if match.group(2) else None
                    
                    if unit == 'million':
                        terminal_value *= 1_000_000
                    elif unit == 'thousand':
                        terminal_value *= 1_000
                    
                    break
            
            # Create cash flows if we found annual pattern
            if annual_amount and years:
                for year in range(1, years + 1):
                    if year == years:  # Last year includes terminal value
                        cash_flows[year] = annual_amount + terminal_value
                    else:
                        cash_flows[year] = annual_amount
        
        if not cash_flows:
            raise ValueError("Could not extract cash flows")
        
        # Create period list and cash flow list
        max_year = max(cash_flows.keys())
        period_list = list(range(max_year + 1))  # 0 to max_year
        cf_list = [initial_investment]  # Period 0 is initial investment
        
        for year in range(1, max_year + 1):
            cf_list.append(cash_flows.get(year, 0))
        
        return FinancialParameters(
            project_name=project_name,
            initial_investment=initial_investment,
            period_list=period_list,
            cf_list=cf_list
        )
        
    except Exception as e:
        print(f"Parameter extraction failed: {e}")
        return None


def evaluate_project_demo(description: str, discount_rate_pct: float) -> Tuple[str, str, str, str, str, str]:
    """
    Evaluate a project using manual parameter extraction and financial calculations.
    """
    try:
        # Validate inputs
        if not description or not description.strip():
            return show_error("Please enter a project description.")
        
        if discount_rate_pct < 0 or discount_rate_pct > 100:
            return show_error("Discount rate must be between 0% and 100%.")
        
        # Convert percentage to decimal
        discount_rate = discount_rate_pct / 100.0
        
        # Extract parameters
        params = extract_parameters_manually(description)
        if params is None:
            return show_error("Could not extract financial parameters from description. Please ensure you include initial investment amount and yearly cash flows.")
        
        # Calculate NPV
        npv = calculate_npv_func(params.period_list, params.cf_list, discount_rate)
        
        # Calculate IRR
        if len(params.period_list) > 1:
            irr = calculate_irr_func(params.initial_investment, params.period_list[1:], params.cf_list[1:])
        else:
            irr = 0.0
        
        # Create evaluation results
        results = EvaluationResults(npv=npv, irr=irr, discount_rate=discount_rate)
        
        # Make decision
        if npv > 0:
            recommendation = "APPROVE"
            reasoning = f"Project should be approved with positive NPV of ${npv:,.2f} and IRR of {irr:.1%} that {'exceeds' if irr > discount_rate else 'is below'} the {discount_rate:.1%} hurdle rate."
            npv_status = f"NPV is positive (${npv:,.2f}), indicating the project creates value."
            irr_status = f"IRR ({irr:.1%}) {'exceeds' if irr > discount_rate else 'is below'} the hurdle rate ({discount_rate:.1%})."
        else:
            recommendation = "REJECT"
            reasoning = f"Project should be rejected with negative NPV of ${npv:,.2f}, indicating value destruction."
            npv_status = f"NPV is negative (${npv:,.2f}), indicating the project destroys value."
            irr_status = f"IRR ({irr:.1%}) is secondary to the negative NPV in decision making."
        
        # Format results
        return format_results(
            project_name=params.project_name,
            npv=results.npv,
            irr=results.irr,
            recommendation=recommendation,
            reasoning=reasoning,
            npv_status=npv_status,
            irr_status=irr_status
        )
        
    except Exception as e:
        return show_error(f"Evaluation failed: {str(e)}")


def format_results(project_name: str, npv: float, irr: float, recommendation: str, reasoning: str, npv_status: str, irr_status: str) -> Tuple[str, str, str, str, str, str]:
    """Format results for display."""
    irr_percentage = irr * 100
    
    analysis_text = f"""NPV Analysis: {npv_status}

IRR Analysis: {irr_status}

Decision Reasoning:
{reasoning}"""
    
    recommendation_display = f"✅ {recommendation}" if recommendation == "APPROVE" else f"❌ {recommendation}"
    
    return (
        gr.update(value=project_name, visible=True),
        gr.update(value=npv, visible=True),
        gr.update(value=irr_percentage, visible=True),
        gr.update(value=recommendation_display, visible=True),
        gr.update(value=analysis_text, visible=True),
        gr.update(visible=False)
    )


def show_error(error_message: str) -> Tuple[str, str, str, str, str, str]:
    """Show error message."""
    return (
        gr.update(visible=False),
        gr.update(visible=False),
        gr.update(visible=False),
        gr.update(visible=False),
        gr.update(visible=False),
        gr.update(value=f"Error: {error_message}", visible=True)
    )


def create_demo_interface():
    """Create the demo Gradio interface."""
    with gr.Blocks(title="AI Investment Evaluator Demo", theme=gr.themes.Soft()) as interface:
        
        gr.Markdown("# AI Investment Evaluator Demo")
        gr.Markdown("Evaluate investment projects using natural language descriptions. This demo uses pattern matching for parameter extraction.")
        
        with gr.Row():
            with gr.Column(scale=2):
                project_description = gr.Textbox(
                    label="Project Description",
                    placeholder="""Example:

Solar Panel Installation Project requires an initial investment of $50,000.
The project will generate the following cash flows:
- Year 1: $18,000
- Year 2: $20,000
- Year 3: $22,000
- Year 4: $24,000""",
                    lines=8,
                    max_lines=15,
                    info="Describe your investment project including initial investment and expected cash flows over time."
                )
                
                discount_rate = gr.Number(
                    label="Discount Rate (%)",
                    value=10.0,
                    minimum=0,
                    maximum=100,
                    step=0.1,
                    info="The hurdle rate for investment decisions (default: 10%)"
                )
                
                submit_btn = gr.Button("Evaluate Project", variant="primary", size="lg")
                
            with gr.Column(scale=3):
                gr.Markdown("## Evaluation Results")
                
                project_name_output = gr.Textbox(
                    label="Project Name",
                    interactive=False,
                    visible=False
                )
                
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
                
                recommendation_output = gr.Textbox(
                    label="Investment Recommendation",
                    interactive=False,
                    visible=False
                )
                
                analysis_output = gr.Textbox(
                    label="Detailed Analysis",
                    lines=6,
                    max_lines=10,
                    interactive=False,
                    visible=False,
                    info="Comprehensive reasoning behind the investment decision"
                )
                
                status_output = gr.Textbox(
                    label="Status",
                    interactive=False,
                    visible=False
                )
        
        gr.Markdown("## Example Projects")
        
        examples = gr.Examples(
            examples=[
                [
                    "Solar Panel Installation Project requires an initial investment of $50,000. Expected cash flows: Year 1: $15,000, Year 2: $18,000, Year 3: $20,000, Year 4: $22,000.",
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
        
        submit_btn.click(
            fn=evaluate_project_demo,
            inputs=[project_description, discount_rate],
            outputs=[
                project_name_output,
                npv_output,
                irr_output,
                recommendation_output,
                analysis_output,
                status_output
            ]
        )
    
    return interface


if __name__ == "__main__":
    print("🚀 Starting AI Investment Evaluator Demo")
    print("This demo uses pattern matching for parameter extraction")
    print("while the AI agent issues are being resolved.")
    
    interface = create_demo_interface()
    interface.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
        debug=True
    )