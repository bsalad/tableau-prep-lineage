"""Command-line interface for Tableau Lineage Extractor."""

import json
import logging
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.logging import RichHandler
from rich.progress import Progress

from tableau_lineage import __version__
from tableau_lineage.parser import FlowParser
from tableau_lineage.lineage import LineageBuilder
from tableau_lineage.dbt import DbtTranslator

# Set up rich console
console = Console()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, console=console)],
)
logger = logging.getLogger(__name__)


@click.group()
@click.version_option(version=__version__)
@click.option("--debug", is_flag=True, help="Enable debug logging")
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose output")
def cli(debug: bool, verbose: bool):
    """Tableau Lineage Extractor - Extract lineage and migrate to dbt."""
    if debug:
        logging.getLogger().setLevel(logging.DEBUG)
    elif verbose:
        logging.getLogger().setLevel(logging.INFO)
    else:
        logging.getLogger().setLevel(logging.WARNING)


@cli.command()
@click.argument("flow_file", type=click.Path(exists=True))
@click.option("--output", "-o", type=click.Path(), help="Output file for lineage")
@click.option(
    "--format",
    "-f",
    type=click.Choice(["json", "yaml"]),
    default="json",
    help="Output format",
)
def analyze(flow_file: str, output: str, format: str):
    """Analyze a Tableau Prep flow file."""
    console.print(f"[bold blue]Analyzing flow:[/bold blue] {flow_file}")

    try:
        parser = FlowParser(flow_file)
        flow = parser.parse()

        console.print(f"[green]✓[/green] Successfully parsed flow")
        console.print(f"  Nodes: {len(flow.nodes)}")
        console.print(f"  Initial nodes: {len(flow.initial_nodes)}")

        # Get metadata
        metadata = parser.get_flow_metadata()
        console.print("\n[bold]Flow Metadata:[/bold]")
        for key, value in metadata.items():
            console.print(f"  {key}: {value}")

        # Count node types
        node_types = {}
        for node in flow.nodes.values():
            base_type = node.base_type
            node_types[base_type] = node_types.get(base_type, 0) + 1

        console.print("\n[bold]Node Types:[/bold]")
        for node_type, count in sorted(node_types.items()):
            console.print(f"  {node_type}: {count}")

        # Save to file if requested
        if output:
            output_data = {
                "flow_file": str(flow_file),
                "metadata": metadata,
                "node_types": node_types,
                "nodes": [
                    {"id": node_id, "name": node.name, "type": node.node_type}
                    for node_id, node in flow.nodes.items()
                ],
            }

            with open(output, "w") as f:
                json.dump(output_data, f, indent=2)

            console.print(f"\n[green]✓[/green] Analysis saved to {output}")

    except Exception as e:
        console.print(f"[red]✗ Error:[/red] {e}")
        if logger.level == logging.DEBUG:
            raise
        sys.exit(1)


@cli.command()
@click.argument("flow_file", type=click.Path(exists=True))
@click.option("--column", "-c", help="Specific column to trace")
@click.option("--all-columns", is_flag=True, help="Get lineage for all columns")
@click.option("--output", "-o", type=click.Path(), help="Output file for lineage")
def lineage(flow_file: str, column: str, all_columns: bool, output: str):
    """Extract column lineage from flow."""
    console.print(f"[bold blue]Building lineage for:[/bold blue] {flow_file}")

    try:
        builder = LineageBuilder(flow_file)

        with Progress() as progress:
            task = progress.add_task("[cyan]Building lineage...", total=100)
            lineage_graph = builder.build()
            progress.update(task, completed=100)

        console.print(f"[green]✓[/green] Lineage built successfully")
        console.print(f"  Total columns tracked: {len(lineage_graph.columns)}")

        if column:
            # Show specific column lineage
            col_lineage = builder.get_column_lineage(column)
            if col_lineage:
                console.print(f"\n[bold]Lineage for column '{column}':[/bold]")
                console.print(f"  Node: {col_lineage.node_name}")
                console.print(f"  Source columns: {', '.join(col_lineage.source_columns)}")
                console.print(f"  Transformations: {len(col_lineage.transformations)}")
                if col_lineage.expression:
                    console.print(f"  Expression: {col_lineage.expression}")
            else:
                console.print(f"[yellow]Column '{column}' not found[/yellow]")

        elif all_columns:
            # Show summary of all columns
            console.print("\n[bold]All Columns:[/bold]")
            for col in lineage_graph.columns[:20]:  # Show first 20
                console.print(f"  • {col.column_name} ({col.node_name})")
            if len(lineage_graph.columns) > 20:
                console.print(f"  ... and {len(lineage_graph.columns) - 20} more")

        # Save to file if requested
        if output:
            output_data = builder.export_to_dict()
            with open(output, "w") as f:
                json.dump(output_data, f, indent=2)
            console.print(f"\n[green]✓[/green] Lineage saved to {output}")

    except Exception as e:
        console.print(f"[red]✗ Error:[/red] {e}")
        if logger.level == logging.DEBUG:
            raise
        sys.exit(1)


