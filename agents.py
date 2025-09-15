"""
CrewAI agents for the AI Investment Evaluator system.

This module defines the specialized agents that handle different aspects
of the investment evaluation process: information extraction, financial
calculation, and decision making.
"""

import os
from dotenv import load_dotenv
from crewai import Agent, Task, Crew
from langchain_ollama import ChatOllama
from typing import Dict, Any, List
import json
from models import FinancialParameters, EvaluationResults, InvestmentDecision
from comparison import ComparisonDetector, AlternativeExtractor, ComparisonResult, compare_alternatives

# Load environment variables to disable telemetry
load_dotenv()


def create_ollama_llm():
    """
    Create and configure the Ollama LLM for use with CrewAI agents.
    
    Returns:
        LLM instance configured for CrewAI
    """
    try:
        # Use CrewAI's LLM class with proper Ollama model naming for LiteLLM
        from crewai import LLM
        return LLM(
            model="ollama/gemma3n:e2b",  # LiteLLM expects ollama/ prefix
            base_url="http://localhost:11434"
        )
    except Exception as e:
        # Fallback: Try direct ChatOllama with ollama prefix
        try:
            from langchain_ollama import ChatOllama
            return ChatOllama(
                model="ollama/gemma3n:e2b",
                base_url="http://localhost:11434",
                verbose=False,
                temperature=0.1
            )
        except Exception as e2:
            # Final fallback: Use ChatOllama without prefix (might not work with newer CrewAI)
            from langchain_ollama import ChatOllama
            return ChatOllama(
                model="gemma3n:e2b",
                base_url="http://localhost:11434",
                verbose=False,
                temperature=0.1
            )


