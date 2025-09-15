# Requirements Document

## Introduction

This document outlines the requirements for developing a conversational AI system that evaluates investment projects using natural language input. The system will leverage CrewAI for multi-agent orchestration, Ollama for local LLM inference, and Gradio for the user interface. The core evaluation logic will utilize NPV (Net Present Value) and IRR (Internal Rate of Return) calculations to provide investment recommendations.

## Requirements

### Requirement 1

**User Story:** As a developer, I want a dedicated Python environment named "projecteval", so that dependencies are isolated and the project is reproducible.

#### Acceptance Criteria

1. WHEN setting up the project THEN a Python 3.12 virtual environment named "projecteval" SHALL be created
2. WHEN the environment is created THEN it SHALL include the following dependencies: crewai, langchain_ollama, scipy, matplotlib, gradio
3. WHEN the project is initialized THEN a .gitignore file SHALL be created to exclude virtual environment files and Python cache files
4. WHEN dependencies are installed THEN they SHALL be documented in a requirements.txt file

### Requirement 2

**User Story:** As an investment analyst, I want to input project descriptions in natural language, so that I can quickly evaluate investment opportunities without manually calculating financial metrics.

#### Acceptance Criteria

1. WHEN a user provides a natural language project description THEN the system SHALL extract relevant financial parameters (cash flows, periods, initial investment)
2. WHEN the extracted parameters are incomplete or unclear THEN the system SHALL request clarification from the user
3. WHEN the user provides project details THEN the system SHALL validate that all required parameters are present before proceeding with evaluation

### Requirement 3

**User Story:** As an investment analyst, I want the system to calculate NPV and IRR automatically, so that I can focus on decision-making rather than manual calculations.

#### Acceptance Criteria

1. WHEN project parameters are extracted THEN the system SHALL calculate NPV using the existing projecteval.py npv function
2. WHEN project parameters are extracted THEN the system SHALL calculate IRR using the existing projecteval.py irr function
3. WHEN calculations are performed THEN the system SHALL use a configurable discount rate 'i' for NPV calculations
4. WHEN IRR calculation fails due to mathematical constraints THEN the system SHALL handle the error gracefully and inform the user

### Requirement 4

**User Story:** As an investment analyst, I want the system to provide clear investment recommendations, so that I can make informed decisions based on established financial criteria.

#### Acceptance Criteria

1. WHEN NPV > 0 THEN the system SHALL recommend project approval
2. WHEN NPV <= 0 THEN the system SHALL recommend project rejection
3. WHEN IRR > i (where i is the discount/hurdle rate) THEN the system SHALL indicate the project exceeds the hurdle rate
4. WHEN IRR <= i THEN the system SHALL indicate the project does not meet the minimum return requirement

### Requirement 5

**User Story:** As an investment analyst, I want to compare multiple projects simultaneously, so that I can prioritize investments based on financial performance.

#### Acceptance Criteria

1. WHEN multiple projects are evaluated THEN the system SHALL rank them by highest NPV first
2. WHEN projects have similar NPV values THEN the system SHALL prioritize projects with lower capital investment
3. WHEN presenting comparisons THEN the system SHALL display NPV, IRR, and initial investment for each project
4. WHEN no projects meet approval criteria THEN the system SHALL clearly state that no projects are recommended

### Requirement 6

**User Story:** As a system administrator, I want the system to use local LLM inference, so that sensitive financial data remains secure and processing costs are controlled.

#### Acceptance Criteria

1. WHEN the system initializes THEN it SHALL connect to Ollama running the gemma3n:e2b model locally
2. WHEN configuring the LLM THEN the system SHALL set verbose=False and reasoning=False
3. WHEN the LLM is unavailable THEN the system SHALL provide a clear error message and graceful degradation
4. WHEN processing requests THEN all data SHALL remain on the local system without external API calls

### Requirement 7

**User Story:** As a user, I want an intuitive web interface, so that I can easily interact with the investment evaluation system.

#### Acceptance Criteria

1. WHEN accessing the system THEN the user SHALL see a Gradio web interface
2. WHEN inputting project descriptions THEN the interface SHALL provide a text area for natural language input
3. WHEN evaluation is complete THEN the interface SHALL display NPV, IRR, and recommendation clearly
4. WHEN errors occur THEN the interface SHALL show user-friendly error messages

### Requirement 8 (DEFERRED)

**User Story:** As a developer, I want robust error handling throughout the system, so that users receive helpful feedback when issues occur.

#### Acceptance Criteria

1. WHEN invalid financial parameters are provided THEN the system SHALL identify specific issues and request corrections
2. WHEN mathematical calculations fail THEN the system SHALL provide meaningful error messages
3. WHEN the LLM fails to extract parameters THEN the system SHALL ask for clarification or reformatted input
4. WHEN system components are unavailable THEN the system SHALL provide clear status information

*Note: This requirement is deferred to focus on core API development first.*

### Requirement 9

**User Story:** As a system user, I want consistent and reliable agent interactions using CrewAI, so that I can trust the evaluation results.

#### Acceptance Criteria

1. WHEN the system initializes THEN it SHALL create three CrewAI agents: Information Extractor, Evaluator, and Decision Maker
2. WHEN agents communicate THEN they SHALL follow a defined CrewAI workflow: Information Extractor → Evaluator → Decision Maker
3. WHEN the Information Extractor processes input THEN it SHALL identify and extract all required financial parameters using CrewAI agent capabilities
4. WHEN the Evaluator receives parameters THEN it SHALL call the appropriate calculation tools and return results as a CrewAI agent
5. WHEN the Decision Maker receives calculations THEN it SHALL apply the defined criteria and provide a clear recommendation as a CrewAI agent