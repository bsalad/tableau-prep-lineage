"""Lineage builder that orchestrates lineage construction."""

import logging
from pathlib import Path
from typing import Union

from tableau_lineage.models import LineageGraph
from tableau_lineage.parser import FlowParser
from tableau_lineage.lineage.column_tracker import ColumnTracker
from tableau_lineage.lineage.dependency_graph import DependencyGraph

logger = logging.getLogger(__name__)


class LineageBuilder:
    """Main class for building complete lineage from a flow."""

    def __init__(self, flow_path: Union[str, Path]):
        """
        Initialize lineage builder.

        Args:
            flow_path: Path to the Tableau Prep flow file
        """
        self.flow_path = Path(flow_path)
        self.parser = FlowParser(flow_path)
        self.flow = None
        self.lineage_graph = None
        self.dependency_graph = None

    def build(self) -> LineageGraph:
        """
        Build complete lineage graph.

        Returns:
            LineageGraph object
        """
        logger.info(f"Building lineage for flow: {self.flow_path}")

        # Parse flow
        self.flow = self.parser.parse()

        # Build dependency graph
        dep_graph_builder = DependencyGraph(self.flow)
        self.dependency_graph = dep_graph_builder.build()

        # Build column lineage
        tracker = ColumnTracker(self.flow)
        self.lineage_graph = tracker.track()

        logger.info("Lineage build complete")
        return self.lineage_graph

    def get_column_lineage(self, column_name: str, node_id: str = None):
        """
        Get lineage for a specific column.

        Args:
            column_name: Name of the column
            node_id: Optional node ID to scope the search

        Returns:
            ColumnLineage object or None
        """
        if not self.lineage_graph:
            self.build()

        if node_id:
            return self.lineage_graph.get_column_lineage(node_id, column_name)

        # Find across all nodes
        for col_lineage in self.lineage_graph.columns:
            if col_lineage.column_name == column_name:
                return col_lineage

        return None

    def export_to_dict(self) -> dict:
        """Export lineage to dictionary format."""
        if not self.lineage_graph:
            self.build()

        return {
            "flow_name": self.lineage_graph.flow_name,
            "flow_id": self.lineage_graph.flow_id,
            "columns": [col.model_dump() for col in self.lineage_graph.columns],
            "total_columns": len(self.lineage_graph.columns),
        }
