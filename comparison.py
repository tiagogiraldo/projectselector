"""
Comparison functionality for the AI Investment Evaluator system.

This module provides functionality to detect, extract, and compare
multiple investment alternatives from project descriptions.
"""

import re
from typing import List, Tuple, Optional, Dict, Any
from dataclasses import dataclass
from models import FinancialParameters, EvaluationResults, InvestmentDecision


@dataclass
class ComparisonResult:
    """
    Represents the results of comparing multiple investment alternatives.
    
    Attributes:
        alternatives: List of tuples containing (FinancialParameters, EvaluationResults, InvestmentDecision)
        recommended_alternative: Index of the recommended alternative (0-based)
        comparison_summary: Summary explanation of the comparison
    """
    alternatives: List[Tuple[FinancialParameters, EvaluationResults, InvestmentDecision]]
    recommended_alternative: int
    comparison_summary: str
    
    def __post_init__(self):
        """Validate ComparisonResult data after initialization."""
        if not isinstance(self.alternatives, list):
            raise ValueError("alternatives must be a list")
        
        if not self.alternatives:
            raise ValueError("alternatives cannot be empty")
        
        if not isinstance(self.recommended_alternative, int):
            raise ValueError("recommended_alternative must be an integer")
        
        if self.recommended_alternative < 0 or self.recommended_alternative >= len(self.alternatives):
            raise ValueError("recommended_alternative index is out of range")
        
        if not isinstance(self.comparison_summary, str):
            raise ValueError("comparison_summary must be a string")
        
        if not self.comparison_summary.strip():
            raise ValueError("comparison_summary cannot be empty")


