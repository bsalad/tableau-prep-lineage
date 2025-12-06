"""Expression translator for converting Tableau expressions to SQL."""

import re
import logging
from typing import Dict

logger = logging.getLogger(__name__)


class ExpressionTranslator:
    """Translates Tableau Prep expressions to SQL."""

    # Function mappings by dialect
    FUNCTION_MAPS: Dict[str, Dict[str, str]] = {
        "snowflake": {
            "TODAY": "CURRENT_DATE",
            "NOW": "CURRENT_TIMESTAMP",
            "DATEADD": "DATEADD",
            "DATEDIFF": "DATEDIFF",
            "LEN": "LENGTH",
            "ISNULL": "COALESCE",
        },
        "bigquery": {
            "TODAY": "CURRENT_DATE",
            "NOW": "CURRENT_TIMESTAMP",
            "DATEADD": "DATE_ADD",
            "DATEDIFF": "DATE_DIFF",
            "LEN": "LENGTH",
            "ISNULL": "COALESCE",
        },
        "postgres": {
            "TODAY": "CURRENT_DATE",
            "NOW": "CURRENT_TIMESTAMP",
            "DATEADD": "DATE_ADD",  # Custom macro needed
            "DATEDIFF": "DATE_DIFF",  # Custom macro needed
            "LEN": "LENGTH",
            "ISNULL": "COALESCE",
        },
    }

    def __init__(self, dialect: str = "snowflake"):
        """
        Initialize expression translator.

        Args:
            dialect: Target SQL dialect
        """
        self.dialect = dialect
        self.function_map = self.FUNCTION_MAPS.get(dialect, {})

    def translate(self, expression: str) -> str:
        """
        Translate Tableau expression to SQL.

        Args:
            expression: Tableau calculation expression

        Returns:
            Translated SQL expression
        """
        if not expression:
            return ""

        # Translate IF to CASE
        sql = self._translate_if_to_case(expression)

        # Translate functions
        for tableau_func, sql_func in self.function_map.items():
            pattern = rf'\b{tableau_func}\b'
            sql = re.sub(pattern, sql_func, sql, flags=re.IGNORECASE)

        # Translate column references [column] to column
        sql = self._translate_column_references(sql)

        return sql

    def _translate_if_to_case(self, expression: str) -> str:
        """Translate IF statement to CASE statement."""
        if not re.search(r'\bIF\b', expression, re.IGNORECASE):
            return expression

        # Simple IF to CASE translation
        # This is simplified - full implementation would need proper parsing
        sql = expression

        # Replace IF with CASE WHEN
        sql = re.sub(r'\bIF\b', 'CASE WHEN', sql, flags=re.IGNORECASE)

        # Replace THEN (keep as is)
        # Replace ELSEIF with WHEN
        sql = re.sub(r'\bELSEIF\b', 'WHEN', sql, flags=re.IGNORECASE)

        # Replace END with END
        # Ensure there's an END
        if not re.search(r'\bEND\b', sql, re.IGNORECASE):
            sql += ' END'

        return sql

    def _translate_column_references(self, expression: str) -> str:
        """Translate [column_name] to column_name."""
        # Replace [column] with column
        return re.sub(r'\[([^\]]+)\]', r'\1', expression)
