"""Data models for Tableau Prep flows."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from enum import Enum

from pydantic import BaseModel, Field, ConfigDict


class NodeType(str, Enum):
    """Tableau Prep node types."""

    # Input nodes
    LOAD_SQL = "LoadSql"
    LOAD_EXCEL = "LoadExcel"
    LOAD_CSV = "LoadCsv"

    # Transform nodes
    SUPER_TRANSFORM = "SuperTransform"
    ADD_COLUMN = "AddColumn"
    RENAME_COLUMN = "RenameColumn"
    REMOVE_COLUMNS = "RemoveColumns"
    FILTER_OPERATION = "FilterOperation"
    REMAP = "Remap"

    # Aggregate nodes
    SUPER_AGGREGATE = "SuperAggregate"
    AGGREGATE = "Aggregate"

    # Join nodes
    JOIN = "Join"
    LEFT_JOIN = "LeftJoin"
    INNER_JOIN = "InnerJoin"
    OUTER_JOIN = "OuterJoin"

    # Union nodes
    UNION = "Union"

    # Output nodes
    OUTPUT_TDE = "OutputTde"
    OUTPUT_HYPER = "OutputHyper"
    OUTPUT_CSV = "OutputCsv"


class BaseNodeType(str, Enum):
    """Base node classification."""

    INPUT = "input"
    TRANSFORM = "transform"
    AGGREGATE = "aggregate"
    JOIN = "join"
    UNION = "union"
    OUTPUT = "output"
    SUPER_NODE = "superNode"


class FieldType(str, Enum):
    """Field data types."""

    STRING = "string"
    INTEGER = "integer"
    REAL = "real"
    BOOLEAN = "boolean"
    DATE = "date"
    DATETIME = "datetime"


class FieldDef(BaseModel):
    """Field definition in a node."""

    model_config = ConfigDict(populate_by_name=True)

    name: str
    type: FieldType
    collation: Optional[str] = None
    caption: Optional[str] = ""
    ordinal: Optional[int] = None
    is_generated: bool = Field(default=False, alias="isGenerated")


class NextNode(BaseModel):
    """Reference to the next node in the flow."""

    model_config = ConfigDict(populate_by_name=True)

    namespace: str = "Default"
    next_node_id: str = Field(alias="nextNodeId")
    next_namespace: str = Field(default="Default", alias="nextNamespace")


class GroupByField(BaseModel):
    """Group by field in aggregation."""

    model_config = ConfigDict(populate_by_name=True)

    column_name: str = Field(alias="columnName")
    function: str = "GroupBy"
    new_column_name: Optional[str] = Field(default=None, alias="newColumnName")
    special_field_type: Optional[str] = Field(default=None, alias="specialFieldType")


class AggregateField(BaseModel):
    """Aggregate field definition."""

    model_config = ConfigDict(populate_by_name=True)

    column_name: str = Field(alias="columnName")
    function: str  # SUM, AVG, COUNT, MIN, MAX, etc.
    new_column_name: Optional[str] = Field(default=None, alias="newColumnName")
    special_field_type: Optional[str] = Field(default=None, alias="specialFieldType")


class AnnotationNode(BaseModel):
    """Annotation node (transformation within a super node)."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    node_type: str = Field(alias="nodeType")
    name: str
    id: str
    base_type: str = Field(alias="baseType")
    next_nodes: List[NextNode] = Field(default_factory=list, alias="nextNodes")
    serialize: bool = False
    description: Optional[str] = None

    # Specific fields for different annotation types
    column_name: Optional[str] = Field(default=None, alias="columnName")
    rename: Optional[str] = None
    column_names: Optional[List[str]] = Field(default=None, alias="columnNames")
    expression: Optional[str] = None
    filter_expression: Optional[str] = Field(default=None, alias="filterExpression")
    values: Optional[Dict[str, List[str]]] = None


class ActionNode(BaseModel):
    """Action node (main action in a super node)."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    node_type: str = Field(alias="nodeType")
    name: str
    id: str
    base_type: str = Field(alias="baseType")
    next_nodes: List[NextNode] = Field(default_factory=list, alias="nextNodes")
    serialize: bool = False
    description: Optional[str] = None

    # Aggregate specific
    group_by_fields: Optional[List[GroupByField]] = Field(
        default=None, alias="groupByFields"
    )
    aggregate_fields: Optional[List[AggregateField]] = Field(
        default=None, alias="aggregateFields"
    )


class Annotation(BaseModel):
    """Annotation wrapper."""

    model_config = ConfigDict(populate_by_name=True)

    namespace: str = "Default"
    annotation_node: AnnotationNode = Field(alias="annotationNode")


class Node(BaseModel):
    """Tableau Prep flow node."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    node_type: str = Field(alias="nodeType")
    name: str
    id: str
    base_type: str = Field(alias="baseType")
    next_nodes: List[NextNode] = Field(default_factory=list, alias="nextNodes")
    serialize: bool = False
    description: Optional[str] = None

    # Input node specific
    connection_id: Optional[str] = Field(default=None, alias="connectionId")
    connection_attributes: Optional[Dict[str, Any]] = Field(
        default=None, alias="connectionAttributes"
    )
    fields: Optional[List[FieldDef]] = None

    # Super node specific
    before_action_annotations: Optional[List[Annotation]] = Field(
        default=None, alias="beforeActionAnnotations"
    )
    after_action_annotations: Optional[List[Annotation]] = Field(
        default=None, alias="afterActionAnnotations"
    )
    action_node: Optional[ActionNode] = Field(default=None, alias="actionNode")

    # Join specific
    join_type: Optional[str] = Field(default=None, alias="joinType")
    left_join_keys: Optional[List[str]] = Field(default=None, alias="leftJoinKeys")
    right_join_keys: Optional[List[str]] = Field(default=None, alias="rightJoinKeys")


class Flow(BaseModel):
    """Tableau Prep flow definition."""

    model_config = ConfigDict(populate_by_name=True)

    parameters: Dict[str, Any] = Field(default_factory=dict)
    initial_nodes: List[str] = Field(alias="initialNodes")
    nodes: Dict[str, Node]

    def get_node(self, node_id: str) -> Optional[Node]:
        """Get a node by ID."""
        return self.nodes.get(node_id)

    def get_input_nodes(self) -> List[Node]:
        """Get all input nodes."""
        return [
            node
            for node in self.nodes.values()
            if node.base_type == BaseNodeType.INPUT
        ]

    def get_output_nodes(self) -> List[Node]:
        """Get all output nodes."""
        return [
            node
            for node in self.nodes.values()
            if node.base_type == BaseNodeType.OUTPUT
        ]
