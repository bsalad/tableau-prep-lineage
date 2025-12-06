"""Node parser for extracting node information."""

import logging
from typing import Dict, List, Optional

from tableau_lineage.models import Node, FieldDef, BaseNodeType

logger = logging.getLogger(__name__)


class NodeParser:
    """Parser for individual nodes in a flow."""

    @staticmethod
    def get_node_type_category(node: Node) -> BaseNodeType:
        """
        Categorize a node by its base type.

        Args:
            node: The node to categorize

        Returns:
            BaseNodeType enum value
        """
        return BaseNodeType(node.base_type)

    @staticmethod
    def extract_fields(node: Node) -> List[FieldDef]:
        """
        Extract fields from a node.

        Args:
            node: The node to extract fields from

        Returns:
            List of FieldDef objects
        """
        if node.fields:
            return node.fields
        return []

    @staticmethod
    def get_input_columns(node: Node) -> List[str]:
        """
        Get list of input column names for a node.

        Args:
            node: The node

        Returns:
            List of column names
        """
        fields = NodeParser.extract_fields(node)
        return [field.name for field in fields]

    @staticmethod
    def get_transformations(node: Node) -> List[Dict]:
        """
        Extract transformation information from a node.

        Args:
            node: The node

        Returns:
            List of transformation dictionaries
        """
        transformations = []

        # Handle super nodes with annotations
        if node.before_action_annotations:
            for annotation in node.before_action_annotations:
                ann_node = annotation.annotation_node
                transformations.append(
                    {
                        "type": ann_node.node_type,
                        "name": ann_node.name,
                        "id": ann_node.id,
                        "column_name": getattr(ann_node, "column_name", None),
                        "expression": getattr(ann_node, "expression", None),
                        "rename": getattr(ann_node, "rename", None),
                    }
                )

        # Handle action node
        if node.action_node:
            action = node.action_node
            transformations.append(
                {
                    "type": action.node_type,
                    "name": action.name,
                    "id": action.id,
                    "group_by_fields": action.group_by_fields,
                    "aggregate_fields": action.aggregate_fields,
                }
            )

        return transformations

    @staticmethod
    def is_input_node(node: Node) -> bool:
        """Check if node is an input node."""
        return node.base_type == BaseNodeType.INPUT

    @staticmethod
    def is_output_node(node: Node) -> bool:
        """Check if node is an output node."""
        return node.base_type == BaseNodeType.OUTPUT

    @staticmethod
    def get_next_node_ids(node: Node) -> List[str]:
        """
        Get IDs of all nodes that follow this node.

        Args:
            node: The node

        Returns:
            List of node IDs
        """
        return [next_node.next_node_id for next_node in node.next_nodes]

    @staticmethod
    def get_connection_info(node: Node) -> Optional[Dict]:
        """
        Get connection information for input nodes.

        Args:
            node: The node

        Returns:
            Connection information dict or None
        """
        if not NodeParser.is_input_node(node):
            return None

        return {
            "connection_id": node.connection_id,
            "attributes": node.connection_attributes,
        }
