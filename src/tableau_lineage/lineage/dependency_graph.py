"""Dependency graph builder."""

import logging
from typing import Dict, List, Set
import networkx as nx

from tableau_lineage.models import Flow, Node, LineageGraph
from tableau_lineage.parser import NodeParser

logger = logging.getLogger(__name__)


class DependencyGraph:
    """Builds dependency graph for flows."""

    def __init__(self, flow: Flow):
        """
        Initialize dependency graph builder.

        Args:
            flow: Parsed flow object
        """
        self.flow = flow
        self.graph = nx.DiGraph()

    def build(self) -> nx.DiGraph:
        """
        Build directed acyclic graph of node dependencies.

        Returns:
            NetworkX DiGraph
        """
        logger.info("Building dependency graph...")

        # Add all nodes
        for node_id, node in self.flow.nodes.items():
            self.graph.add_node(
                node_id, name=node.name, type=node.node_type, base_type=node.base_type
            )

        # Add edges
        for node_id, node in self.flow.nodes.items():
            for next_node_id in NodeParser.get_next_node_ids(node):
                self.graph.add_edge(node_id, next_node_id)

        logger.info(
            f"Graph built with {self.graph.number_of_nodes()} nodes "
            f"and {self.graph.number_of_edges()} edges"
        )
        return self.graph

    def get_upstream_nodes(self, node_id: str) -> List[str]:
        """Get all nodes upstream of given node."""
        if node_id not in self.graph:
            return []
        return list(self.graph.predecessors(node_id))

    def get_downstream_nodes(self, node_id: str) -> List[str]:
        """Get all nodes downstream of given node."""
        if node_id not in self.graph:
            return []
        return list(self.graph.successors(node_id))

    def get_all_upstream_recursive(self, node_id: str) -> Set[str]:
        """Get all upstream nodes recursively."""
        if node_id not in self.graph:
            return set()
        return set(nx.ancestors(self.graph, node_id))

    def get_all_downstream_recursive(self, node_id: str) -> Set[str]:
        """Get all downstream nodes recursively."""
        if node_id not in self.graph:
            return set()
        return set(nx.descendants(self.graph, node_id))

    def get_topological_order(self) -> List[str]:
        """Get nodes in topological order."""
        try:
            return list(nx.topological_sort(self.graph))
        except nx.NetworkXError:
            logger.warning("Graph has cycles, using initial nodes as starting point")
            return self.flow.initial_nodes

    def is_acyclic(self) -> bool:
        """Check if graph is acyclic."""
        return nx.is_directed_acyclic_graph(self.graph)