class ComparisonDetector:
    """
    Detects when project descriptions contain multiple alternatives for comparison.
    """
    
    # Keywords that indicate comparison scenarios
    COMPARISON_KEYWORDS = [
        'vs', 'versus', 'compare', 'comparison', 'which should', 'which machine',
        'which option', 'which project', 'alternative', 'alternatives', 'choice',
        'choices', 'between', 'either', 'or', 'should we choose', 'better option',
        'best alternative', 'which are the best', 'investment projects', 'project cash flows'
    ]
    
    # Patterns that indicate multiple alternatives
    ALTERNATIVE_PATTERNS = [
        # Multi-word tabular patterns (Project A, Project B, etc.)
        r'(?:Net\s+Cash\s+Flow|Project\s+Cash\s+Flows|Cash\s+Flows)\s*\n\s*(Project\s+[A-Z])\s+(Project\s+[A-Z])\s+(Project\s+[A-Z])\s+(Project\s+[A-Z])',  # "Net Cash Flow\nProject A    Project B    Project C    Project D"
        r'(?:Net\s+Cash\s+Flow|Project\s+Cash\s+Flows|Cash\s+Flows)\s*\n\s*(Project\s+[A-Z])\s+(Project\s+[A-Z])\s+(Project\s+[A-Z])',  # "Net Cash Flow\nProject A    Project B    Project C"
        r'(?:Net\s+Cash\s+Flow|Project\s+Cash\s+Flows|Cash\s+Flows)\s*\n\s*(Project\s+[A-Z])\s+(Project\s+[A-Z])',  # "Net Cash Flow\nProject A    Project B"
        
        # Single letter tabular patterns (A, B, C, etc.)
        r'(?:Net\s+Cash\s+Flow|Project\s+Cash\s+Flows|Cash\s+Flows)\s*\n\s*([A-Z])\s+([A-Z])\s+([A-Z])\s+([A-Z])',  # "Net Cash Flow\nA    B    C    D"
        r'(?:Net\s+Cash\s+Flow|Project\s+Cash\s+Flows|Cash\s+Flows)\s*\n\s*([A-Z])\s+([A-Z])\s+([A-Z])',  # "Net Cash Flow\nA    B    C"
        r'(?:Net\s+Cash\s+Flow|Project\s+Cash\s+Flows|Cash\s+Flows)\s*\n\s*([A-Z])\s+([A-Z])',  # "Net Cash Flow\nA    B"
        
        # Alternative tabular patterns (in case the header is different)
        r'\n\s*(Project\s+[A-Z])\s+(Project\s+[A-Z])\s+(Project\s+[A-Z])\s+(Project\s+[A-Z])\s*\n\s*\d',  # "Project A    Project B    Project C    Project D" followed by numbers
        r'\n\s*(Project\s+[A-Z])\s+(Project\s+[A-Z])\s+(Project\s+[A-Z])\s*\n\s*\d',  # "Project A    Project B    Project C" followed by numbers
        r'\n\s*(Project\s+[A-Z])\s+(Project\s+[A-Z])\s*\n\s*\d',  # "Project A    Project B" followed by numbers
        
        r'\n\s*([A-Z])\s+([A-Z])\s+([A-Z])\s+([A-Z])\s*\n\s*\d',  # "A    B    C    D" followed by numbers
        r'\n\s*([A-Z])\s+([A-Z])\s+([A-Z])\s*\n\s*\d',  # "A    B    C" followed by numbers
        r'\n\s*([A-Z])\s+([A-Z])\s*\n\s*\d',  # "A    B" followed by numbers
        
        # More flexible tabular patterns for the specific format
        r'(Project\s+[A-Z])\s+(Project\s+[A-Z])\s+(Project\s+[A-Z])\s*\n\s*0\s+[-$\d\s]+',  # "Project A    Project B    Project C" followed by "0" and cash flows
        r'(Project\s+[A-Z])\s+(Project\s+[A-Z])\s*\n\s*0\s+[-$\d\s]+',  # "Project A    Project B" followed by "0" and cash flows
        
        r'([A-Z])\s+([A-Z])\s+([A-Z])\s*\n\s*0\s+[-$\d\s]+',  # "A    B    C" followed by "0" and cash flows
        r'([A-Z])\s+([A-Z])\s*\n\s*0\s+[-$\d\s]+',  # "A    B" followed by "0" and cash flows
        
        # Natural language patterns
        r'([A-Z][a-z]{2,})\s+[Mm]achine\s+costs.*?([A-Z][a-z]{2,})\s+[Mm]achine\s+costs',  # "Xerox Machine costs ... Canon Machine costs"
        r'([A-Z][a-z]{2,})\s+[Pp]roject.*?([A-Z][a-z]{2,})\s+[Pp]roject',  # "Alpha Project ... Beta Project"
        r'project\s+([A-Z][a-z]+)\s+vs\.?\s+project\s+([A-Z][a-z]+)',  # "Project Alpha vs Project Beta"
        r'([A-Z][a-z]+)\s+vs\.?\s+([A-Z][a-z]+)',  # "Alpha vs Beta"
        r'([A-Z][a-z]+)\s+versus\s+([A-Z][a-z]+)',  # "Xerox versus Canon"
        r'between\s+([A-Z][a-z]+)\s+and\s+([A-Z][a-z]+)',  # "between Xerox and Canon"
        r'either\s+([A-Z][a-z]+)\s+or\s+([A-Z][a-z]+)',  # "either Xerox or Canon"
        r'\b([A-Z][a-z]+)\s+and\s+([A-Z][a-z]+)\s+(machine|equipment|project|option)',  # "Xerox and Canon machine"
    ]
    
    @classmethod
    def is_comparison_scenario(cls, description: str) -> bool:
        """
        Detect if a project description contains multiple alternatives for comparison.
        
        Args:
            description: Project description text
            
        Returns:
            bool: True if comparison scenario is detected, False otherwise
        """
        if not isinstance(description, str):
            return False
        
        description_lower = description.lower()
        
        # Check for comparison keywords
        for keyword in cls.COMPARISON_KEYWORDS:
            if keyword in description_lower:
                # Additional validation: check for alternative patterns
                for pattern in cls.ALTERNATIVE_PATTERNS:
                    if re.search(pattern, description, re.IGNORECASE):
                        return True
        
        return False
    
    @classmethod
    def extract_alternative_names(cls, description: str) -> List[str]:
        """
        Extract the names of alternatives from a comparison description.
        
        Args:
            description: Project description text
            
        Returns:
            List[str]: List of alternative names found
        """
        if not isinstance(description, str):
            return []
        
        alternatives = []
        description_lower = description.lower()
        
        # Try each pattern to find alternatives
        for pattern in cls.ALTERNATIVE_PATTERNS:
            # Use the original description (not lowercased) to preserve case
            matches = re.finditer(pattern, description, re.IGNORECASE)
            for match in matches:
                # Extract the alternative names from the match groups
                groups = match.groups()
                # Filter out common words but allow single letters for tabular data
                excluded_words = ['machine', 'equipment', 'project', 'option', 'the', 'an', 'which', 'that', 'this']
                for group in groups:
                    if group:
                        # Allow single letters (A, B, C, D) or multi-word names like "Project A"
                        if (len(group) == 1 and group.isupper()) or (len(group) > 2 and group.lower() not in excluded_words):
                            # Use the original case from the match
                            alternative_name = group
                            if alternative_name not in alternatives:
                                alternatives.append(alternative_name)
        
        # Remove duplicates and prioritize multi-word names over single letters
        # For example, if we have both "Project A" and "A", keep only "Project A"
        filtered_alternatives = []
        single_letters = []
        multi_word_names = []
        
        for alt in alternatives:
            if len(alt) == 1 and alt.isupper():
                single_letters.append(alt)
            else:
                multi_word_names.append(alt)
        
        # If we have multi-word names, use them; otherwise use single letters
        if multi_word_names:
            # Check if multi-word names contain the single letters
            for multi_word in multi_word_names:
                # Extract the letter from multi-word names like "Project A" -> "A"
                letter_match = re.search(r'\b([A-Z])\b', multi_word)
                if letter_match:
                    letter = letter_match.group(1)
                    # Remove the corresponding single letter if it exists
                    if letter in single_letters:
                        single_letters.remove(letter)
            
            # Use multi-word names and any remaining single letters
            filtered_alternatives = multi_word_names + single_letters
        else:
            # Use single letters if no multi-word names found
            filtered_alternatives = single_letters
        
        return filtered_alternatives
    
    @classmethod
    def count_alternatives(cls, description: str) -> int:
        """
        Count the number of alternatives in a comparison description.
        
        Args:
            description: Project description text
            
        Returns:
            int: Number of alternatives detected
        """
        alternatives = cls.extract_alternative_names(description)
        return len(alternatives)