@cli.command(name="dbt-migrate")
@click.argument("flow_file", type=click.Path(exists=True))
@click.option(
    "--output",
    "-o",
    type=click.Path(),
    required=True,
    help="Output directory for dbt project",
)
@click.option(
    "--dialect",
    type=click.Choice(["snowflake", "bigquery", "postgres", "redshift"]),
    default="snowflake",
    help="SQL dialect",
)
@click.option("--generate-tests/--no-tests", default=True, help="Generate dbt tests")
@click.option("--generate-docs/--no-docs", default=True, help="Generate documentation")
def dbt_migrate(
    flow_file: str, output: str, dialect: str, generate_tests: bool, generate_docs: bool
):
    """Migrate Tableau Prep flow to dbt project."""
    console.print(f"[bold blue]Migrating flow to dbt:[/bold blue] {flow_file}")
    console.print(f"  Dialect: {dialect}")
    console.print(f"  Output: {output}")

    try:
        translator = DbtTranslator(
            flow_path=Path(flow_file),
            output_dir=Path(output),
            dialect=dialect,
            generate_tests=generate_tests,
            generate_docs=generate_docs,
        )

        with Progress() as progress:
            task = progress.add_task("[cyan]Generating dbt project...", total=100)
            result = translator.translate()
            progress.update(task, completed=100)

        console.print(f"\n[green]✓[/green] dbt project generated successfully!")
        console.print(f"  Staging models: {result['staging_models']}")
        console.print(f"  Intermediate models: {result['intermediate_models']}")
        console.print(f"  Mart models: {result['mart_models']}")
        console.print(f"\n[bold]Next steps:[/bold]")
        console.print(f"  1. cd {output}")
        console.print("  2. Configure profiles.yml")
        console.print("  3. dbt compile")
        console.print("  4. dbt run")

    except Exception as e:
        console.print(f"[red]✗ Error:[/red] {e}")
        if logger.level == logging.DEBUG:
            raise
        sys.exit(1)


@cli.command()
@click.argument("flow_file", type=click.Path(exists=True))
def validate(flow_file: str):
    """Validate a Tableau Prep flow file."""
    console.print(f"[bold blue]Validating flow:[/bold blue] {flow_file}")

    try:
        parser = FlowParser(flow_file)
        flow = parser.parse()

        console.print(f"[green]✓[/green] Flow file is valid")
        console.print(f"  Nodes: {len(flow.nodes)}")

        # Check for common issues
        issues = []

        # Check for orphaned nodes
        referenced_nodes = set()
        for node in flow.nodes.values():
            for next_node in node.next_nodes:
                referenced_nodes.add(next_node.next_node_id)

        orphaned = set(flow.nodes.keys()) - referenced_nodes - set(flow.initial_nodes)
        if orphaned:
            issues.append(f"Found {len(orphaned)} potentially orphaned nodes")

        if issues:
            console.print("\n[yellow]Warnings:[/yellow]")
            for issue in issues:
                console.print(f"  • {issue}")
        else:
            console.print("\n[green]No issues found![/green]")

    except Exception as e:
        console.print(f"[red]✗ Validation failed:[/red] {e}")
        sys.exit(1)


def main():
    """Entry point for CLI."""
    cli()


if __name__ == "__main__":
    main()
