# Implementation Plan

- [x] 1. Set up project environment and dependencies

  - Create Python 3.12 virtual environment named "projecteval"
  - Activate the "projecteval" virtual environment
  - Install required dependencies: crewai, langchain_ollama, scipy, matplotlib, gradio
  - Create .gitignore file to exclude virtual environment and Python cache files
  - Generate requirements.txt file with all dependencies
  - _Requirements: 1.1, 1.2, 1.3, 1.4_

- [x] 2. Create CrewAI tools for financial calculations
- [x] 2.1 Implement NPV calculation tool

  - Create CrewAI tool wrapper for projecteval.npv() function
  - Add input validation for period_list, cf_list, and discount_rate parameters
  - Write unit tests for NPV tool with known test cases
  - _Requirements: 3.1_

- [x] 2.2 Implement IRR calculation tool

  - Create CrewAI tool wrapper for projecteval.irr() function
  - Add input validation for initial_investment, period_list, and cf_list parameters
  - Write unit tests for IRR tool with known test cases
  - _Requirements: 3.2_

- [x] 3. Define data models and configuration
- [x] 3.1 Create data model classes

  - Implement ProjectInput, FinancialParameters, EvaluationResults, and InvestmentDecision dataclasses
  - Add type hints and validation for all data models
  - Write unit tests for data model instantiation and validation
  - _Requirements: 2.3, 3.3_

- [x] 3.2 Implement configuration management

  - Create configuration system for discount rate 'i' with default value
  - Add environment variable support for DISCOUNT_RATE
  - Write configuration loading and validation logic
  - _Requirements: 3.3_

- [x] 4. Create Information Extractor CrewAI agent
- [x] 4.1 Define Information Extractor agent

  - Create CrewAI agent with role, goal, and backstory for financial parameter extraction
  - Configure agent to use Ollama LLM with gemma3n:e2b model
  - Set verbose=False and reasoning=False in LLM configuration
  - _Requirements: 2.1, 6.1, 6.2, 9.1, 9.3_

- [x] 4.2 Implement parameter extraction logic

  - Create agent task to extract initial_investment, period_list, cf_list, and project_name from natural language
  - Add validation to ensure all required parameters are extracted
  - Write unit tests with sample project descriptions and expected outputs
  - _Requirements: 2.1, 2.3_

- [x] 5. Create Evaluator CrewAI agent
- [x] 5.1 Define Evaluator agent with financial calculation tools

  - Create CrewAI agent with role, goal, and backstory for financial analysis
  - Assign NPV and IRR calculation tools to the agent
  - Configure agent to use Ollama LLM with proper settings
  - _Requirements: 3.1, 3.2, 9.1, 9.4_

- [x] 5.2 Implement evaluation task logic

  - Create agent task to call NPV and IRR tools with extracted parameters
  - Add logic to handle discount rate configuration
  - Write unit tests for evaluation agent with known financial scenarios
  - _Requirements: 3.1, 3.2, 3.3_

- [x] 6. Create Decision Maker CrewAI agent
- [x] 6.1 Define Decision Maker agent

  - Create CrewAI agent with role, goal, and backstory for investment decisions
  - Configure agent to use Ollama LLM with proper settings
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 9.1, 9.5_

- [x] 6.2 Implement decision logic

  - Create agent task to apply NPV > 0 approval criteria
  - Add IRR > i comparison logic for hurdle rate evaluation
  - Implement project prioritization by highest NPV and lowest capital investment
  - Write unit tests for decision logic with various NPV/IRR scenarios
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 5.1, 5.2, 5.3, 5.4_

- [x] 7. Create CrewAI workflow orchestration
- [x] 7.1 Implement sequential agent workflow

  - Create CrewAI Crew with Information Extractor → Evaluator → Decision Maker sequence
  - Configure crew with sequential process and proper agent task dependencies
  - Set crew verbose=False to reduce output noise
  - _Requirements: 9.2_

- [x] 7.2 Implement workflow execution logic

  - Create main workflow function that accepts project description and discount rate
  - Add logic to pass data between agents in the sequential workflow
  - Write integration tests for complete workflow execution
  - _Requirements: 9.2, 9.3, 9.4, 9.5_

- [x] 8. Create Gradio web interface
- [x] 8.1 Implement basic Gradio interface components

  - Create text input component for project descriptions with placeholder text
  - Add number input component for discount rate with default value
  - Create output components for displaying NPV, IRR, and recommendations
  - _Requirements: 7.1, 7.2, 7.3_