class AlternativeExtractor:
    """
    Extracts financial parameters for individual alternatives from comparison descriptions.
    """
    
    @classmethod
    def split_description_by_alternative(cls, description: str, alternative_names: List[str]) -> Dict[str, str]:
        """
        Split a comparison description into separate descriptions for each alternative.
        
        Args:
            description: Full comparison description
            alternative_names: List of alternative names to split by
            
        Returns:
            Dict[str, str]: Dictionary mapping alternative names to their descriptions
        """
        if not alternative_names:
            return {}
        
        # Check if this is tabular cash flow data
        if cls._is_tabular_cash_flow_data(description):
            return cls._extract_tabular_alternatives(description, alternative_names)
        else:
            # Use the existing approach for natural language descriptions
            alternative_descriptions = {}
            for alt_name in alternative_names:
                alt_description = cls._create_focused_description(description, alt_name)
                alternative_descriptions[alt_name] = alt_description
            return alternative_descriptions
    
    @classmethod
    def _is_tabular_cash_flow_data(cls, description: str) -> bool:
        """
        Check if the description contains tabular cash flow data.
        
        Args:
            description: Description to check
            
        Returns:
            bool: True if tabular format is detected
        """
        # Look for patterns that indicate tabular cash flow data
        tabular_indicators = [
            r'Project\s+Cash\s+Flows',
            r'Cash\s+Flows',
            r'\n\s*[A-Z]\s+[A-Z]\s+[A-Z].*\n\s*\d',  # Letters followed by numbers
            r'\d\s+[-\d\s]+\n'  # Rows of numbers
        ]
        
        for pattern in tabular_indicators:
            if re.search(pattern, description, re.IGNORECASE):
                return True
        return False
    
    @classmethod
    def _extract_tabular_alternatives(cls, description: str, alternative_names: List[str]) -> Dict[str, str]:
        """
        Extract alternatives from tabular cash flow data.
        
        Args:
            description: Full description with tabular data
            alternative_names: List of alternative names (A, B, C, D)
            
        Returns:
            Dict[str, str]: Dictionary mapping alternative names to their cash flow descriptions
        """
        alternative_descriptions = {}
        
        # Split description into lines
        lines = description.split('\n')
        
        # Find the header line with alternative names
        header_line_idx = -1
        header_line = None
        for i, line in enumerate(lines):
            if all(alt in line for alt in alternative_names):
                header_line_idx = i
                header_line = line
                break
        
        if header_line_idx == -1:
            # Fallback to simple approach if header not found
            for alt_name in alternative_names:
                alternative_descriptions[alt_name] = cls._create_focused_description(description, alt_name)
            return alternative_descriptions
        
        # Find column positions for each alternative in the header
        alt_positions = {}
        for alt_name in alternative_names:
            pos = header_line.find(alt_name)
            if pos != -1:
                alt_positions[alt_name] = pos
        
        # Extract cash flow data for each alternative
        for alt_name in alternative_names:
            if alt_name not in alt_positions:
                alternative_descriptions[alt_name] = cls._create_focused_description(description, alt_name)
                continue
                
            # Build cash flow description for this alternative
            cash_flows = []
            
            # Look for data rows (lines with numbers after the header)
            for i in range(header_line_idx + 1, len(lines)):
                line = lines[i]
                if not line.strip() or not re.match(r'^\d', line.strip()):
                    continue
                
                # Extract period from the beginning of the line
                period_match = re.match(r'^(\d+)', line.strip())
                if not period_match:
                    continue
                period = period_match.group(1)
                
                # Find the value for this alternative using column position
                alt_pos = alt_positions[alt_name]
                
                # Extract the value at the column position
                # Split by tabs first, then by spaces if needed
                if '\t' in line:
                    # Tab-separated data
                    parts = line.split('\t')
                    # Find which part corresponds to this alternative
                    alt_index = alternative_names.index(alt_name) + 1  # +1 for period column
                    if alt_index < len(parts):
                        value_str = parts[alt_index].strip()
                        if value_str:  # Not empty
                            # Clean up the value (remove $ signs, handle negative values)
                            value_clean = value_str.replace('$', '').replace(',', '').strip()
                            if value_clean and value_clean != '':
                                cash_flows.append(f"Year {period}: {value_clean}")
                            else:
                                cash_flows.append(f"Year {period}: 0")
                        else:
                            cash_flows.append(f"Year {period}: 0")
                    else:
                        cash_flows.append(f"Year {period}: 0")
                else:
                    # Space-separated data - use column position approach
                    # This is more complex but handles missing values better
                    value_found = False
                    
                    # Try to extract value based on position
                    if alt_pos < len(line):
                        # Look for a number starting around the column position
                        search_start = max(0, alt_pos - 10)
                        search_end = min(len(line), alt_pos + 20)
                        search_area = line[search_start:search_end]
                        
                        # Find numbers in the search area
                        number_matches = re.findall(r'-?\$?[\d,]+\.?\d*', search_area)
                        if number_matches:
                            # Take the first number found
                            value_str = number_matches[0]
                            value_clean = value_str.replace('$', '').replace(',', '').strip()
                            cash_flows.append(f"Year {period}: {value_clean}")
                            value_found = True
                    
                    if not value_found:
                        cash_flows.append(f"Year {period}: 0")
            
            # Create a focused description for this alternative
            if cash_flows:
                alt_description = f"Project {alt_name} has the following cash flows: " + ", ".join(cash_flows) + ". Use these exact values without any scaling or multiplication."
            else:
                alt_description = f"Project {alt_name} from the given alternatives."
            
            alternative_descriptions[alt_name] = alt_description
        
        return alternative_descriptions
    
    @classmethod
    def _create_focused_description(cls, description: str, alternative_name: str) -> str:
        """
        Create a focused description for a specific alternative.
        
        Args:
            description: Full comparison description
            alternative_name: Name of the alternative to focus on
            
        Returns:
            str: Focused description for the alternative
        """
        # Split description into sentences
        sentences = re.split(r'[.!?]+', description)
        
        # Find sentences that mention this alternative
        relevant_sentences = []
        alt_name_lower = alternative_name.lower()
        
        for sentence in sentences:
            sentence = sentence.strip()
            if sentence and alt_name_lower in sentence.lower():
                relevant_sentences.append(sentence)
        
        # If we found relevant sentences, use them
        if relevant_sentences:
            focused_description = '. '.join(relevant_sentences) + '.'
            
            # Add context about the project type from the first sentence
            first_sentence = sentences[0].strip() if sentences else ""
            if first_sentence and alt_name_lower not in first_sentence.lower():
                # Extract the general project context
                context_match = re.search(r'(.*?considering.*?equipment)', first_sentence, re.IGNORECASE)
                if context_match:
                    context = context_match.group(1)
                    focused_description = f"{context} - {alternative_name} option: {focused_description}"
                else:
                    focused_description = f"{alternative_name} option: {focused_description}"
            
            return focused_description
        
        # Fallback: return the original description with a focus instruction
        return f"Focus on {alternative_name} option only: {description}"


