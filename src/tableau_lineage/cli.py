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
from tableau_lineage.server import TableauGraphQLClient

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


@cli.group()
def server():
    """Tableau Server integration commands."""
    pass


@server.command("list-flows")
@click.option("--server", "-s", required=True, help="Tableau Server URL")
@click.option("--username", "-u", help="Username (or set TABLEAU_USERNAME env var)")
@click.option("--password", "-p", help="Password (or set TABLEAU_PASSWORD env var)")
@click.option("--token-name", help="Personal access token name")
@click.option("--token-value", help="Personal access token value")
@click.option("--site", default="", help="Site ID (default site if not specified)")
@click.option("--limit", "-l", default=50, help="Maximum number of flows to return")
@click.option("--output", "-o", type=click.Path(), help="Output file for results")
def list_flows(
    server: str,
    username: str,
    password: str,
    token_name: str,
    token_value: str,
    site: str,
    limit: int,
    output: str,
):
    """List Tableau Prep flows from server."""
    import os
    import getpass

    # Get credentials
    if not token_name and not username:
        username = os.getenv("TABLEAU_USERNAME") or input("Username: ")
    if not token_name and not password:
        password = os.getenv("TABLEAU_PASSWORD") or getpass.getpass("Password: ")

    console.print(f"Connecting to: {server}")

    try:
        client = TableauGraphQLClient(
            server_url=server,
            username=username,
            password=password,
            token_name=token_name,
            token_value=token_value,
            site_id=site,
            verify_ssl=False,
        )

        if not client.sign_in():
            console.print("[red]✗ Authentication failed[/red]")
            sys.exit(1)

        console.print("[green]✓ Connected to Tableau Server[/green]")

        # Get flows
        with Progress(console=console) as progress:
            task = progress.add_task("Fetching flows...", total=None)
            flows = client.get_prep_flows(limit=limit)
            progress.update(task, completed=True)

        console.print(f"\n[green]✓ Found {len(flows)} Tableau Prep flows[/green]\n")

        # Display flows
        for i, flow in enumerate(flows, 1):
            console.print(f"{i}. [bold]{flow.get('name')}[/bold]")
            console.print(f"   LUID: {flow.get('luid')}")
            console.print(f"   Project: {flow.get('projectName', 'N/A')}")
            console.print(f"   Owner: {flow.get('owner', {}).get('username', 'N/A')}")
            console.print(f"   Updated: {flow.get('updatedAt', 'N/A')}\n")

        # Save to file
        if output:
            output_path = Path(output)
            output_path.write_text(json.dumps(flows, indent=2))
            console.print(f"[green]✓ Results saved to {output}[/green]")

        client.sign_out()

    except Exception as e:
        console.print(f"[red]✗ Error:[/red] {e}")
        sys.exit(1)


@server.command("download-flow")
@click.option("--server", "-s", required=True, help="Tableau Server URL")
@click.option("--username", "-u", help="Username")
@click.option("--password", "-p", help="Password")
@click.option("--token-name", help="Personal access token name")
@click.option("--token-value", help="Personal access token value")
@click.option("--site", default="", help="Site ID")
@click.option("--flow-luid", "-f", required=True, help="Flow LUID to download")
@click.option(
    "--output", "-o", type=click.Path(), required=True, help="Output file path"
)
def download_flow(
    server: str,
    username: str,
    password: str,
    token_name: str,
    token_value: str,
    site: str,
    flow_luid: str,
    output: str,
):
    """Download a Tableau Prep flow file from server."""
    import os
    import getpass

    if not token_name and not username:
        username = os.getenv("TABLEAU_USERNAME") or input("Username: ")
    if not token_name and not password:
        password = os.getenv("TABLEAU_PASSWORD") or getpass.getpass("Password: ")

    console.print(f"Downloading flow {flow_luid} from {server}")

    try:
        client = TableauGraphQLClient(
            server_url=server,
            username=username,
            password=password,
            token_name=token_name,
            token_value=token_value,
            site_id=site,
            verify_ssl=False,
        )

        if not client.sign_in():
            console.print("[red]✗ Authentication failed[/red]")
            sys.exit(1)

        # Download flow
        with Progress(console=console) as progress:
            task = progress.add_task("Downloading flow...", total=None)
            content = client.get_flow_file_content(flow_luid)
            progress.update(task, completed=True)

        if content:
            output_path = Path(output)
            output_path.write_bytes(content)
            console.print(f"[green]✓ Flow saved to {output}[/green]")
        else:
            console.print("[red]✗ Failed to download flow[/red]")
            sys.exit(1)

        client.sign_out()

    except Exception as e:
        console.print(f"[red]✗ Error:[/red] {e}")
        sys.exit(1)


@server.command("get-lineage")
@click.option("--server", "-s", required=True, help="Tableau Server URL")
@click.option("--username", "-u", help="Username")
@click.option("--password", "-p", help="Password")
@click.option("--token-name", help="Personal access token name")
@click.option("--token-value", help="Personal access token value")
@click.option("--site", default="", help="Site ID")
@click.option("--flow-luid", "-f", required=True, help="Flow LUID")
@click.option(
    "--output", "-o", type=click.Path(), required=True, help="Output file for lineage"
)
def get_lineage(
    server: str,
    username: str,
    password: str,
    token_name: str,
    token_value: str,
    site: str,
    flow_luid: str,
    output: str,
):
    """Get lineage for a Tableau Prep flow from server."""
    import os
    import getpass

    if not token_name and not username:
        username = os.getenv("TABLEAU_USERNAME") or input("Username: ")
    if not token_name and not password:
        password = os.getenv("TABLEAU_PASSWORD") or getpass.getpass("Password: ")

    console.print(f"Fetching lineage for flow {flow_luid}")

    try:
        client = TableauGraphQLClient(
            server_url=server,
            username=username,
            password=password,
            token_name=token_name,
            token_value=token_value,
            site_id=site,
            verify_ssl=False,
        )

        if not client.sign_in():
            console.print("[red]✗ Authentication failed[/red]")
            sys.exit(1)

        # Get lineage
        with Progress(console=console) as progress:
            task = progress.add_task("Fetching lineage...", total=None)
            lineage = client.get_flow_lineage(flow_luid)
            progress.update(task, completed=True)

        if lineage:
            console.print(f"\n[green]✓ Lineage retrieved[/green]\n")
            console.print(f"Flow: [bold]{lineage.get('name')}[/bold]")

            upstream_tables = lineage.get("upstreamTables", [])
            console.print(f"Upstream tables: {len(upstream_tables)}")

            downstream = lineage.get("downstreamDatasources", [])
            console.print(f"Downstream datasources: {len(downstream)}")

            # Save to file
            output_path = Path(output)
            output_path.write_text(json.dumps(lineage, indent=2))
            console.print(f"\n[green]✓ Lineage saved to {output}[/green]")
        else:
            console.print("[red]✗ No lineage data found[/red]")
            sys.exit(1)

        client.sign_out()

    except Exception as e:
        console.print(f"[red]✗ Error:[/red] {e}")
        sys.exit(1)


def main():
    """Entry point for CLI."""
    cli()


if __name__ == "__main__":
    main()
