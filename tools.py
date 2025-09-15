"""
CrewAI tools for financial calculations using projecteval functions.
"""

from crewai.tools import tool
from typing import List
import projecteval


def _calculate_npv_impl(period_list: List[int], cf_list: List[float], discount_rate: float) -> float:
    """
    Internal implementation of NPV calculation with validation.
    
    Args:
        period_list: List of periods starting from 0
        cf_list: List of cash flows corresponding to each period
        discount_rate: Effective interest rate (as decimal, e.g., 0.10 for 10%)
    
    Returns:
        float: Net Present Value
        
    Raises:
        ValueError: If input validation fails
    """
    # Input validation
    if not isinstance(period_list, list) or not isinstance(cf_list, list):
        raise ValueError("period_list and cf_list must be lists")
    
    if len(period_list) != len(cf_list):
        raise ValueError(f"Length mismatch: period_list ({len(period_list)}) must equal cf_list ({len(cf_list)})")
    
    if not period_list or not cf_list:
        raise ValueError("period_list and cf_list cannot be empty")
    
    if not all(isinstance(p, (int, float)) for p in period_list):
        raise ValueError("All periods must be numeric")
    
    if not all(isinstance(cf, (int, float)) for cf in cf_list):
        raise ValueError("All cash flows must be numeric")
    
    if not isinstance(discount_rate, (int, float)):
        raise ValueError("discount_rate must be numeric")
    
    if discount_rate < -1:
        raise ValueError("discount_rate cannot be less than -100% (-1.0)")
    
    # Convert to ensure proper types
    period_list = [int(p) for p in period_list]
    cf_list = [float(cf) for cf in cf_list]
    discount_rate = float(discount_rate)
    
    # Call the projecteval NPV function
    return projecteval.npv(period_list, cf_list, discount_rate)


@tool("calculate_npv")
def calculate_npv(period_list: List[int], cf_list: List[float], discount_rate: float) -> float:
    """
    Calculate Net Present Value using the projecteval.npv() function.
    
    Args:
        period_list: List of periods starting from 0
        cf_list: List of cash flows corresponding to each period
        discount_rate: Effective interest rate (as decimal, e.g., 0.10 for 10%)
    
    Returns:
        float: Net Present Value
    """
    return _calculate_npv_impl(period_list, cf_list, discount_rate)


# Export the implementation function for testing
calculate_npv_func = _calculate_npv_impl


def _calculate_irr_impl(initial_investment: float, period_list: List[int], cf_list: List[float]) -> float:
    """
    Internal implementation of IRR calculation with validation.
    
    Args:
        initial_investment: Cash flow at period zero (typically negative)
        period_list: List of periods starting from 0 (should not include period 0)
        cf_list: List of cash flows corresponding to each period (should not include initial investment)
    
    Returns:
        float: Internal Rate of Return (as decimal, e.g., 0.15 for 15%)
        
    Raises:
        ValueError: If input validation fails
    """
    from scipy.optimize import root
    
    # Input validation
    if not isinstance(period_list, list) or not isinstance(cf_list, list):
        raise ValueError("period_list and cf_list must be lists")
    
    if len(period_list) != len(cf_list):
        raise ValueError(f"Length mismatch: period_list ({len(period_list)}) must equal cf_list ({len(cf_list)})")
    
    if not period_list or not cf_list:
        raise ValueError("period_list and cf_list cannot be empty")
    
    if not all(isinstance(p, (int, float)) for p in period_list):
        raise ValueError("All periods must be numeric")
    
    if not all(isinstance(cf, (int, float)) for cf in cf_list):
        raise ValueError("All cash flows must be numeric")
    
    if not isinstance(initial_investment, (int, float)):
        raise ValueError("initial_investment must be numeric")
    
    # Convert to ensure proper types
    initial_investment = float(initial_investment)
    period_list = [int(p) for p in period_list]
    cf_list = [float(cf) for cf in cf_list]
    
    # Create complete cash flow list including initial investment
    complete_periods = [0] + period_list
    complete_cf_list = [initial_investment] + cf_list
    
    # Calculate IRR by finding the rate where NPV = 0
    try:
        f = lambda x: projecteval.npv(complete_periods, complete_cf_list, x)
        irr_result = root(f, [0.1], tol=0.00000001)
        
        if not irr_result.success:
            # Return NaN to indicate undetermined IRR instead of raising an error
            return float('nan')
            
        irr_value = irr_result.x[0]
        
        # Check if the result is reasonable (not too extreme)
        if abs(irr_value) > 10.0:  # IRR greater than 1000% or less than -1000% is likely unrealistic
            return float('nan')
            
        return irr_value
    except Exception as e:
        # Return NaN for any calculation errors instead of raising an exception
        return float('nan')


@tool("calculate_irr")
def calculate_irr(initial_investment: float, period_list: List[int], cf_list: List[float]) -> float:
    """
    Calculate Internal Rate of Return using the projecteval.irr() function.
    
    Args:
        initial_investment: Cash flow at period zero (typically negative)
        period_list: List of periods starting from 0
        cf_list: List of cash flows corresponding to each period
    
    Returns:
        float: Internal Rate of Return (as decimal, e.g., 0.15 for 15%)
    """
    return _calculate_irr_impl(initial_investment, period_list, cf_list)


# Export the implementation function for testing
calculate_irr_func = _calculate_irr_impl