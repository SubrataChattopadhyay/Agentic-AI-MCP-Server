"""
Find correct Zen/IAM endpoints for Cloud Pak
"""

import requests
from urllib3.exceptions import InsecureRequestWarning
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)

CPD_BASE = "https://cpd-ejsentdemo.ibmejsentdemo-a77d60340023a6bc6f520169685a0756-0000.us-south.containers.appdomain.cloud"

print("=" * 80)
print("Testing Cloud Pak Zen/IAM Endpoints")
print("=" * 80)

# Test various possible endpoints
endpoints_to_test = [
    "/v1/preauth/validateAuth",
    "/icp4d-api/v1/authorize",
    "/zen-data/v3/service_instances",
    "/idprovider/v1/auth/identitytoken",
    "/idmgmt/v1/auth/identitytoken",
    "/v1/auth/identitytoken",
]

print("\nTesting endpoints...")
for endpoint in endpoints_to_test:
    url = f"{CPD_BASE}{endpoint}"
    try:
        response = requests.get(url, timeout=5, verify=False)
        print(f"\n[{response.status_code}] {endpoint}")
        if response.status_code in [200, 401, 403]:
            print(f"  Response: {response.text[:200]}")
    except Exception as e:
        print(f"\n[ERROR] {endpoint}: {e}")

print("\n" + "=" * 80)
print("RECOMMENDATION")
print("=" * 80)
print("\nFor IBM Cloud Pak for Data, the authentication typically uses:")
print("1. Basic Auth directly to GraphQL endpoint (most common)")
print("2. Or obtain a bearer token from /icp4d-api/v1/authorize")
print("\nSince this is IBM Cloud (not on-prem Cloud Pak), try:")
print("- Remove all ZENIAM variables from .env")
print("- Keep only USERNAME, PASSWORD, and set SSL_ENABLED=false")
print("- The system will fall back to Basic Auth")
print("=" * 80)

# Made with Bob