class InformationExtractorAgent:
    """
    CrewAI agent responsible for extracting financial parameters from natural language.
    """
    
    def __init__(self, llm: ChatOllama = None):
        """
        Initialize the Information Extractor agent.
        
        Args:
            llm: Optional LLM instance. If None, creates default Ollama LLM.
        """
        self.llm = llm or create_ollama_llm()
        self.agent = self._create_agent()
    
    def _create_agent(self) -> Agent:
        """
        Create the CrewAI agent with proper configuration.
        
        Returns:
            Agent: Configured CrewAI agent
        """
        return Agent(
            role="Financial Parameter Extraction Specialist",
            goal="Extract structured financial data from natural language project descriptions",
            backstory="""You are an expert in parsing investment project descriptions and 
            identifying key financial parameters. You have extensive experience in analyzing 
            business cases and extracting quantitative data from qualitative descriptions. 
            Your expertise lies in understanding various ways people describe cash flows, 
            investment amounts, and project timelines.""",
            llm=self.llm,
            verbose=False,
            allow_delegation=False
        )
    
    def create_extraction_task(self, project_description: str) -> Task:
        """
        Create a task for extracting financial parameters from a project description.
        
        Args:
            project_description: Natural language description of the investment project
            
        Returns:
            Task: CrewAI task configured for parameter extraction
        """
        task_description = f"""
        Extract the following financial parameters from this project description:
        
        PROJECT DESCRIPTION:
        {project_description}
        
        CRITICAL INSTRUCTION: If the description involves comparing multiple alternatives (e.g., "Xerox and Canon machines"), 
        you must extract parameters for ONLY THE FIRST alternative mentioned. DO NOT combine or add alternatives together.
        
        For the photocopier example: Extract ONLY the Xerox machine data, ignore Canon completely.
        
        You must extract and return EXACTLY these parameters in JSON format:
        
        1. project_name: A short, descriptive name for the project (string)
        2. initial_investment: The upfront investment amount (float, should be negative if it's a cost)
        3. period_list: List of time periods starting from 0 (list of integers, e.g., [0, 1, 2, 3])
        4. cf_list: List of cash flows for each period (list of floats, same length as period_list)
        
        IMPORTANT RULES:
        - period_list must start with 0 and increment by 1 (e.g., [0, 1, 2, 3])
        - cf_list must have the same length as period_list
        - Period 0 represents the initial investment time, so cf_list[0] should be the initial_investment (negative)
        - Periods 1, 2, 3, etc. represent future cash flows (positive or negative)
        - initial_investment should be negative if it represents a cost/outflow
        - USE EXACT VALUES AS GIVEN - DO NOT SCALE, MULTIPLY, OR CONVERT UNITS
        - If a value shows "-$100", use -100, not -100000
        - If a value shows "50", use 50, not 50000
        - Include ALL periods mentioned in the description, even if the cash flow is 0
        - If the description mentions "Year 4: 0", include period 4 with cash flow 0
        
        EXAMPLES:
        For a project with $100,000 initial cost and $30,000 annual returns for 3 years:
        - initial_investment: -100000
        - period_list: [0, 1, 2, 3]
        - cf_list: [-100000, 30000, 30000, 30000]
        
        For tabular data like "0: -$100, 1: 30, 2: 50, 3: 80":
        - initial_investment: -100
        - period_list: [0, 1, 2, 3]
        - cf_list: [-100, 30, 50, 80]
        
        For tabular data with missing values like "0: -$150, 1: 50, 2: 50, 3: 50, 4: 100":
        - initial_investment: -150
        - period_list: [0, 1, 2, 3, 4]
        - cf_list: [-150, 50, 50, 50, 100]
        
        Return your response as a valid JSON object with exactly these four keys:
        {{"project_name": "...", "initial_investment": ..., "period_list": [...], "cf_list": [...]}}
        
        Do not include any explanation or additional text, just the JSON object.
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="JSON object containing project_name, initial_investment, period_list, and cf_list"
        )
    
    def extract_multiple_alternatives(self, project_description: str) -> List[FinancialParameters]:
        """
        Extract financial parameters for multiple alternatives from a comparison description.
        
        Args:
            project_description: Natural language description containing multiple alternatives
            
        Returns:
            List[FinancialParameters]: List of extracted parameters for each alternative
            
        Raises:
            ValueError: If extraction fails or no alternatives are found
        """
        # First, detect if this is a comparison scenario
        if not ComparisonDetector.is_comparison_scenario(project_description):
            raise ValueError("Description does not contain multiple alternatives for comparison")
        
        # Extract alternative names
        alternative_names = ComparisonDetector.extract_alternative_names(project_description)
        if len(alternative_names) < 2:
            raise ValueError(f"Expected at least 2 alternatives, found {len(alternative_names)}: {alternative_names}")
        
        # Split description by alternatives
        alternative_descriptions = AlternativeExtractor.split_description_by_alternative(
            project_description, alternative_names
        )
        
        # Extract parameters for each alternative
        extracted_alternatives = []
        for alt_name in alternative_names:
            if alt_name in alternative_descriptions:
                try:
                    # Extract parameters for this specific alternative
                    alt_description = alternative_descriptions[alt_name]
                    alt_params = self.extract_parameters(alt_description)
                    
                    # Update project name to include alternative name (avoid duplication)
                    if alt_name.lower() not in alt_params.project_name.lower():
                        alt_params.project_name = f"{alt_name} {alt_params.project_name}"
                    else:
                        # If the alternative name is already in the project name, use it as is
                        # But clean up any duplication like "Project Project A" -> "Project A"
                        if alt_params.project_name.startswith("Project ") and alt_name.startswith("Project "):
                            alt_params.project_name = alt_name
                        else:
                            alt_params.project_name = alt_params.project_name
                    
                    extracted_alternatives.append(alt_params)
                    
                except Exception as e:
                    raise ValueError(f"Failed to extract parameters for {alt_name}: {str(e)}")
        
        if not extracted_alternatives:
            raise ValueError("No alternatives could be successfully extracted")
        
        return extracted_alternatives

    def extract_parameters(self, project_description: str) -> FinancialParameters:
        """
        Extract financial parameters from a project description.
        
        Args:
            project_description: Natural language description of the investment project
            
        Returns:
            FinancialParameters: Extracted and validated financial parameters
            
        Raises:
            ValueError: If extraction fails or parameters are invalid
        """
        # Create a crew with just this agent and task
        task = self.create_extraction_task(project_description)
        crew = Crew(
            agents=[self.agent],
            tasks=[task],
            verbose=False
        )
        
        # Execute the task
        try:
            result = crew.kickoff()
            
            # Parse the JSON result
            if hasattr(result, 'raw'):
                result_text = result.raw
            else:
                result_text = str(result)
            
            # Clean up the result text to extract JSON
            result_text = result_text.strip()
            
            # Look for JSON in markdown code blocks
            if '```json' in result_text:
                # Extract content between ```json and ```
                start = result_text.find('```json') + 7
                end = result_text.find('```', start)
                if end != -1:
                    result_text = result_text[start:end].strip()
                else:
                    result_text = result_text[start:].strip()
            elif '```' in result_text:
                # Extract content between ``` and ```
                start = result_text.find('```') + 3
                end = result_text.find('```', start)
                if end != -1:
                    result_text = result_text[start:end].strip()
                else:
                    result_text = result_text[start:].strip()
            else:
                # Look for JSON object in the text
                import re
                # Find JSON object pattern
                json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
                if json_match:
                    result_text = json_match.group(0)
            
            # Parse JSON
            try:
                extracted_data = json.loads(result_text)
            except json.JSONDecodeError as e:
                raise ValueError(f"Failed to parse extraction result as JSON: {e}. Result: {result_text}")
            
            # Validate required keys and handle common typos
            required_keys = ['project_name', 'initial_investment', 'period_list', 'cf_list']
            
            # Handle common typos in the response
            if 'initiaal_investment' in extracted_data:
                extracted_data['initial_investment'] = extracted_data.pop('initiaal_investment')
            if 'intial_investment' in extracted_data:
                extracted_data['initial_investment'] = extracted_data.pop('intial_investment')
            if 'inatial_investment' in extracted_data:
                extracted_data['initial_investment'] = extracted_data.pop('inatial_investment')
            if 'initial_investmment' in extracted_data:
                extracted_data['initial_investment'] = extracted_data.pop('initial_investmment')
            if 'initiaal_investmient' in extracted_data:
                extracted_data['initial_investment'] = extracted_data.pop('initiaal_investmient')
            if 'initial_investmient' in extracted_data:
                extracted_data['initial_investment'] = extracted_data.pop('initial_investmient')
            if 'initiaal_investmment' in extracted_data:
                extracted_data['initial_investment'] = extracted_data.pop('initiaal_investmment')
            
            missing_keys = [key for key in required_keys if key not in extracted_data]
            if missing_keys:
                raise ValueError(f"Missing required parameters: {missing_keys}. Available keys: {list(extracted_data.keys())}")
            
            # Create and validate FinancialParameters object
            return FinancialParameters(
                project_name=extracted_data['project_name'],
                initial_investment=extracted_data['initial_investment'],
                period_list=extracted_data['period_list'],
                cf_list=extracted_data['cf_list']
            )
            
        except Exception as e:
            raise ValueError(f"Parameter extraction failed: {str(e)}")


class EvaluatorAgent:
    """
    CrewAI agent responsible for performing financial calculations (NPV and IRR).
    """
    
    def __init__(self, llm: ChatOllama = None):
        """
        Initialize the Evaluator agent.
        
        Args:
            llm: Optional LLM instance. If None, creates default Ollama LLM.
        """
        self.llm = llm or create_ollama_llm()
        self.agent = self._create_agent()
    
    def _create_agent(self) -> Agent:
        """
        Create the CrewAI agent with proper configuration.
        
        Returns:
            Agent: Configured CrewAI agent for financial calculations
        """
        return Agent(
            role="Financial Analysis Specialist",
            goal="Calculate NPV and IRR using extracted parameters and provide accurate financial analysis",
            backstory="""You are an expert in financial modeling and investment analysis with 
            extensive experience in calculating Net Present Value (NPV) and Internal Rate of 
            Return (IRR). You understand the mathematical formulas and can perform these 
            calculations accurately. You provide clear, structured results in JSON format.""",
            llm=self.llm,
            verbose=False,
            allow_delegation=False
        )
    
    def create_evaluation_task(self, financial_params: FinancialParameters, discount_rate: float) -> Task:
        """
        Create a task for evaluating financial parameters using NPV and IRR calculations.
        
        Args:
            financial_params: Extracted financial parameters
            discount_rate: Discount rate for NPV calculation
            
        Returns:
            Task: CrewAI task configured for financial evaluation
        """
        task_description = f"""
        Perform financial analysis on the following project parameters:
        
        PROJECT: {financial_params.project_name}
        INITIAL INVESTMENT: {financial_params.initial_investment}
        PERIODS: {financial_params.period_list}
        CASH FLOWS: {financial_params.cf_list}
        DISCOUNT RATE: {discount_rate}
        
        You must perform the following calculations:
        
        1. Calculate NPV using the calculate_npv tool with:
           - period_list: {financial_params.period_list}
           - cf_list: {financial_params.cf_list}
           - discount_rate: {discount_rate}
        
        2. Calculate IRR using the calculate_irr tool with:
           - initial_investment: {financial_params.initial_investment}
           - period_list: {financial_params.period_list[1:] if financial_params.period_list[0] == 0 else financial_params.period_list}
           - cf_list: {financial_params.cf_list[1:] if financial_params.period_list[0] == 0 else financial_params.cf_list}
        
        IMPORTANT INSTRUCTIONS:
        - First, use the calculate_npv tool with the extracted parameters and discount rate: {discount_rate}
        - Then, use the calculate_irr tool with the extracted parameters (exclude period 0 from IRR calculation)
        - After using both tools and getting the results, return a JSON object with exactly these keys: npv, irr, discount_rate
        - Include the discount_rate used in your response: {discount_rate}
        - Round NPV to 2 decimal places and IRR to 4 decimal places
        
        WORKFLOW:
        1. Use calculate_npv tool to get NPV
        2. Use calculate_irr tool to get IRR
        3. Return JSON object with both results
        
        Your final response must be a valid JSON object:
        {{"npv": <calculated_npv>, "irr": <calculated_irr>, "discount_rate": {discount_rate}}}
        
        Do not include any explanation or additional text, just the JSON object.
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="JSON object containing npv, irr, and discount_rate values"
        )
    
    def evaluate_project(self, financial_params: FinancialParameters, discount_rate: float) -> EvaluationResults:
        """
        Evaluate a project using NPV and IRR calculations.
        
        Args:
            financial_params: Extracted financial parameters
            discount_rate: Discount rate for NPV calculation
            
        Returns:
            EvaluationResults: Calculated NPV, IRR, and discount rate
            
        Raises:
            ValueError: If evaluation fails or results are invalid
        """
        try:
            # Use the tool functions directly for reliable calculations
            from tools import calculate_npv_func, calculate_irr_func
            
            # Calculate NPV
            npv = calculate_npv_func(
                financial_params.period_list, 
                financial_params.cf_list, 
                discount_rate
            )
            
            # Calculate IRR (exclude period 0 from IRR calculation)
            if financial_params.period_list[0] == 0:
                irr_periods = financial_params.period_list[1:]
                irr_cash_flows = financial_params.cf_list[1:]
                initial_investment = financial_params.initial_investment
            else:
                irr_periods = financial_params.period_list
                irr_cash_flows = financial_params.cf_list
                initial_investment = financial_params.cf_list[0]
            
            irr = calculate_irr_func(initial_investment, irr_periods, irr_cash_flows)
            
            # Handle undetermined IRR (NaN)
            import math
            if math.isnan(irr):
                # Keep IRR as NaN to indicate it's undetermined
                irr_rounded = irr
            else:
                irr_rounded = round(irr, 4)
            
            # Create and return evaluation results
            return EvaluationResults(
                npv=round(npv, 2),
                irr=irr_rounded,
                discount_rate=discount_rate
            )
            
        except Exception as e:
            raise ValueError(f"Financial evaluation failed: {str(e)}")