- [x] 8.2 Connect Gradio interface to CrewAI workflow

  - Create interface function that calls the CrewAI workflow
  - Add proper data formatting for displaying results in Gradio components
  - Implement submit button functionality to trigger agent execution
  - Write integration tests for UI-to-workflow connection
  - _Requirements: 7.1, 7.2, 7.3_

- [x] 9. Create main application entry point
- [x] 9.1 Implement main application script

  - Create main.py file that initializes Ollama connection
  - Add Gradio interface launch configuration
  - Implement proper application startup and shutdown logic
  - _Requirements: 6.1, 6.2, 7.1_

- [x] 9.2 Add application configuration and documentation

  - Create README.md with setup and usage instructions
  - Add example project descriptions for testing
  - Document the discount rate configuration options
  - _Requirements: 1.4, 3.3_

- [x] 10. Integration testing and validation
- [x] 10.1 Test complete system with sample projects

  - Create test cases with various project scenarios (positive/negative NPV, high/low IRR)
  - Validate that agent workflow produces expected results
  - Test Gradio interface with different input combinations
  - _Requirements: 2.1, 3.1, 3.2, 4.1, 4.2, 4.3, 4.4_

- [x] 10.2 Validate financial calculation accuracy

  - Compare system outputs with manual NPV/IRR calculations
  - Test edge cases like zero NPV and negative IRR scenarios
  - Verify discount rate configuration affects results correctly
  - _Requirements: 3.1, 3.2, 3.3, 4.3, 4.4_

- [ ] 11. Implement project comparison functionality
- [x] 11.1 Create comparison detection logic

  - Implement logic to detect when project descriptions contain multiple alternatives
  - Add pattern matching for comparison keywords ("vs", "versus", "compare", "which should", etc.)
  - Create function to identify the number of alternatives in a description
  - Write unit tests for comparison detection with various input formats
  - _Requirements: 5.1, 5.2, 5.3, 5.4_

- [x] 11.2 Implement multi-alternative parameter extraction

  - Modify Information Extractor agent to handle multiple alternatives
  - Create logic to extract parameters for each alternative separately
  - Add validation to ensure all alternatives have complete parameter sets
  - Write unit tests for multi-alternative extraction (Xerox vs Canon scenario)
  - _Requirements: 5.1, 5.2, 5.3_

- [x] 11.3 Create alternative evaluation and comparison logic

  - Implement function to evaluate multiple alternatives independently
  - Add comparison logic to rank alternatives by NPV (highest first)
  - Implement tie-breaking by lowest capital investment requirement
  - Create comparison result data model for multiple alternatives
  - Write unit tests for alternative ranking and comparison
  - _Requirements: 5.1, 5.2, 5.3, 5.4_

- [x] 11.4 Update Gradio interface for comparison results

  - Modify Gradio interface to display comparison tables
  - Add components to show multiple alternatives side-by-side
  - Implement clear indication of recommended alternative
  - Update result formatting to handle both single and comparison scenarios
  - Write integration tests for comparison UI functionality
  - _Requirements: 5.3, 7.1, 7.2, 7.3_

- [x] 11.5 Integrate comparison workflow with existing system

  - Update main workflow to detect and handle comparison scenarios
  - Modify workflow execution to route single vs comparison evaluations
  - Add error handling for comparison-specific edge cases
  - Write end-to-end tests for photocopier comparison scenario
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 9.2_

- [x] 11.6 Fix tabular cash flow parsing issues

  - Fix incorrect value scaling (alternatives A and C being multiplied by 1000)
  - Fix missing cash flow detection (Project B missing period 4 cash flow of $100)
  - Improve tab-separated value parsing to handle missing values correctly
  - Add validation to ensure all periods with cash flows are captured
  - Write unit tests for the specific tabular format with missing values
  - _Requirements: 5.1, 5.2, 5.3_

- [x] 11.7 Support multi-word project names in tabular format

  - Fix alternative name detection to support "Project A", "Project B", "Project C" format
  - Update regex patterns to capture multi-word column headers in tabular data
  - Improve column position detection for multi-word project names
  - Add validation to ensure all multi-word alternatives are detected correctly
  - Write unit tests for tabular format with multi-word project names
  - _Requirements: 5.1, 5.2, 5.3_
