"""
Data models for the AI Investment Evaluator system.

This module defines the core data structures used throughout the application
for representing project inputs, financial parameters, evaluation results,
and investment decisions.
"""

from dataclasses import dataclass, field
from typing import List, Optional
import os


@dataclass
class ProjectInput:
    """
    Represents user input for a project evaluation.
    
    Attributes:
        description: Natural language description of the investment project
        discount_rate: Discount rate for NPV calculations (default: 0.10 for 10%)
    """
    description: str
    discount_rate: float = 0.10
    
    def __post_init__(self):
        """Validate ProjectInput data after initialization."""
        if not isinstance(self.description, str):
            raise ValueError("description must be a string")
        
        if not self.description.strip():
            raise ValueError("description cannot be empty")
        
        if not isinstance(self.discount_rate, (int, float)):
            raise ValueError("discount_rate must be numeric")
        
        if self.discount_rate < -1.0:
            raise ValueError("discount_rate cannot be less than -100% (-1.0)")
        
        # Convert to float to ensure consistent type
        self.discount_rate = float(self.discount_rate)


@dataclass
class FinancialParameters:
    """
    Represents extracted financial parameters from a project description.
    
    Attributes:
        project_name: Identifier name for the project
        initial_investment: Upfront investment amount (typically negative)
        period_list: List of time periods starting from 0
        cf_list: List of cash flows corresponding to each period
    """
    project_name: str
    initial_investment: float
    period_list: List[int]
    cf_list: List[float]
    
    def __post_init__(self):
        """Validate FinancialParameters data after initialization."""
        if not isinstance(self.project_name, str):
            raise ValueError("project_name must be a string")
        
        if not self.project_name.strip():
            raise ValueError("project_name cannot be empty")
        
        if not isinstance(self.initial_investment, (int, float)):
            raise ValueError("initial_investment must be numeric")
        
        if not isinstance(self.period_list, list):
            raise ValueError("period_list must be a list")
        
        if not isinstance(self.cf_list, list):
            raise ValueError("cf_list must be a list")
        
        if len(self.period_list) != len(self.cf_list):
            raise ValueError(f"Length mismatch: period_list ({len(self.period_list)}) must equal cf_list ({len(self.cf_list)})")
        
        if not self.period_list or not self.cf_list:
            raise ValueError("period_list and cf_list cannot be empty")
        
        if not all(isinstance(p, (int, float)) for p in self.period_list):
            raise ValueError("All periods must be numeric")
        
        if not all(isinstance(cf, (int, float)) for cf in self.cf_list):
            raise ValueError("All cash flows must be numeric")
        
        # Convert to ensure proper types
        self.initial_investment = float(self.initial_investment)
        self.period_list = [int(p) for p in self.period_list]
        self.cf_list = [float(cf) for cf in self.cf_list]


@dataclass
class EvaluationResults:
    """
    Represents the results of financial calculations.
    
    Attributes:
        npv: Net Present Value of the project
        irr: Internal Rate of Return (as decimal, e.g., 0.15 for 15%)
        discount_rate: Discount rate used in calculations
    """
    npv: float
    irr: float
    discount_rate: float
    
    def __post_init__(self):
        """Validate EvaluationResults data after initialization."""
        if not isinstance(self.npv, (int, float)):
            raise ValueError("npv must be numeric")
        
        if not isinstance(self.irr, (int, float)):
            raise ValueError("irr must be numeric")
        
        if not isinstance(self.discount_rate, (int, float)):
            raise ValueError("discount_rate must be numeric")
        
        if self.discount_rate < -1.0:
            raise ValueError("discount_rate cannot be less than -100% (-1.0)")
        
        # Convert to ensure proper types
        self.npv = float(self.npv)
        self.irr = float(self.irr)
        self.discount_rate = float(self.discount_rate)


@dataclass
class InvestmentDecision:
    """
    Represents the final investment decision and reasoning.
    
    Attributes:
        recommendation: Investment recommendation ("APPROVE" or "REJECT")
        reasoning: Explanation of the decision rationale
        npv_status: Status of NPV evaluation
        irr_status: Status of IRR evaluation
        npv_value: The calculated NPV value
        irr_value: The calculated IRR value (as decimal)
    """
    recommendation: str
    reasoning: str
    npv_status: str
    irr_status: str
    npv_value: float
    irr_value: float
    
    def __post_init__(self):
        """Validate InvestmentDecision data after initialization."""
        if not isinstance(self.recommendation, str):
            raise ValueError("recommendation must be a string")
        
        if self.recommendation not in ["APPROVE", "REJECT"]:
            raise ValueError("recommendation must be either 'APPROVE' or 'REJECT'")
        
        if not isinstance(self.reasoning, str):
            raise ValueError("reasoning must be a string")
        
        if not self.reasoning.strip():
            raise ValueError("reasoning cannot be empty")
        
        if not isinstance(self.npv_status, str):
            raise ValueError("npv_status must be a string")
        
        if not self.npv_status.strip():
            raise ValueError("npv_status cannot be empty")
        
        if not isinstance(self.irr_status, str):
            raise ValueError("irr_status must be a string")
        
        if not self.irr_status.strip():
            raise ValueError("irr_status cannot be empty")
        
        if not isinstance(self.npv_value, (int, float)):
            raise ValueError("npv_value must be numeric")
        
        if not isinstance(self.irr_value, (int, float)):
            raise ValueError("irr_value must be numeric")
        
        # Convert to ensure proper types
        self.npv_value = float(self.npv_value)
        self.irr_value = float(self.irr_value)


# Configuration management
class Config:
    """
    Configuration management for the AI Investment Evaluator.
    
    Handles loading and validation of configuration parameters,
    particularly the discount rate.
    """
    
    DEFAULT_DISCOUNT_RATE = 0.10  # 10%
    
    @classmethod
    def get_discount_rate(cls) -> float:
        """
        Get the discount rate from environment variable or default.
        
        Returns:
            float: Discount rate as decimal (e.g., 0.10 for 10%)
            
        Raises:
            ValueError: If environment variable contains invalid value
        """
        discount_rate_str = os.environ.get('DISCOUNT_RATE')
        
        if discount_rate_str is None:
            return cls.DEFAULT_DISCOUNT_RATE
        
        try:
            discount_rate = float(discount_rate_str)
        except ValueError:
            raise ValueError(f"Invalid DISCOUNT_RATE environment variable: '{discount_rate_str}'. Must be a numeric value.")
        
        if discount_rate < -1.0:
            raise ValueError(f"DISCOUNT_RATE cannot be less than -100% (-1.0). Got: {discount_rate}")
        
        return discount_rate
    
    @classmethod
    def validate_discount_rate(cls, rate: float) -> float:
        """
        Validate a discount rate value.
        
        Args:
            rate: Discount rate to validate
            
        Returns:
            float: Validated discount rate
            
        Raises:
            ValueError: If rate is invalid
        """
        if not isinstance(rate, (int, float)):
            raise ValueError("discount_rate must be numeric")
        
        if rate < -1.0:
            raise ValueError("discount_rate cannot be less than -100% (-1.0)")
        
        return float(rate)