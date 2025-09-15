# Design Document

## Overview

This design document outlines the enhancement of the existing AI Investment Evaluator Gradio interface to include detailed cashflow tables. The enhancement will provide users with comprehensive period-by-period financial analysis, including present value calculations and cumulative analysis, supporting the existing NPV and IRR recommendations.

The design leverages the existing data structures (FinancialParameters, EvaluationResults) and extends the Gradio interface components to display tabular cashflow data alongside the current financial metrics display.

## Architecture

### High-Level Architecture

```mermaid
graph TD
    A[Existing Gradio Interface] --> B[Enhanced Results Display]
    B --> C[Financial Metrics Panel]
    B --> D[Cashflow Tables Panel]
    
    E[FinancialParameters] --> F[Cashflow Table Generator]
    G[EvaluationResults] --> F
    F --> D
    
    H[Single Project] --> I[Single Cashflow Table]
    J[Comparison Project] --> K[Multiple Cashflow Tables]
    
    I --> D
    K --> D
```

### Integration Points

The cashflow tables will integrate with the existing system at these key points:

1. **Data Source**: Use existing `FinancialParameters` and `EvaluationResults` objects
2. **Display Integration**: Add new Gradio components to the existing results section
3. **Formatting Logic**: Create new utility functions for table generation and formatting
4. **Comparison Support**: Extend table generation to handle multiple alternatives

## Components and Interfaces

### 1. Cashflow Table Generator

#### CashflowTableGenerator Class
```python
class CashflowTableGenerator:
    """Generates HTML tables for cashflow analysis display."""
    
    @staticmethod
    def generate_single_project_table(
        financial_params: FinancialParameters, 
        evaluation_results: EvaluationResults
    ) -> str:
        """Generate HTML table for single project cashflow analysis."""
        
    @staticmethod
    def generate_comparison_tables(
        comparison_result: ComparisonResult
    ) -> str:
        """Generate HTML tables for multiple project comparison."""
```####
 Table Structure

Each cashflow table will contain the following columns:

1. **Period**: Time period (0, 1, 2, 3, ...)
2. **Cash Flow**: Raw cash flow for each period
3. **Present Value**: Discounted value of each cash flow
4. **Cumulative Cash Flow**: Running total of cash flows
5. **Cumulative Present Value**: Running total of present values

#### Calculation Logic

```python
def calculate_present_value(cash_flow: float, period: int, discount_rate: float) -> float:
    """Calculate present value of a cash flow."""
    return cash_flow / ((1 + discount_rate) ** period)

def calculate_cumulative_values(cash_flows: List[float], present_values: List[float]) -> Tuple[List[float], List[float]]:
    """Calculate cumulative cash flows and present values."""
    cumulative_cf = []
    cumulative_pv = []
    running_cf = 0
    running_pv = 0
    
    for cf, pv in zip(cash_flows, present_values):
        running_cf += cf
        running_pv += pv
        cumulative_cf.append(running_cf)
        cumulative_pv.append(running_pv)
    
    return cumulative_cf, cumulative_pv
```

### 2. Gradio Interface Extensions

#### New Gradio Components

```python
# Add to existing gradio_interface.py
cashflow_table_output = gr.HTML(
    label="Cashflow Analysis",
    visible=False,
    info="Detailed period-by-period cashflow breakdown"
)
```

#### Integration with Existing Results Display

The cashflow table will be added to the existing results column in the Gradio interface, positioned after the financial metrics but before the detailed analysis text.

### 3. HTML Table Formatting

#### CSS Styling

```css
.cashflow-table {
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0;
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

.cashflow-table th, .cashflow-table td {
    border: 1px solid #ddd;
    padding: 8px;
    text-align: right;
}

.cashflow-table th {
    background-color: #f2f2f2;
    font-weight: bold;
    text-align: center;
}

.cashflow-table .period-col {
    text-align: center;
}

.negative-value {
    color: #d32f2f;
}

.positive-value {
    color: #388e3c;
}
```

#### Table HTML Structure

```html
<div class="cashflow-container">
    <h4>Project Name - Cashflow Analysis</h4>
    <table class="cashflow-table">
        <thead>
            <tr>
                <th>Period</th>
                <th>Cash Flow</th>
                <th>Present Value</th>
                <th>Cumulative Cash Flow</th>
                <th>Cumulative Present Value</th>
            </tr>
        </thead>
        <tbody>
            <!-- Data rows -->
        </tbody>
    </table>
</div>
```

## Data Models

### Enhanced Display Models

No new data models are required. The existing models provide all necessary data:

- `FinancialParameters`: Provides period_list, cf_list, project_name, initial_investment
- `EvaluationResults`: Provides discount_rate for present value calculations
- `ComparisonResult`: Provides multiple alternatives for comparison tables

### Table Data Structure

```python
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
```

## Error Handling

### Input Validation

- Validate that financial parameters contain valid data
- Handle edge cases where period_list or cf_list are empty
- Ensure discount_rate is valid for present value calculations

### Display Error Handling

- Show user-friendly error messages if table generation fails
- Gracefully handle missing or invalid data
- Provide fallback display when calculations cannot be performed

## Testing Strategy

### Unit Testing

- Test cashflow table generation with known inputs
- Validate present value calculations
- Test cumulative value calculations
- Verify HTML table formatting

### Integration Testing

- Test integration with existing Gradio interface
- Validate single project table display
- Test comparison scenario table display
- Verify responsive design on different screen sizes

### Test Data

- Simple project: Single investment, uniform cash flows
- Complex project: Variable cash flows, different periods
- Comparison scenario: Multiple alternatives with different time horizons
- Edge cases: Zero cash flows, negative present values

## Implementation Notes

### Performance Considerations

- Table generation should be fast for typical project sizes (up to 20 periods)
- HTML generation should be efficient and not block the UI
- Consider caching table HTML for repeated displays

### Responsive Design

- Tables should be horizontally scrollable on narrow screens
- Column widths should be optimized for readability
- Mobile-friendly formatting for smaller devices

### Accessibility

- Proper table headers for screen readers
- High contrast colors for financial values
- Clear visual distinction between positive and negative values