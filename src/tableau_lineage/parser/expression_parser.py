"""Expression parser for Tableau calculations."""

import re
import logging
from typing import List, Optional, Set

logger = logging.getLogger(__name__)


class ExpressionParser:
    """Parser for Tableau Prep calculated field expressions."""

    # Tableau functions that need translation
    TABLEAU_FUNCTIONS = {
        "IF": "CASE",
        "DATEADD": "DATE_ADD",
        "TODAY": "CURRENT_DATE",
        "NOW": "CURRENT_TIMESTAMP",
        "CONTAINS": "LIKE",
        "ISNULL": "COALESCE",
        "LEN": "LENGTH",
        "FIND": "POSITION",
    }

    @staticmethod
    def extract_column_references(expression: str) -> Set[str]:
        """
        Extract column references from an expression.

        Args:
            expression: The Tableau calculation expression

        Returns:
            Set of column names referenced in the expression
        """
        if not expression:
            return set()

        # Pattern to match [column_name]
        pattern = r'\[([^\]]+)\]'
        matches = re.findall(pattern, expression)

        return set(matches)

    @staticmethod
    def parse_if_statement(expression: str) -> dict:
        """
        Parse an IF statement into structured format.

        Args:
            expression: IF statement expression

        Returns:
            Dictionary with conditions and values
        """
        # This is a simplified parser
        # Full implementation would use a proper expression parser
        structure = {
            "type": "if_statement",
            "conditions": [],
            "else_value": None,
        }

        # Extract conditions (simplified)
        if_pattern = r'IF\s+(.+?)\s+THEN\s+(.+?)(?:\s+ELSE|\s*$)'
        elseif_pattern = r'ELSEIF\s+(.+?)\s+THEN\s+(.+?)(?:\s+ELSE|\s*$)'

        if_match = re.search(if_pattern, expression, re.IGNORECASE)
        if if_match:
            structure["conditions"].append(
                {
                    "condition": if_match.group(1).strip(),
                    "value": if_match.group(2).strip(),
                }
            )

        # Find all ELSEIF clauses
        for match in re.finditer(elseif_pattern, expression, re.IGNORECASE):
            structure["conditions"].append(
                {
                    "condition": match.group(1).strip(),
                    "value": match.group(2).strip(),
                }
            )

        # Extract ELSE value
        else_match = re.search(r'ELSE\s+(.+?)\s*END', expression, re.IGNORECASE)
        if else_match:
            structure["else_value"] = else_match.group(1).strip()

        return structure

    @staticmethod
    def identify_functions(expression: str) -> List[str]:
        """
        Identify Tableau functions used in expression.

        Args:
            expression: The expression

        Returns:
            List of function names
        """
        if not expression:
            return []

        functions = []
        for func in ExpressionParser.TABLEAU_FUNCTIONS:
            if re.search(rf'\b{func}\b', expression, re.IGNORECASE):
                functions.append(func)

        return functions

    @staticmethod
    def get_expression_complexity(expression: str) -> dict:
        """
        Analyze expression complexity.

        Args:
            expression: The expression

        Returns:
            Dictionary with complexity metrics
        """
        if not expression:
            return {"complexity": "simple", "metrics": {}}

        metrics = {
            "length": len(expression),
            "num_columns": len(ExpressionParser.extract_column_references(expression)),
            "num_functions": len(ExpressionParser.identify_functions(expression)),
            "has_if": "IF" in expression.upper(),
            "has_case": "CASE" in expression.upper(),
            "nesting_level": expression.count("IF"),
        }

        # Determine complexity
        if metrics["nesting_level"] > 2 or metrics["length"] > 500:
            complexity = "complex"
        elif metrics["nesting_level"] > 0 or metrics["num_functions"] > 2:
            complexity = "moderate"
        else:
            complexity = "simple"

        return {"complexity": complexity, "metrics": metrics}
