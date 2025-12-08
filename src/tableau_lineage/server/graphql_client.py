"""GraphQL client for Tableau Server Metadata API."""

import logging
from typing import Any, Dict, List, Optional
import requests
from requests.auth import HTTPBasicAuth
import xml.etree.ElementTree as ET

logger = logging.getLogger(__name__)


class TableauGraphQLClient:
    """Client for Tableau Server GraphQL Metadata API."""

    def __init__(
        self,
        server_url: str,
        username: Optional[str] = None,
        password: Optional[str] = None,
        token_name: Optional[str] = None,
        token_value: Optional[str] = None,
        site_id: str = "",
        verify_ssl: bool = True,
    ):
        """
        Initialize Tableau GraphQL client.

        Args:
            server_url: Tableau Server URL (e.g., 'http://hersrv107')
            username: Username for authentication
            password: Password for authentication
            token_name: Personal access token name (alternative to username/password)
            token_value: Personal access token value
            site_id: Site ID (empty string for default site)
            verify_ssl: Whether to verify SSL certificates
        """
        self.server_url = server_url.rstrip("/")
        self.username = username
        self.password = password
        self.token_name = token_name
        self.token_value = token_value
        self.site_id = site_id
        self.verify_ssl = verify_ssl
        self.auth_token = None
        self.site_luid = None

        # GraphQL endpoint
        self.graphql_url = f"{self.server_url}/api/metadata/graphql"

    def get_used_fields_for_workbook(self, workbook_luid: str) -> Dict[str, Any]:
        """
        Get only the fields actually used in sheets and dashboards for a workbook.
        
        This queries Sheet.datasourceFields which shows fields actively used in visualizations,
        not all fields available in data sources.
        
        Args:
            workbook_luid: LUID of the workbook
            
        Returns:
            Dict containing workbook metadata with used fields per sheet
        """
        query = """
        query UsedFieldsInWorkbook($luid: String!) {
          workbooksConnection(filter: {luidWithin: [$luid]}) {
            nodes {
              id
              luid
              name
              sheets {
                id
                name
                luid
                containedInDashboards {
                  id
                  name
                }
                datasourceFields {
                  id
                  name
                  fullyQualifiedName
                  datasource {
                    id
                    name
                    __typename
                  }
                  upstreamColumns {
                    id
                    name
                    remoteType
                    table {
                      id
                      name
                      __typename
                      ... on DatabaseTable {
                        schema
                        database {
                          id
                          name
                          connectionType
                        }
                      }
                      ... on CustomSQLTable {
                        name
                      }
                    }
                  }
                  upstreamTables {
                    id
                    name
                    __typename
                    ... on DatabaseTable {
                      schema
                      database {
                        id
                        name
                        connectionType
                      }
                    }
                  }
                }
              }
              dashboards {
                id
                name
                sheets {
                  id
                  name
                }
              }
            }
          }
        }
        """
        
        variables = {"luid": workbook_luid}
        return self.execute_query(query, variables)

    def sign_in(self) -> bool:
        """
        Sign in to Tableau Server and get authentication token.

        Returns:
            True if sign in successful, False otherwise
        """
        try:
            api_version = "3.19"  # Use latest stable API version
            auth_endpoint = f"{self.server_url}/api/{api_version}/auth/signin"

            if self.token_name and self.token_value:
                # Personal access token authentication (XML format)
                payload = f"""
                <tsRequest>
                    <credentials personalAccessTokenName="{self.token_name}" 
                                personalAccessTokenSecret="{self.token_value}">
                        <site contentUrl="{self.site_id}" />
                    </credentials>
                </tsRequest>
                """
            else:
                # Username/password authentication (XML format)
                payload = f"""
                <tsRequest>
                    <credentials name="{self.username}" password="{self.password}">
                        <site contentUrl="{self.site_id}" />
                    </credentials>
                </tsRequest>
                """

            headers = {"Content-Type": "application/xml", "Accept": "application/xml"}

            response = requests.post(
                auth_endpoint,
                data=payload.strip(),
                headers=headers,
                verify=self.verify_ssl,
            )
            response.raise_for_status()

            # Parse XML response
            root = ET.fromstring(response.content)
            # Handle namespace
            ns = {"t": "http://tableau.com/api"}
            credentials = root.find(".//t:credentials", ns)

            if credentials is not None:
                self.auth_token = credentials.get("token")
                site_elem = credentials.find("t:site", ns)
                if site_elem is not None:
                    self.site_luid = site_elem.get("id")

            if not self.auth_token:
                logger.error("No authentication token in response")
                return False

            logger.info(f"Successfully signed in to Tableau Server: {self.server_url}")
            return True

        except Exception as e:
            logger.error(f"Failed to sign in to Tableau Server: {e}")
            logger.debug(f"Response content: {response.text if 'response' in locals() else 'N/A'}")
            return False

    def execute_query(self, query: str, variables: Optional[Dict] = None) -> Dict:
        """
        Execute a GraphQL query against Tableau Server.

        Args:
            query: GraphQL query string
            variables: Optional variables for the query

        Returns:
            Query result as dictionary
        """
        if not self.auth_token:
            if not self.sign_in():
                raise Exception("Not authenticated. Please sign in first.")

        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "X-Tableau-Auth": self.auth_token,
        }

        payload = {"query": query}
        if variables:
            payload["variables"] = variables

        try:
            response = requests.post(
                self.graphql_url, json=payload, headers=headers, verify=self.verify_ssl
            )
            response.raise_for_status()
            result = response.json()
            
            # Check for GraphQL errors
            if "errors" in result:
                logger.error(f"GraphQL errors: {result['errors']}")
            
            return result

        except requests.exceptions.RequestException as e:
            logger.error(f"GraphQL query failed: {e}")
            if hasattr(e.response, 'text'):
                logger.error(f"Response: {e.response.text}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in GraphQL query: {e}")
            raise

    def get_prep_flows(self, limit: int = 100) -> List[Dict]:
        """
        Get list of Tableau Prep flows from the server.

        Args:
            limit: Maximum number of flows to return

        Returns:
            List of flow metadata dictionaries
        """
        query = """
        query GetPrepFlows {
            flowsConnection {
                nodes {
                    name
                    id
                    luid
                    description
                    projectName
                    createdAt
                    updatedAt
                    owner {
                        username
                    }
                }
            }
        }
        """

        result = self.execute_query(query)

        flows = []
        if result and "data" in result:
            if "flowsConnection" in result["data"]:
                flows = result["data"]["flowsConnection"].get("nodes", [])

        logger.info(f"Retrieved {len(flows)} Tableau Prep flows")
        return flows[:limit]  # Limit results client-side

    def get_flow_lineage(self, flow_luid: str) -> Dict:
        """
        Get lineage information for a specific Tableau Prep flow.

        Args:
            flow_luid: Flow LUID (unique identifier)

        Returns:
            Flow lineage metadata
        """
        query = """
        query GetFlowLineage($luid: String!) {
            flow(luid: $luid) {
                id
                luid
                name
                description
                projectName
                outputSteps {
                    id
                    stepType
                }
                upstreamDatabases {
                    id
                    name
                    connectionType
                }
                upstreamTables {
                    id
                    name
                    schema
                    database {
                        name
                        connectionType
                    }
                    columns {
                        id
                        name
                        remoteType
                    }
                }
                downstreamDatasources {
                    id
                    luid
                    name
                }
            }
        }
        """

        variables = {"luid": flow_luid}
        result = self.execute_query(query, variables)

        if "data" in result and "flow" in result["data"]:
            return result["data"]["flow"]
        return {}

    def get_database_tables(self, database_id: str) -> List[Dict]:
        """
        Get tables from a specific database.

        Args:
            database_id: Database ID

        Returns:
            List of table metadata
        """
        query = """
        query GetDatabaseTables($databaseId: String!) {
            database(id: $databaseId) {
                id
                name
                connectionType
                tables {
                    id
                    name
                    schema
                    columns {
                        id
                        name
                        remoteType
                        description
                    }
                }
            }
        }
        """

        variables = {"databaseId": database_id}
        result = self.execute_query(query, variables)

        if "data" in result and "database" in result["data"]:
            return result["data"]["database"].get("tables", [])
        return []

    def get_column_lineage(self, column_id: str) -> Dict:
        """
        Get upstream and downstream lineage for a column.

        Args:
            column_id: Column ID

        Returns:
            Column lineage information
        """
        query = """
        query GetColumnLineage($columnId: String!) {
            databaseColumn(id: $columnId) {
                id
                name
                remoteType
                description
                table {
                    id
                    name
                    schema
                }
                upstreamColumns {
                    id
                    name
                    remoteType
                    table {
                        name
                        schema
                    }
                }
                downstreamColumns {
                    id
                    name
                    remoteType
                    table {
                        name
                        schema
                    }
                }
            }
        }
        """

        variables = {"columnId": column_id}
        result = self.execute_query(query, variables)

        if "data" in result and "databaseColumn" in result["data"]:
            return result["data"]["databaseColumn"]
        return {}

    def search_content(
        self, search_term: str, content_types: Optional[List[str]] = None
    ) -> List[Dict]:
        """
        Search for content on Tableau Server.

        Args:
            search_term: Search term
            content_types: Optional list of content types to filter
                          (e.g., ['flow', 'datasource', 'workbook'])

        Returns:
            List of matching content items
        """
        query = """
        query SearchContent($searchTerm: String!) {
            flows(filter: {name: $searchTerm}) {
                id
                luid
                name
                description
                projectName
            }
            publishedDatasources(filter: {name: $searchTerm}) {
                id
                luid
                name
                description
                projectName
            }
        }
        """

        variables = {"searchTerm": search_term}
        result = self.execute_query(query, variables)

        content = []
        if "data" in result:
            if "flows" in result["data"]:
                content.extend(
                    [{"type": "flow", **flow} for flow in result["data"]["flows"]]
                )
            if "publishedDatasources" in result["data"]:
                content.extend(
                    [
                        {"type": "datasource", **ds}
                        for ds in result["data"]["publishedDatasources"]
                    ]
                )

        return content

    def get_flow_file_content(self, flow_luid: str) -> Optional[bytes]:
        """
        Download the flow file (.tfl) from Tableau Server.

        Args:
            flow_luid: Flow LUID

        Returns:
            Flow file content as bytes, or None if failed
        """
        if not self.auth_token:
            if not self.sign_in():
                raise Exception("Not authenticated. Please sign in first.")

        api_version = "3.19"
        download_url = f"{self.server_url}/api/{api_version}/sites/{self.site_luid}/flows/{flow_luid}/content"

        headers = {"X-Tableau-Auth": self.auth_token}

        try:
            response = requests.get(
                download_url, headers=headers, verify=self.verify_ssl
            )
            response.raise_for_status()

            logger.info(f"Successfully downloaded flow file for LUID: {flow_luid}")
            return response.content

        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to download flow file: {e}")
            return None

    def sign_out(self):
        """Sign out from Tableau Server."""
        if not self.auth_token:
            return

        try:
            api_version = "3.19"
            signout_url = f"{self.server_url}/api/{api_version}/auth/signout"
            headers = {"X-Tableau-Auth": self.auth_token}

            requests.post(signout_url, headers=headers, verify=self.verify_ssl)
            logger.info("Signed out from Tableau Server")

        except Exception as e:
            logger.error(f"Error signing out: {e}")

        finally:
            self.auth_token = None
            self.site_luid = None
