"""Column tracker for building lineage."""

import logging
from typing import Dict, List, Set

from tableau_lineage.models import (
    Flow,
    Node,
    ColumnLineage,
    Transformation,
    TransformationType,
    LineageGraph,
)
from tableau_lineage.parser import NodeParser, ExpressionParser

logger = logging.getLogger(__name__)


class ColumnTracker:
    """Tracks column lineage through a flow."""

    def __init__(self, flow: Flow):
        """
        Initialize the column tracker.

        Args:
            flow: The parsed Flow object
        """
        self.flow = flow
        self.lineage_graph = LineageGraph(flow_name=flow_path if hasattr(flow, 'flow_path') else "unknown")
        self.column_state: Dict[str, Dict[str, ColumnLineage]] = {}

    def track(self) -> LineageGraph:
        """
        Build complete column lineage for the flow.

        Returns:
            LineageGraph with all column lineage information
        """
        logger.info("Building column lineage...")

        # Start with input nodes
        input_nodes = self.flow.get_input_nodes()
        for node in input_nodes:
            self._process_input_node(node)

        # Process flow in topological order (simplified - would need proper graph traversal)
        processed = set()
        for node_id in self.flow.initial_nodes:
            self._process_node_recursive(node_id, processed)

        logger.info(f"Lineage built with {len(self.lineage_graph.columns)} column entries")
        return self.lineage_graph

    def _process_input_node(self, node: Node) -> None:
        """Process an input node to initialize column lineage."""
        logger.debug(f"Processing input node: {node.name}")

        node_columns = {}
        for field in NodeParser.extract_fields(node):
            lineage = ColumnLineage(
                column_name=field.name,
                node_id=node.id,
                node_name=node.name,
                data_type=field.type.value if field.type else None,
                source_columns=[],
                transformations=[],
                original_source=node.name,
                is_calculated=False,
            )
            self.lineage_graph.add_column(lineage)
            node_columns[field.name] = lineage

        self.column_state[node.id] = node_columns

    def _process_node_recursive(self, node_id: str, processed: Set[str]) -> None:
        """Recursively process nodes to build lineage."""
        if node_id in processed:
            return

        node = self.flow.get_node(node_id)
        if not node:
            return

        logger.debug(f"Processing node: {node.name}")

        # Process based on node type
        if node.base_type == "input":
            # Already processed
            pass
        elif node.base_type == "superNode":
            self._process_super_node(node)
        elif node.base_type == "transform":
            self._process_transform_node(node)

        processed.add(node_id)

        # Process next nodes
        for next_node in NodeParser.get_next_node_ids(node):
            self._process_node_recursive(next_node, processed)

    def _process_super_node(self, node: Node) -> None:
        """Process a super node (with annotations and actions)."""
        # Get input columns from previous node (simplified)
        current_columns = self._get_upstream_columns(node)

        # Process before action annotations
        if node.before_action_annotations:
            for annotation in node.before_action_annotations:
                ann_node = annotation.annotation_node
                current_columns = self._process_annotation(ann_node, current_columns, node)

        # Process action node
        if node.action_node:
            current_columns = self._process_action(node.action_node, current_columns, node)

        # Store state
        self.column_state[node.id] = current_columns

    def _process_transform_node(self, node: Node) -> None:
        """Process a simple transform node."""
        current_columns = self._get_upstream_columns(node)
        self.column_state[node.id] = current_columns

    def _process_annotation(
        self, ann_node, current_columns: Dict[str, ColumnLineage], parent_node: Node
    ) -> Dict[str, ColumnLineage]:
        """Process an annotation (transformation within super node)."""
        node_type = ann_node.node_type

        if ".RenameColumn" in node_type:
            return self._handle_rename(ann_node, current_columns, parent_node)
        elif ".AddColumn" in node_type:
            return self._handle_add_column(ann_node, current_columns, parent_node)
        elif ".RemoveColumns" in node_type:
            return self._handle_remove_columns(ann_node, current_columns)
        elif ".FilterOperation" in node_type:
            return self._handle_filter(ann_node, current_columns, parent_node)

        return current_columns

    def _process_action(
        self, action_node, current_columns: Dict[str, ColumnLineage], parent_node: Node
    ) -> Dict[str, ColumnLineage]:
        """Process an action node."""
        node_type = action_node.node_type

        if ".Aggregate" in node_type:
            return self._handle_aggregate(action_node, current_columns, parent_node)

        return current_columns

    def _handle_rename(
        self, ann_node, current_columns: Dict[str, ColumnLineage], parent_node: Node
    ) -> Dict[str, ColumnLineage]:
        """Handle column rename."""
        old_name = ann_node.column_name
        new_name = ann_node.rename

        if old_name in current_columns:
            lineage = current_columns[old_name]
            new_lineage = ColumnLineage(
                column_name=new_name,
                node_id=parent_node.id,
                node_name=parent_node.name,
                data_type=lineage.data_type,
                source_columns=[old_name],
                transformations=lineage.transformations
                + [
                    Transformation(
                        type=TransformationType.RENAME,
                        node_id=ann_node.id,
                        node_name=ann_node.name,
                        details=f"Renamed from {old_name} to {new_name}",
                    )
                ],
                original_source=lineage.original_source,
                is_calculated=False,
            )
            self.lineage_graph.add_column(new_lineage)

            # Update current state
            new_columns = current_columns.copy()
            del new_columns[old_name]
            new_columns[new_name] = new_lineage
            return new_columns

        return current_columns

    def _handle_add_column(
        self, ann_node, current_columns: Dict[str, ColumnLineage], parent_node: Node
    ) -> Dict[str, ColumnLineage]:
        """Handle calculated column."""
        column_name = ann_node.column_name
        expression = ann_node.expression

        # Extract source columns from expression
        source_columns = ExpressionParser.extract_column_references(expression)

        lineage = ColumnLineage(
            column_name=column_name,
            node_id=parent_node.id,
            node_name=parent_node.name,
            source_columns=list(source_columns),
            transformations=[
                Transformation(
                    type=TransformationType.CALCULATE,
                    node_id=ann_node.id,
                    node_name=ann_node.name,
                    expression=expression,
                )
            ],
            is_calculated=True,
            expression=expression,
        )
        self.lineage_graph.add_column(lineage)

        new_columns = current_columns.copy()
        new_columns[column_name] = lineage
        return new_columns

    def _handle_remove_columns(
        self, ann_node, current_columns: Dict[str, ColumnLineage]
    ) -> Dict[str, ColumnLineage]:
        """Handle column removal."""
        columns_to_remove = ann_node.column_names or []

        new_columns = current_columns.copy()
        for col in columns_to_remove:
            new_columns.pop(col, None)

        return new_columns

    def _handle_filter(
        self, ann_node, current_columns: Dict[str, ColumnLineage], parent_node: Node
    ) -> Dict[str, ColumnLineage]:
        """Handle filter operation (columns pass through with filter annotation)."""
        # Filters don't change columns, but we track them
        return current_columns

    def _handle_aggregate(
        self, action_node, current_columns: Dict[str, ColumnLineage], parent_node: Node
    ) -> Dict[str, ColumnLineage]:
        """Handle aggregation."""
        new_columns = {}

        # Add group by fields
        if action_node.group_by_fields:
            for group_field in action_node.group_by_fields:
                col_name = group_field.column_name
                if col_name in current_columns:
                    lineage = current_columns[col_name]
                    new_lineage = ColumnLineage(
                        column_name=col_name,
                        node_id=parent_node.id,
                        node_name=parent_node.name,
                        data_type=lineage.data_type,
                        source_columns=[col_name],
                        transformations=lineage.transformations
                        + [
                            Transformation(
                                type=TransformationType.PASSTHROUGH,
                                node_id=action_node.id,
                                node_name=action_node.name,
                                details="Group by field",
                            )
                        ],
                        original_source=lineage.original_source,
                    )
                    self.lineage_graph.add_column(new_lineage)
                    new_columns[col_name] = new_lineage

        # Add aggregate fields
        if action_node.aggregate_fields:
            for agg_field in action_node.aggregate_fields:
                col_name = agg_field.new_column_name or agg_field.column_name
                source_col = agg_field.column_name

                lineage = ColumnLineage(
                    column_name=col_name,
                    node_id=parent_node.id,
                    node_name=parent_node.name,
                    source_columns=[source_col],
                    transformations=[
                        Transformation(
                            type=TransformationType.AGGREGATE,
                            node_id=action_node.id,
                            node_name=action_node.name,
                            function=agg_field.function,
                            details=f"{agg_field.function}({source_col})",
                        )
                    ],
                    is_calculated=True,
                )
                self.lineage_graph.add_column(lineage)
                new_columns[col_name] = lineage

        return new_columns

    def _get_upstream_columns(self, node: Node) -> Dict[str, ColumnLineage]:
        """Get columns from upstream nodes."""
        # Simplified - would need to handle multiple inputs for joins
        upstream_columns = {}

        # Find nodes that point to this node (simplified)
        for node_id, state in self.column_state.items():
            other_node = self.flow.get_node(node_id)
            if other_node and node.id in NodeParser.get_next_node_ids(other_node):
                upstream_columns.update(state)

        return upstream_columns
