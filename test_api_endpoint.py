"""Quick test to check Tableau Server API endpoint."""

import requests
import urllib3

# Disable SSL warnings for testing
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

server_url = "http://hersrv107"

# Test different API versions and endpoints
api_versions = ["3.19", "3.18", "3.17", "3.16", "3.15"]

for api_version in api_versions:
    auth_endpoint = f"{server_url}/api/{api_version}/auth/signin"
    print(f"\nTesting: {auth_endpoint}")
    
    try:
        response = requests.get(auth_endpoint, verify=False, timeout=5)
        print(f"  Status: {response.status_code}")
        print(f"  Content-Type: {response.headers.get('Content-Type')}")
        print(f"  Response preview: {response.text[:200]}")
    except Exception as e:
        print(f"  Error: {e}")

# Test if it's Tableau Server or Tableau Online
print(f"\n\nTesting base URL: {server_url}/api")
try:
    response = requests.get(f"{server_url}/api", verify=False, timeout=5)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text[:500]}")
except Exception as e:
    print(f"Error: {e}")

# Test metadata API
print(f"\n\nTesting metadata API: {server_url}/api/metadata/graphql")
try:
    response = requests.get(f"{server_url}/api/metadata/graphql", verify=False, timeout=5)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text[:500]}")
except Exception as e:
    print(f"Error: {e}")
