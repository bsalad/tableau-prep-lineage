"""Flow parser for Tableau Prep flows."""

import json
import logging
from pathlib import Path
from typing import Union

from tableau_lineage.models import Flow

logger = logging.getLogger(__name__)


class FlowParser:
    """Parser for Tableau Prep flow files (.tfl)."""

    def __init__(self, flow_path: Union[str, Path]):
        """
        Initialize the flow parser.

        Args:
            flow_path: Path to the .tfl file
        """
        self.flow_path = Path(flow_path)
        if not self.flow_path.exists():
            raise FileNotFoundError(f"Flow file not found: {flow_path}")

    def parse(self) -> Flow:
        """
        Parse the flow file and return a Flow object.

        Returns:
            Flow object containing the parsed flow definition

        Raises:
            ValueError: If the flow file is invalid
        """
        logger.info(f"Parsing flow file: {self.flow_path}")

        try:
            with open(self.flow_path, "r", encoding="utf-8") as f:
                flow_data = json.load(f)

            # Parse the flow using Pydantic model
            flow = Flow(**flow_data)

            logger.info(
                f"Successfully parsed flow with {len(flow.nodes)} nodes"
            )
            return flow

        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in flow file: {e}")
        except Exception as e:
            raise ValueError(f"Error parsing flow file: {e}")

    def get_flow_metadata(self) -> dict:
        """
        Get basic metadata about the flow without full parsing.

        Returns:
            Dictionary with flow metadata
        """
        with open(self.flow_path, "r", encoding="utf-8") as f:
            flow_data = json.load(f)

        return {
            "num_nodes": len(flow_data.get("nodes", {})),
            "num_initial_nodes": len(flow_data.get("initialNodes", [])),
            "has_parameters": bool(flow_data.get("parameters", {}).get("parameters")),
        }
