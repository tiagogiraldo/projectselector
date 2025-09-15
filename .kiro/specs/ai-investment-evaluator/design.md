# Design Document

## Overview

The AI Investment Evaluator is a conversational system that processes natural language investment project descriptions and provides financial analysis using NPV and IRR calculations. The system employs a multi-agent architecture built with CrewAI, utilizing local LLM inference through Ollama, and presents results via a Gradio web interface.

The core design follows a pipeline architecture where specialized CrewAI agents handle different aspects of the evaluation process: information extraction, financial calculation, and decision making. This modular approach ensures clear separation of concerns and maintainable code.

## Architecture

### High-Level Architecture

```mermaid
graph TD
    A[User Input via Gradio] --> B[Information Extractor Agent]
    B --> C[Evaluator Agent]
    C --> D[Decision Maker Agent]
    D --> E[Gradio Output Display]
    
    F[Ollama LLM] --> B
    F --> C
    F --> D
    
    G[projecteval.py] --> C
    
    H[Configuration] --> I[Discount Rate 'i']
    I --> C
    I --> D
```

### Technology Stack

- **Python Environment**: Python 3.12 virtual environment named "projecteval"
- **Frontend**: Gradio web interface
- **Backend**: Python 3.12 application
- **Multi-Agent Framework**: CrewAI
- **LLM**: Ollama with gemma3n:e2b model (local inference)
- **Financial Calculations**: Existing projecteval.py (NPV/IRR functions)
- **Dependencies**: crewai, langchain_ollama, scipy, matplotlib, gradio
- **Version Control**: .gitignore configured to exclude virtual environment and Python cache files

### Agent Workflow

The system implements a sequential workflow where each agent has a specific responsibility:

1. **Information Extractor Agent** → Processes natural language input
2. **Evaluator Agent** → Performs financial calculations
3. **Decision Maker Agent** → Applies investment criteria and generates recommendations

## Components and Interfaces

### 1. CrewAI Agent Definitions

#### Information Extractor Agent
- **Role**: Financial Parameter Extraction Specialist
- **Goal**: Extract structured financial data from natural language project descriptions
- **Backstory**: Expert in parsing investment project descriptions and identifying key financial parameters
- **Tools**: None (uses LLM reasoning only)
- **Expected Output**: Structured dictionary containing:
  - `initial_investment`: Float (negative value representing upfront cost)
  - `period_list`: List of integers starting from 0
  - `cf_list`: List of floats representing cash flows for each period
  - `project_name`: String identifier for the project

#### Evaluator Agent
- **Role**: Financial Analysis Specialist
- **Goal**: Calculate NPV and IRR using extracted parameters
- **Backstory**: Expert in financial modeling and investment analysis
- **Tools**: 
  - `calculate_npv`: Wrapper around projecteval.npv()
  - `calculate_irr`: Wrapper around projecteval.irr()
- **Expected Output**: Dictionary containing:
  - `npv`: Float value of Net Present Value
  - `irr`: Float value of Internal Rate of Return (as percentage)
  - `discount_rate`: Float value of the discount rate used

#### Decision Maker Agent
- **Role**: Investment Decision Specialist
- **Goal**: Apply investment criteria and generate recommendations
- **Backstory**: Senior investment analyst with expertise in project evaluation and portfolio management
- **Tools**: None (uses decision logic only)
- **Expected Output**: Dictionary containing:
  - `recommendation`: String ("APPROVE" or "REJECT")
  - `reasoning`: String explaining the decision rationale
  - `npv_status`: String indicating NPV evaluation result
  - `irr_status`: String indicating IRR evaluation result

### 2. CrewAI Tools Implementation

#### NPV Calculation Tool
```python
from crewai_tools import tool

@tool("calculate_npv")
def calculate_npv(period_list: list, cf_list: list, discount_rate: float) -> float:
    """Calculate Net Present Value using the projecteval.py function"""
    # Implementation calls projecteval.npv()
```

#### IRR Calculation Tool
```python
@tool("calculate_irr")
def calculate_irr(initial_investment: float, period_list: list, cf_list: list) -> float:
    """Calculate Internal Rate of Return using the projecteval.py function"""
    # Implementation calls projecteval.irr()
```

### 3. Configuration Management

#### Discount Rate Configuration
- **Default Value**: 10% (0.10)
- **Configuration Method**: Environment variable or configuration file
- **Variable Name**: `DISCOUNT_RATE` or `i`
- **Usage**: Passed to NPV calculation and used in IRR comparison

### 4. Gradio Interface Design

#### Input Components
- **Project Description**: `gr.Textbox` with placeholder text and examples
- **Discount Rate**: `gr.Number` input with default value (optional override)
- **Submit Button**: Triggers the CrewAI workflow

#### Output Components
- **Results Panel**: `gr.JSON` or structured `gr.HTML` displaying:
  - Project name
  - NPV value and interpretation
  - IRR value and interpretation
  - Final recommendation with reasoning
- **Status Indicator**: Shows processing status during agent execution

## Data Models

### Project Input Model
```python
@dataclass
class ProjectInput:
    description: str
    discount_rate: float = 0.10
```

### Financial Parameters Model
```python
@dataclass
class FinancialParameters:
    project_name: str
    initial_investment: float
    period_list: List[int]
    cf_list: List[float]
```

### Evaluation Results Model
```python
@dataclass
class EvaluationResults:
    npv: float
    irr: float
    discount_rate: float
```

### Investment Decision Model
```python
@dataclass
class InvestmentDecision:
    recommendation: str  # "APPROVE" or "REJECT"
    reasoning: str
    npv_status: str
    irr_status: str
    npv_value: float
    irr_value: float
```

## Error Handling

*Note: Detailed error handling is deferred per requirements, but basic error handling will be implemented for:*

- Invalid mathematical inputs (division by zero, negative periods)
- LLM connection failures
- Missing required parameters

## Testing Strategy

### Unit Testing
- **Financial Calculations**: Test NPV/IRR tools with known inputs and expected outputs
- **Agent Tools**: Mock CrewAI tools and verify correct parameter passing
- **Data Models**: Validate data structure integrity and type checking

### Integration Testing
- **Agent Workflow**: Test complete pipeline from input to output
- **LLM Integration**: Verify Ollama connection and response handling
- **Gradio Interface**: Test UI components and data flow

### Test Data
- **Simple Projects**: Single cash flow scenarios with clear NPV/IRR results
- **Complex Projects**: Multiple cash flows with varying periods
- **Edge Cases**: Zero NPV projects, negative IRR scenarios

### Performance Testing
- **Response Time**: Measure end-to-end processing time
- **LLM Performance**: Monitor local Ollama inference speed
- **Memory Usage**: Track resource consumption during agent execution

## Implementation Notes

### LLM Configuration
- **Model**: gemma3n:e2b via Ollama
- **Settings**: `verbose=False`, `reasoning=False`
- **Connection**: Local inference only (no external API calls)

### CrewAI Configuration
- **Process**: Sequential execution (Information Extractor → Evaluator → Decision Maker)
- **Memory**: Disabled for this implementation
- **Verbose**: False to reduce output noise

### Financial Logic
- **NPV Criteria**: NPV > 0 indicates profitable project
- **IRR Criteria**: IRR > discount rate 'i' indicates acceptable return
- **Prioritization**: Highest NPV first, then lowest capital investment for ties