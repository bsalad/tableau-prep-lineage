"""Column lineage model."""

from typing import List, Optional, Set
from enum import Enum

from pydantic import BaseModel, Field


class TransformationType(str, Enum):
    """Types of column transformations."""

    RENAME = "rename"
    CALCULATE = "calculate"
    AGGREGATE = "aggregate"
    FILTER = "filter"
    CAST = "cast"
    PASSTHROUGH = "passthrough"
    DERIVED = "derived"


class Transformation(BaseModel):
    """A transformation applied to a column."""

    type: TransformationType
    node_id: str
    node_name: str
    expression: Optional[str] = None
    function: Optional[str] = None
    details: Optional[str] = None


class ColumnLineage(BaseModel):
    """Lineage information for a single column."""

    column_name: str
    node_id: str
    node_name: str
    data_type: Optional[str] = None

    # Source columns this column depends on
    source_columns: List[str] = Field(default_factory=list)

    # Transformations applied
    transformations: List[Transformation] = Field(default_factory=list)

    # Original source (input node)
    original_source: Optional[str] = None

    # Whether this is a calculated field
    is_calculated: bool = False

    # Expression if calculated
    expression: Optional[str] = None


class LineageGraph(BaseModel):
    """Complete lineage graph for a flow."""

    flow_name: str
    flow_id: Optional[str] = None

    # All columns in the flow
    columns: List[ColumnLineage] = Field(default_factory=list)

    # Mapping of column name to lineage
    column_map: dict[str, ColumnLineage] = Field(default_factory=dict)

    def add_column(self, lineage: ColumnLineage) -> None:
        """Add a column to the lineage graph."""
        key = f"{lineage.node_id}:{lineage.column_name}"
        self.column_map[key] = lineage
        self.columns.append(lineage)

    def get_column_lineage(self, node_id: str, column_name: str) -> Optional[ColumnLineage]:
        """Get lineage for a specific column."""
        key = f"{node_id}:{column_name}"
        return self.column_map.get(key)

    def get_all_sources(self, column_name: str, node_id: str) -> Set[str]:
        """Get all source columns recursively."""
        sources = set()
        lineage = self.get_column_lineage(node_id, column_name)

        if not lineage:
            return sources

        for source in lineage.source_columns:
            sources.add(source)
            # Recursively get sources of sources
            # This would need node tracking for full implementation

        return sources
