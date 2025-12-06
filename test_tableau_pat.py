"""Test Tableau Server connection with Personal Access Token."""

import logging
from tableau_lineage.server.graphql_client import TableauGraphQLClient

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    """Connect to Tableau Server using Personal Access Token."""

    # Server configuration
    server_url = "http://hersrv107"
    
    # Personal Access Token credentials
    # You can create a PAT in Tableau Server:
    # 1. Go to your user menu (top right)
    # 2. Select "My Account Settings"
    # 3. Scroll to "Personal Access Tokens"
    # 4. Click "Create new token"
    
    token_name = input("Enter your Personal Access Token name: ")
    token_value = input("Enter your Personal Access Token secret: ")

    # Initialize client with PAT
    logger.info(f"Connecting to Tableau Server: {server_url}")
    client = TableauGraphQLClient(
        server_url=server_url,
        token_name=token_name,
        token_value=token_value,
        site_id="",  # Default site (empty string)
        verify_ssl=False,  # Set to True if server has valid SSL cert
    )

    try:
        # Sign in with PAT
        if not client.sign_in():
            logger.error("Failed to authenticate with Personal Access Token")
            return

        logger.info("✓ Successfully authenticated with Personal Access Token!")
        logger.info(f"Site LUID: {client.site_luid}")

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

    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)

    finally:
        # Sign out
        client.sign_out()
        logger.info("\nDisconnected from Tableau Server")


if __name__ == "__main__":
    main()