def create_information_extractor() -> InformationExtractorAgent:
    """
    Factory function to create an Information Extractor agent.
    
    Returns:
        InformationExtractorAgent: Configured agent instance
    """
    return InformationExtractorAgent()


class DecisionMakerAgent:
    """
    CrewAI agent responsible for making investment decisions based on NPV and IRR analysis.
    """
    
    def __init__(self, llm: ChatOllama = None):
        """
        Initialize the Decision Maker agent.
        
        Args:
            llm: Optional LLM instance. If None, creates default Ollama LLM.
        """
        self.llm = llm or create_ollama_llm()
        self.agent = self._create_agent()
    
    def _create_agent(self) -> Agent:
        """
        Create the CrewAI agent with proper configuration.
        
        Returns:
            Agent: Configured CrewAI agent
        """
        return Agent(
            role="Investment Decision Specialist",
            goal="Apply investment criteria and generate clear recommendations based on NPV and IRR analysis",
            backstory="""You are a senior investment analyst with extensive expertise in 
            project evaluation and portfolio management. You have years of experience applying 
            financial criteria to make sound investment decisions. You understand that NPV > 0 
            indicates a profitable project and that IRR should exceed the hurdle rate for 
            acceptable returns. You provide clear, well-reasoned recommendations that help 
            stakeholders make informed investment decisions.""",
            llm=self.llm,
            verbose=False,
            allow_delegation=False
        )
    
    def create_decision_task(self, financial_params: FinancialParameters, evaluation_results: EvaluationResults) -> Task:
        """
        Create a task for making investment decisions based on evaluation results.
        
        Args:
            financial_params: Original financial parameters
            evaluation_results: NPV and IRR calculation results
            
        Returns:
            Task: CrewAI task configured for investment decision making
        """
        task_description = f"""
        Make an investment decision for the following project based on financial analysis:
        
        PROJECT: {financial_params.project_name}
        INITIAL INVESTMENT: {financial_params.initial_investment}
        
        FINANCIAL ANALYSIS RESULTS:
        NPV: {evaluation_results.npv}
        IRR: {evaluation_results.irr}
        DISCOUNT RATE (HURDLE RATE): {evaluation_results.discount_rate}
        
        Apply the following investment criteria:
        
        1. NPV CRITERIA:
           - If NPV > 0: Project creates value and should be APPROVED
           - If NPV <= 0: Project destroys value and should be REJECTED
        
        2. IRR CRITERIA:
           - If IRR > discount_rate: Project exceeds hurdle rate (positive signal)
           - If IRR <= discount_rate: Project does not meet minimum return requirement (negative signal)
        
        3. DECISION LOGIC:
           - Primary criterion: NPV > 0 for approval
           - Secondary validation: IRR comparison with hurdle rate
           - Final recommendation: APPROVE or REJECT
        
        INSTRUCTIONS:
        - Make a clear APPROVE or REJECT recommendation
        - Provide detailed reasoning explaining your decision
        - Explain the NPV status (positive/negative and what it means)
        - Explain the IRR status (above/below hurdle rate and what it means)
        - Be specific about the financial metrics that drove your decision
        
        Return your response as a valid JSON object with exactly these keys:
        {{
            "recommendation": "APPROVE" or "REJECT",
            "reasoning": "Detailed explanation of the decision",
            "npv_status": "Description of NPV evaluation result",
            "irr_status": "Description of IRR evaluation result"
        }}
        
        Do not include any explanation or additional text, just the JSON object.
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="JSON object containing recommendation, reasoning, npv_status, and irr_status"
        )
    
    def make_decision(self, financial_params: FinancialParameters, evaluation_results: EvaluationResults) -> InvestmentDecision:
        """
        Make an investment decision based on financial evaluation results.
        
        Args:
            financial_params: Original financial parameters
            evaluation_results: NPV and IRR calculation results
            
        Returns:
            InvestmentDecision: Investment recommendation with detailed reasoning
            
        Raises:
            ValueError: If decision making fails or results are invalid
        """
        try:
            # Apply investment decision logic directly
            npv = evaluation_results.npv
            irr = evaluation_results.irr
            discount_rate = evaluation_results.discount_rate
            
            # Check if IRR is undetermined (NaN)
            import math
            irr_is_undetermined = math.isnan(irr)
            
            # Primary criterion: NPV > 0 for approval
            if npv > 0:
                recommendation = "APPROVE"
                if irr_is_undetermined:
                    reasoning = f"Project should be approved with positive NPV of ${npv:,.2f}. IRR is undetermined due to complex cash flow patterns, but positive NPV indicates value creation."
                    irr_status = "IRR is undetermined (complex cash flow patterns prevent convergence), but NPV analysis is sufficient for decision making."
                else:
                    reasoning = f"Project should be approved with positive NPV of ${npv:,.2f} and IRR of {irr:.1%} that {'exceeds' if irr > discount_rate else 'is below'} the {discount_rate:.1%} hurdle rate."
                    irr_status = f"IRR ({irr:.1%}) {'exceeds' if irr > discount_rate else 'is below'} the hurdle rate ({discount_rate:.1%})."
                npv_status = f"NPV is positive (${npv:,.2f}), indicating the project creates value."
            else:
                recommendation = "REJECT"
                if irr_is_undetermined:
                    reasoning = f"Project should be rejected with negative NPV of ${npv:,.2f}, indicating value destruction. IRR is undetermined but not relevant given the negative NPV."
                    irr_status = "IRR is undetermined (complex cash flow patterns prevent convergence), but negative NPV is sufficient for rejection."
                else:
                    reasoning = f"Project should be rejected with negative NPV of ${npv:,.2f}, indicating value destruction."
                    irr_status = f"IRR ({irr:.1%}) is secondary to the negative NPV in decision making."
                npv_status = f"NPV is negative (${npv:,.2f}), indicating the project destroys value."
            
            # Create and return investment decision
            return InvestmentDecision(
                recommendation=recommendation,
                reasoning=reasoning,
                npv_status=npv_status,
                irr_status=irr_status,
                npv_value=npv,
                irr_value=irr
            )
            
        except Exception as e:
            raise ValueError(f"Investment decision making failed: {str(e)}")


def create_evaluator() -> EvaluatorAgent:
    """
    Factory function to create an Evaluator agent.
    
    Returns:
        EvaluatorAgent: Configured agent instance
    """
    return EvaluatorAgent()


def create_decision_maker() -> DecisionMakerAgent:
    """
    Factory function to create a Decision Maker agent.
    
    Returns:
        DecisionMakerAgent: Configured agent instance
    """
    return DecisionMakerAgent()


def prioritize_projects(projects: list[tuple[FinancialParameters, EvaluationResults, InvestmentDecision]]) -> list[tuple[FinancialParameters, EvaluationResults, InvestmentDecision]]:
    """
    Prioritize multiple projects based on NPV and capital investment.
    
    Args:
        projects: List of tuples containing (FinancialParameters, EvaluationResults, InvestmentDecision)
        
    Returns:
        List of projects sorted by priority (highest NPV first, then lowest capital investment)
    """
    # Filter only approved projects
    approved_projects = [
        project for project in projects 
        if project[2].recommendation == "APPROVE"
    ]
    
    # Sort by NPV (descending) first, then by initial investment (ascending - less negative is better)
    prioritized = sorted(
        approved_projects,
        key=lambda x: (-x[1].npv, -x[0].initial_investment)  # Negative NPV for descending, negative investment for ascending (since investments are negative)
    )
    
    return prioritized


class InvestmentEvaluationWorkflow:
    """
    CrewAI workflow orchestration for the AI Investment Evaluator system.
    
    This class manages the sequential execution of the three specialized agents:
    Information Extractor → Evaluator → Decision Maker
    """
    
    def __init__(self, discount_rate: float = None):
        """
        Initialize the workflow with the three agents.
        
        Args:
            discount_rate: Optional discount rate override. If None, uses Config.get_discount_rate()
        """
        from models import Config
        
        # Set discount rate
        if discount_rate is not None:
            self.discount_rate = Config.validate_discount_rate(discount_rate)
        else:
            self.discount_rate = Config.get_discount_rate()
        
        # Create shared LLM instance for consistency
        self.llm = create_ollama_llm()
        
        # Initialize agents
        self.information_extractor = InformationExtractorAgent(self.llm)
        self.evaluator = EvaluatorAgent(self.llm)
        self.decision_maker = DecisionMakerAgent(self.llm)
        
        # Create the crew with sequential process
        self.crew = self._create_crew()
    
    def _create_crew(self) -> Crew:
        """
        Create the CrewAI Crew with sequential agent workflow.
        
        Returns:
            Crew: Configured CrewAI crew with proper agent task dependencies
        """
        # Note: We'll create tasks dynamically in execute_workflow
        # This is a placeholder crew that will be recreated for each execution
        return Crew(
            agents=[
                self.information_extractor.agent,
                self.evaluator.agent,
                self.decision_maker.agent
            ],
            tasks=[],  # Tasks will be added dynamically
            verbose=False,
            process="sequential"  # Ensure sequential execution
        )
    
    def create_workflow_tasks(self, project_description: str) -> tuple[Task, Task, Task]:
        """
        Create the three sequential tasks for the workflow.
        
        Args:
            project_description: Natural language description of the investment project
            
        Returns:
            tuple: (extraction_task, evaluation_task, decision_task)
        """
        # Task 1: Information Extraction
        extraction_task = Task(
            description=f"""
            Extract the following financial parameters from this project description:
            
            PROJECT DESCRIPTION:
            {project_description}
            
            You must extract and return EXACTLY these parameters in JSON format:
            
            1. project_name: A short, descriptive name for the project (string)
            2. initial_investment: The upfront investment amount (float, should be negative if it's a cost)
            3. period_list: List of time periods starting from 0 (list of integers, e.g., [0, 1, 2, 3])
            4. cf_list: List of cash flows for each period (list of floats, same length as period_list)
            
            IMPORTANT RULES:
            - period_list must start with 0 and increment by 1 (e.g., [0, 1, 2, 3])
            - cf_list must have the same length as period_list
            - initial_investment should be negative if it represents a cost/outflow
            - All cash flows in cf_list should be the net cash flow for that period
            - If period 0 has a cash flow, include it in both period_list and cf_list
            - Extract numbers carefully, including units (thousands, millions, etc.)
            
            Return your response as a valid JSON object with exactly these four keys:
            {{"project_name": "...", "initial_investment": ..., "period_list": [...], "cf_list": [...]}}
            
            Do not include any explanation or additional text, just the JSON object.
            """,
            agent=self.information_extractor.agent,
            expected_output="JSON object containing project_name, initial_investment, period_list, and cf_list"
        )
        
        # Task 2: Financial Evaluation (depends on Task 1)
        evaluation_task = Task(
            description=f"""
            Using the financial parameters extracted from the previous task, perform financial analysis.
            
            You must perform the following calculations:
            
            1. Calculate NPV using the calculate_npv tool with the extracted parameters and discount rate: {self.discount_rate}
            2. Calculate IRR using the calculate_irr tool with the extracted parameters
            
            IMPORTANT INSTRUCTIONS:
            - Use the calculate_npv and calculate_irr tools provided to you
            - Do not attempt to calculate these values manually
            - Use the extracted period_list and cf_list from the previous task
            - For IRR calculation, if period_list starts with 0, exclude period 0 from the IRR calculation parameters
            - Return results as a JSON object with exactly these keys: npv, irr, discount_rate
            - Include the discount_rate used in your response: {self.discount_rate}
            - Round NPV to 2 decimal places and IRR to 4 decimal places
            
            Return your response as a valid JSON object:
            {{"npv": <calculated_npv>, "irr": <calculated_irr>, "discount_rate": {self.discount_rate}}}
            
            Do not include any explanation or additional text, just the JSON object.
            """,
            agent=self.evaluator.agent,
            expected_output="JSON object containing npv, irr, and discount_rate values",
            context=[extraction_task]  # This task depends on the extraction task
        )
        
        # Task 3: Investment Decision (depends on Task 1 and Task 2)
        decision_task = Task(
            description=f"""
            Make an investment decision based on the financial analysis from the previous tasks.
            
            Apply the following investment criteria:
            
            1. NPV CRITERIA:
               - If NPV > 0: Project creates value and should be APPROVED
               - If NPV <= 0: Project destroys value and should be REJECTED
            
            2. IRR CRITERIA:
               - If IRR > discount_rate: Project exceeds hurdle rate (positive signal)
               - If IRR <= discount_rate: Project does not meet minimum return requirement (negative signal)
            
            3. DECISION LOGIC:
               - Primary criterion: NPV > 0 for approval
               - Secondary validation: IRR comparison with hurdle rate ({self.discount_rate})
               - Final recommendation: APPROVE or REJECT
            
            INSTRUCTIONS:
            - Make a clear APPROVE or REJECT recommendation
            - Provide detailed reasoning explaining your decision
            - Explain the NPV status (positive/negative and what it means)
            - Explain the IRR status (above/below hurdle rate and what it means)
            - Be specific about the financial metrics that drove your decision
            
            Return your response as a valid JSON object with exactly these keys:
            {{
                "recommendation": "APPROVE" or "REJECT",
                "reasoning": "Detailed explanation of the decision",
                "npv_status": "Description of NPV evaluation result",
                "irr_status": "Description of IRR evaluation result"
            }}
            
            Do not include any explanation or additional text, just the JSON object.
            """,
            agent=self.decision_maker.agent,
            expected_output="JSON object containing recommendation, reasoning, npv_status, and irr_status",
            context=[extraction_task, evaluation_task]  # This task depends on both previous tasks
        )
        
        return extraction_task, evaluation_task, decision_task
    
    def execute_smart_workflow(self, project_description: str):
        """
        Execute the appropriate workflow based on whether the description contains comparisons.
        
        Args:
            project_description: Natural language description of the investment project(s)
            
        Returns:
            Union[tuple, ComparisonResult]: Either (FinancialParameters, EvaluationResults, InvestmentDecision) 
                                          for single projects or ComparisonResult for comparisons
        """
        # Detect if this is a comparison scenario
        if ComparisonDetector.is_comparison_scenario(project_description):
            return self.execute_comparison_workflow(project_description)
        else:
            return self.execute_workflow(project_description)

    def execute_comparison_workflow(self, project_description: str) -> ComparisonResult:
        """
        Execute the comparison workflow for multiple alternatives.
        
        Args:
            project_description: Natural language description containing multiple alternatives
            
        Returns:
            ComparisonResult: Comparison results with recommendation
            
        Raises:
            ValueError: If comparison workflow fails
        """
        try:
            # Step 1: Extract parameters for all alternatives
            alternatives_params = self.information_extractor.extract_multiple_alternatives(project_description)
            
            # Step 2: Evaluate each alternative independently
            alternatives_results = []
            for params in alternatives_params:
                # Evaluate the alternative
                evaluation_results = self.evaluator.evaluate_project(params, self.discount_rate)
                
                # Make investment decision
                investment_decision = self.decision_maker.make_decision(params, evaluation_results)
                
                # Store the complete evaluation
                alternatives_results.append((params, evaluation_results, investment_decision))
            
            # Step 3: Compare alternatives and determine the best option
            comparison_result = compare_alternatives(alternatives_results)
            
            return comparison_result
            
        except Exception as e:
            raise ValueError(f"Comparison workflow execution failed: {str(e)}")

    def execute_workflow(self, project_description: str) -> tuple[FinancialParameters, EvaluationResults, InvestmentDecision]:
        """
        Execute the complete workflow for a single project.
        
        Args:
            project_description: Natural language description of the investment project
            
        Returns:
            tuple: (FinancialParameters, EvaluationResults, InvestmentDecision)
            
        Raises:
            ValueError: If any step in the workflow fails
        """
        try:
            # Step 1: Extract financial parameters using the extraction agent
            financial_params = self.information_extractor.extract_parameters(project_description)
            
            # Step 2: Evaluate the project using the evaluation agent
            evaluation_results = self.evaluator.evaluate_project(financial_params, self.discount_rate)
            
            # Step 3: Make investment decision using the decision agent
            investment_decision = self.decision_maker.make_decision(financial_params, evaluation_results)
            
            return financial_params, evaluation_results, investment_decision
            
        except Exception as e:
            raise ValueError(f"Workflow execution failed: {str(e)}")
    
    def _clean_json_response(self, response_text: str) -> str:
        """
        Clean up JSON response text by removing markdown formatting and extracting JSON.
        
        Args:
            response_text: Raw response text that may contain JSON
            
        Returns:
            str: Cleaned JSON text
        """
        text = response_text.strip()
        
        # Look for JSON in markdown code blocks first
        if '```json' in text:
            # Extract content between ```json and ```
            start = text.find('```json') + 7
            end = text.find('```', start)
            if end != -1:
                text = text[start:end].strip()
            else:
                text = text[start:].strip()
        elif '```' in text:
            # Extract content between ``` and ```
            start = text.find('```') + 3
            end = text.find('```', start)
            if end != -1:
                text = text[start:end].strip()
            else:
                text = text[start:].strip()
        else:
            # Look for JSON object in the text
            import re
            # Find JSON object pattern
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                text = json_match.group(0)
        
        return text.strip()


def create_workflow(discount_rate: float = None) -> InvestmentEvaluationWorkflow:
    """
    Factory function to create an Investment Evaluation Workflow.
    
    Args:
        discount_rate: Optional discount rate override. If None, uses Config.get_discount_rate()
        
    Returns:
        InvestmentEvaluationWorkflow: Configured workflow instance
    """
    return InvestmentEvaluationWorkflow(discount_rate)


def evaluate_investment_project(project_description: str, discount_rate: float = None) -> tuple[FinancialParameters, EvaluationResults, InvestmentDecision]:
    """
    Main workflow function that accepts project description and discount rate.
    
    This is the primary entry point for evaluating a single investment project
    using the complete CrewAI workflow.
    
    Args:
        project_description: Natural language description of the investment project
        discount_rate: Optional discount rate override. If None, uses Config.get_discount_rate()
        
    Returns:
        tuple: (FinancialParameters, EvaluationResults, InvestmentDecision)
        
    Raises:
        ValueError: If evaluation fails at any step
        
    Example:
        >>> params, results, decision = evaluate_investment_project(
        ...     "A factory expansion costing $100,000 that will generate $30,000 annually for 5 years",
        ...     0.12
        ... )
        >>> print(f"NPV: ${results.npv:.2f}, Recommendation: {decision.recommendation}")
    """
    workflow = create_workflow(discount_rate)
    return workflow.execute_workflow(project_description)


def evaluate_multiple_projects(projects: List[tuple[str, float]], discount_rate: float = None) -> List[tuple[FinancialParameters, EvaluationResults, InvestmentDecision]]:
    """
    Evaluate multiple investment projects and return prioritized results.
    
    Args:
        projects: List of tuples containing (project_description, project_specific_discount_rate)
                 If project_specific_discount_rate is None, uses the global discount_rate
        discount_rate: Global discount rate override. If None, uses Config.get_discount_rate()
        
    Returns:
        List of tuples sorted by priority (highest NPV first, then lowest capital investment)
        
    Raises:
        ValueError: If any project evaluation fails
        
    Example:
        >>> projects = [
        ...     ("Factory expansion costing $100k, generating $30k annually for 5 years", None),
        ...     ("Equipment purchase of $50k, generating $20k annually for 4 years", None)
        ... ]
        >>> results = evaluate_multiple_projects(projects, 0.10)
        >>> for params, eval_results, decision in results:
        ...     print(f"{params.project_name}: {decision.recommendation}")
    """
    from models import Config
    
    # Set global discount rate
    if discount_rate is not None:
        global_discount_rate = Config.validate_discount_rate(discount_rate)
    else:
        global_discount_rate = Config.get_discount_rate()
    
    evaluated_projects = []
    
    for project_description, project_discount_rate in projects:
        # Use project-specific discount rate if provided, otherwise use global
        effective_discount_rate = project_discount_rate if project_discount_rate is not None else global_discount_rate
        
        # Evaluate the project
        try:
            params, results, decision = evaluate_investment_project(project_description, effective_discount_rate)
            evaluated_projects.append((params, results, decision))
        except Exception as e:
            # Re-raise with context about which project failed
            raise ValueError(f"Failed to evaluate project '{project_description[:50]}...': {str(e)}")
    
    # Prioritize and return results
    return prioritize_projects(evaluated_projects)