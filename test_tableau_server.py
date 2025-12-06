"""Test script to connect to Tableau Server and explore available flows."""

import os
import logging
from tableau_lineage.server.graphql_client import TableauGraphQLClient

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def main():
    """Connect to Tableau Server and explore flows."""

    # Server configuration
    server_url = "http://hersrv107"

    # Get credentials from environment or prompt
    username = os.getenv("TABLEAU_USERNAME")
    password = os.getenv("TABLEAU_PASSWORD")

    if not username:
        username = input("Enter Tableau Server username: ")
    if not password:
        import getpass

        password = getpass.getpass("Enter Tableau Server password: ")

    # Initialize client
    logger.info(f"Connecting to Tableau Server: {server_url}")
    client = TableauGraphQLClient(
        server_url=server_url,
        username=username,
        password=password,
        site_id="",  # Default site
        verify_ssl=False,  # Set to True if server has valid SSL cert
    )

    try:
        # Sign in
        if not client.sign_in():
            logger.error("Failed to authenticate with Tableau Server")
            return

        logger.info("✓ Successfully authenticated!")

        # Get list of Prep flows
        logger.info("\nFetching Tableau Prep flows...")
        flows = client.get_prep_flows(limit=50)

        if flows:
            logger.info(f"\n✓ Found {len(flows)} Tableau Prep flows:\n")
            for i, flow in enumerate(flows, 1):
                print(f"{i}. {flow.get('name')}")
                print(f"   LUID: {flow.get('luid')}")
                print(f"   Project: {flow.get('projectName', 'N/A')}")
                print(f"   Owner: {flow.get('owner', {}).get('username', 'N/A')}")
                print(f"   Updated: {flow.get('updatedAt', 'N/A')}")
                print()

            # Get detailed lineage for the first flow
            if flows:
                first_flow = flows[0]
                logger.info(f"\nFetching lineage for: {first_flow.get('name')}")
                lineage = client.get_flow_lineage(first_flow.get("luid"))

                if lineage:
                    print("\nFlow Lineage Details:")
                    print(f"  Name: {lineage.get('name')}")
                    print(f"  Description: {lineage.get('description', 'N/A')}")

                    # Upstream sources
                    upstream_tables = lineage.get("upstreamTables", [])
                    if upstream_tables:
                        print(f"\n  Upstream Tables ({len(upstream_tables)}):")
                        for table in upstream_tables[:5]:  # Show first 5
                            print(f"    - {table.get('schema')}.{table.get('name')}")
                            db = table.get("database", {})
                            print(
                                f"      Database: {db.get('name')} ({db.get('connectionType')})"
                            )

                    # Downstream outputs
                    downstream = lineage.get("downstreamDatasources", [])
                    if downstream:
                        print(f"\n  Downstream Datasources ({len(downstream)}):")
                        for ds in downstream:
                            print(f"    - {ds.get('name')}")

        else:
            logger.warning("No Tableau Prep flows found on the server")

        # Search for specific content
        search_term = input(
            "\nEnter search term to find flows (or press Enter to skip): "
        )
        if search_term:
            logger.info(f"\nSearching for: {search_term}")
            results = client.search_content(search_term)

            if results:
                print(f"\n✓ Found {len(results)} results:\n")
                for item in results:
                    print(f"  - [{item.get('type')}] {item.get('name')}")
                    print(f"    Project: {item.get('projectName', 'N/A')}")
                    print(f"    LUID: {item.get('luid')}")
                    print()
            else:
                print("No results found")

    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)

    finally:
        # Sign out
        client.sign_out()
        logger.info("\nDisconnected from Tableau Server")


if __name__ == "__main__":
    main()