def compare_alternatives(alternatives: List[Tuple[FinancialParameters, EvaluationResults, InvestmentDecision]]) -> ComparisonResult:
    """
    Compare multiple investment alternatives and determine the best option.
    
    Args:
        alternatives: List of tuples containing (FinancialParameters, EvaluationResults, InvestmentDecision)
        
    Returns:
        ComparisonResult: Comparison results with recommendation
        
    Raises:
        ValueError: If alternatives list is empty or invalid
    """
    if not alternatives:
        raise ValueError("alternatives list cannot be empty")
    
    if len(alternatives) < 2:
        raise ValueError("comparison requires at least 2 alternatives")
    
    # Filter only approved alternatives
    approved_alternatives = []
    for i, (params, results, decision) in enumerate(alternatives):
        if decision.recommendation == "APPROVE":
            approved_alternatives.append((i, params, results, decision))
    
    if not approved_alternatives:
        # No alternatives are approved
        recommended_idx = 0  # Default to first alternative
        summary = "None of the alternatives meet the investment criteria (all have negative NPV). "
        summary += "Consider revising the projects or exploring other options."
    elif len(approved_alternatives) == 1:
        # Only one alternative is approved
        recommended_idx = approved_alternatives[0][0]
        params, results, decision = approved_alternatives[0][1], approved_alternatives[0][2], approved_alternatives[0][3]
        summary = f"{params.project_name} is the only viable option with NPV of ${results.npv:,.2f} and IRR of {results.irr:.1%}."
    else:
        # Multiple alternatives are approved - rank by NPV, then by lowest capital investment
        approved_alternatives.sort(key=lambda x: (-x[2].npv, -x[1].initial_investment))
        recommended_idx = approved_alternatives[0][0]
        
        best_params, best_results, best_decision = approved_alternatives[0][1], approved_alternatives[0][2], approved_alternatives[0][3]
        
        summary = f"{best_params.project_name} is recommended with the highest NPV of ${best_results.npv:,.2f} "
        summary += f"and IRR of {best_results.irr:.1%}. "
        
        # Add comparison with other alternatives
        if len(approved_alternatives) > 1:
            second_best = approved_alternatives[1]
            second_params, second_results = second_best[1], second_best[2]
            npv_advantage = best_results.npv - second_results.npv
            summary += f"This provides ${npv_advantage:,.2f} more value than {second_params.project_name}."
    
    return ComparisonResult(
        alternatives=alternatives,
        recommended_alternative=recommended_idx,
        comparison_summary=summary
    )