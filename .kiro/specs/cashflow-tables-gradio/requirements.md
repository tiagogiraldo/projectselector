# Requirements Document

## Introduction

This document outlines the requirements for enhancing the existing AI Investment Evaluator Gradio interface by adding detailed cashflow tables. The enhancement will provide users with a comprehensive view of project cashflows, including period-by-period breakdowns, present value calculations, and cumulative analysis to support the NPV and IRR recommendations.

## Requirements

### Requirement 1

**User Story:** As an investment analyst, I want to see a detailed cashflow table for each evaluated project, so that I can understand the period-by-period financial performance that drives the NPV and IRR calculations.

#### Acceptance Criteria

1. WHEN a project is evaluated THEN the system SHALL display a cashflow table showing each period and corresponding cashflow
2. WHEN displaying cashflows THEN the table SHALL include the initial investment as period 0
3. WHEN showing cashflow data THEN the table SHALL format currency values with proper thousands separators and decimal places
4. WHEN multiple periods exist THEN the table SHALL display periods in chronological order starting from 0

### Requirement 2

**User Story:** As an investment analyst, I want to see present value calculations for each cashflow, so that I can understand how the discount rate affects the NPV calculation.

#### Acceptance Criteria

1. WHEN displaying the cashflow table THEN the system SHALL include a present value column for each cashflow
2. WHEN calculating present values THEN the system SHALL use the same discount rate used in NPV calculations
3. WHEN showing present values THEN the system SHALL format them as currency with proper precision
4. WHEN the discount rate changes THEN the present value calculations SHALL update accordingly

### Requirement 3

**User Story:** As an investment analyst, I want to see cumulative cashflow and cumulative present value, so that I can track the project's payback period and value accumulation over time.

#### Acceptance Criteria

1. WHEN displaying the cashflow table THEN the system SHALL include cumulative cashflow and cumulative present value columns
2. WHEN calculating cumulative values THEN the system SHALL start from the initial investment and add each period's values
3. WHEN showing cumulative data THEN negative values SHALL be clearly distinguishable from positive values
4. WHEN cumulative present value turns positive THEN this SHALL indicate the discounted payback period

### Requirement 4

**User Story:** As an investment analyst, I want to see cashflow tables for comparison scenarios, so that I can compare the financial profiles of multiple alternatives side-by-side.

#### Acceptance Criteria

1. WHEN multiple alternatives are compared THEN the system SHALL display separate cashflow tables for each alternative
2. WHEN showing comparison tables THEN each table SHALL be clearly labeled with the project name
3. WHEN displaying multiple tables THEN they SHALL be organized in a clear, readable layout
4. WHEN alternatives have different time horizons THEN each table SHALL show only the relevant periods for that alternative

### Requirement 5

**User Story:** As a user, I want the cashflow tables to integrate seamlessly with the existing Gradio interface, so that I can access detailed analysis without disrupting my current workflow.

#### Acceptance Criteria

1. WHEN cashflow tables are displayed THEN they SHALL appear in the existing results section of the Gradio interface
2. WHEN tables are shown THEN they SHALL not interfere with existing NPV, IRR, and recommendation displays
3. WHEN the interface loads THEN cashflow tables SHALL be hidden until a project is evaluated
4. WHEN evaluation completes THEN cashflow tables SHALL become visible alongside other results

### Requirement 6

**User Story:** As a user, I want the cashflow tables to be responsive and well-formatted, so that I can easily read and interpret the financial data on different screen sizes.

#### Acceptance Criteria

1. WHEN displaying tables THEN they SHALL use proper HTML table formatting with headers and borders
2. WHEN showing financial data THEN numbers SHALL be right-aligned for easy comparison
3. WHEN tables are wide THEN they SHALL be scrollable horizontally if needed
4. WHEN viewing on different devices THEN tables SHALL maintain readability and structure