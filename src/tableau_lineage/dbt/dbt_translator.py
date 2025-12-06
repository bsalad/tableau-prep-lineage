"""dbt translator for converting Tableau Prep flows to dbt."""

import logging
from pathlib import Path
from typing import Dict, List, Optional

from tableau_lineage.models import Flow, Node
from tableau_lineage.parser import FlowParser, NodeParser

logger = logging.getLogger(__name__)


class DbtTranslator:
    """Translates Tableau Prep flows to dbt projects."""

    def __init__(
        self,
        flow_path: Path,
        output_dir: Path,
        dialect: str = "snowflake",
        generate_tests: bool = True,
        generate_docs: bool = True,
    ):
        """
        Initialize dbt translator.

        Args:
            flow_path: Path to Tableau Prep flow file
            output_dir: Directory to output dbt project
            dialect: SQL dialect (snowflake, bigquery, postgres, etc.)
            generate_tests: Whether to generate dbt tests
            generate_docs: Whether to generate documentation
        """
        self.flow_path = Path(flow_path)
        self.output_dir = Path(output_dir)
        self.dialect = dialect
        self.generate_tests = generate_tests
        self.generate_docs = generate_docs

        self.parser = FlowParser(flow_path)
        self.flow: Optional[Flow] = None

        # Model tracking
        self.staging_models: List[Dict] = []
        self.intermediate_models: List[Dict] = []
        self.mart_models: List[Dict] = []

    def translate(self) -> Dict:
        """
        Translate flow to dbt project.

        Returns:
            Dictionary with project structure
        """
        logger.info(f"Translating flow {self.flow_path} to dbt ({self.dialect})")

        # Parse flow
        self.flow = self.parser.parse()

        # Create output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Generate project structure
        self._create_project_structure()

        # Generate dbt_project.yml
        self._generate_dbt_project_yml()

        # Generate sources
        self._generate_sources()

        # Process nodes to generate models
        self._process_nodes()

        # Generate schema files
        if self.generate_docs:
            self._generate_schema_files()

        logger.info(f"dbt project generated at {self.output_dir}")

        return {
            "output_dir": str(self.output_dir),
            "staging_models": len(self.staging_models),
            "intermediate_models": len(self.intermediate_models),
            "mart_models": len(self.mart_models),
        }

    def _create_project_structure(self):
        """Create dbt project directory structure."""
        dirs = [
            self.output_dir / "models" / "staging",
            self.output_dir / "models" / "intermediate",
            self.output_dir / "models" / "marts",
            self.output_dir / "macros",
            self.output_dir / "tests",
        ]

        for dir_path in dirs:
            dir_path.mkdir(parents=True, exist_ok=True)

    def _generate_dbt_project_yml(self):
        """Generate dbt_project.yml file."""
        project_yml = f"""name: 'tableau_prep_migration'
version: '1.0.0'
config-version: 2

profile: 'default'

model-paths: ["models"]
analysis-paths: ["analyses"]
test-paths: ["tests"]
seed-paths: ["seeds"]
macro-paths: ["macros"]
snapshot-paths: ["snapshots"]

target-path: "target"
clean-targets:
  - "target"
  - "dbt_packages"

models:
  tableau_prep_migration:
    staging:
      +materialized: view
      +tags: ['staging', 'tableau_prep_migration']
    intermediate:
      +materialized: view
      +tags: ['intermediate', 'tableau_prep_migration']
    marts:
      +materialized: table
      +tags: ['marts', 'tableau_prep_migration']

vars:
  tableau_prep_flow_name: "{self.flow_path.stem}"
  migration_date: "{{{{ run_started_at.strftime('%Y-%m-%d') }}}}"
"""

        output_file = self.output_dir / "dbt_project.yml"
        output_file.write_text(project_yml)
        logger.info(f"Generated {output_file}")

    def _generate_sources(self):
        """Generate sources.yml for input nodes."""
        input_nodes = self.flow.get_input_nodes()

        if not input_nodes:
            return

        sources_yml = """version: 2

sources:
  - name: tableau_prep_source
    description: "Data sources from Tableau Prep flow"
    tables:
"""

        for node in input_nodes:
            table_name = self._extract_table_name(node)
            fields = NodeParser.extract_fields(node)

            sources_yml += f"""      - name: {table_name}
        description: "Source table (migrated from Tableau Prep)"
        meta:
          tableau_prep_node_id: "{node.id}"
          tableau_prep_node_name: "{node.name}"
"""

            if fields and self.generate_docs:
                sources_yml += "        columns:\n"
                for field in fields[:5]:  # Limit to first 5 for brevity
                    sources_yml += f"""          - name: {field.name}
            description: "{field.type.value if field.type else 'unknown'} field"
"""

        output_file = self.output_dir / "models" / "staging" / "sources.yml"
        output_file.write_text(sources_yml)
        logger.info(f"Generated {output_file}")

    def _process_nodes(self):
        """Process all nodes and generate appropriate models."""
        for node_id, node in self.flow.nodes.items():
            if node.base_type == "input":
                self._generate_staging_model(node)
            elif node.base_type in ["superNode", "transform"]:
                self._generate_intermediate_model(node)
            elif node.base_type == "output":
                self._generate_mart_model(node)

    def _generate_staging_model(self, node: Node):
        """Generate staging model for input node."""
        table_name = self._extract_table_name(node)
        model_name = f"stg_{table_name}"

        sql = f"""-- Staging model for {node.name}
-- Source: {node.name}

{{{{
    config(
        materialized='view',
        tags=['staging']
    )
}}}}

select *
from {{{{ source('tableau_prep_source', '{table_name}') }}}}
"""

        output_file = self.output_dir / "models" / "staging" / f"{model_name}.sql"
        output_file.write_text(sql)

        self.staging_models.append(
            {"name": model_name, "node_id": node.id, "file": output_file}
        )

    def _generate_intermediate_model(self, node: Node):
        """Generate intermediate model for transformation node."""
        model_name = f"int_{self._sanitize_name(node.name)}"

        sql = f"""-- Intermediate model: {node.name}
-- Tableau Prep Node ID: {node.id}

{{{{
    config(
        materialized='view',
        tags=['intermediate']
    )
}}}}

with source_data as (
    -- TODO: Reference upstream model
    select * from {{{{ ref('upstream_model') }}}}
)

select * from source_data
"""

        output_file = self.output_dir / "models" / "intermediate" / f"{model_name}.sql"
        output_file.write_text(sql)

        self.intermediate_models.append(
            {"name": model_name, "node_id": node.id, "file": output_file}
        )

    def _generate_mart_model(self, node: Node):
        """Generate mart model for output node."""
        model_name = f"mart_{self._sanitize_name(node.name)}"

        sql = f"""-- Mart model: {node.name}
-- Tableau Prep Output

{{{{
    config(
        materialized='table',
        tags=['marts']
    )
}}}}

with final as (
    -- TODO: Reference upstream model
    select * from {{{{ ref('upstream_model') }}}}
)

select * from final
"""

        output_file = self.output_dir / "models" / "marts" / f"{model_name}.sql"
        output_file.write_text(sql)

        self.mart_models.append(
            {"name": model_name, "node_id": node.id, "file": output_file}
        )

    def _generate_schema_files(self):
        """Generate schema.yml files for documentation."""
        # Staging schema
        if self.staging_models:
            staging_schema = """version: 2

models:
"""
            for model in self.staging_models:
                staging_schema += f"""  - name: {model['name']}
    description: "Staging model (migrated from Tableau Prep)"
    meta:
      tableau_prep_node_id: "{model['node_id']}"
"""

            output_file = self.output_dir / "models" / "staging" / "_staging.yml"
            output_file.write_text(staging_schema)

    def _extract_table_name(self, node: Node) -> str:
        """Extract table name from node connection attributes."""
        if node.connection_attributes and "tablename" in node.connection_attributes:
            table = node.connection_attributes["tablename"]
            # Clean up table name
            table = table.replace("[", "").replace("]", "").replace(".", "_")
            return table.split(".")[-1]  # Get last part if schema qualified

        return self._sanitize_name(node.name)

    def _sanitize_name(self, name: str) -> str:
        """Sanitize name for use in file names and model names."""
        # Replace spaces and special characters
        name = name.lower().replace(" ", "_").replace("-", "_")
        # Remove any other special characters
        name = "".join(c for c in name if c.isalnum() or c == "_")
        return name
