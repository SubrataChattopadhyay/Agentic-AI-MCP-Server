"""
Configure Zen/IAM Authentication for Cloud Pak
This script helps set up the correct authentication for Cloud Pak environments
"""

import os
from pathlib import Path

# Cloud Pak base URL
CPD_BASE_URL = "https://cpd-ejsentdemo.ibmejsentdemo-a77d60340023a6bc6f520169685a0756-0000.us-south.containers.appdomain.cloud"

# Zen/IAM Configuration
ZENIAM_CONFIG = f"""
# Optional: Cloud Pak for Business Automation (Zen/IAM) Configuration
ZENIAM_ZEN_URL={CPD_BASE_URL}/v1/preauth/validateAuth
ZENIAM_ZEN_SSL_ENABLED=false
ZENIAM_IAM_URL={CPD_BASE_URL}/idprovider/v1/auth/identitytoken
ZENIAM_IAM_SSL_ENABLED=false
ZENIAM_IAM_GRANT_TYPE=password
ZENIAM_IAM_SCOPE=openid
ZENIAM_IAM_USER=subrata_c@in.ibm.com
ZENIAM_IAM_PASSWORD=IBMIndia01May@2026
ZENIAM_CLIENT_ID=
ZENIAM_CLIENT_SECRET=
"""

print("=" * 80)
print("Cloud Pak Zen/IAM Authentication Configuration")
print("=" * 80)
print("\nDetected Cloud Pak environment at:")
print(CPD_BASE_URL)
print("\nThis environment requires Zen/IAM authentication instead of Basic Auth.")
print("\nProposed configuration:")
print(ZENIAM_CONFIG)
print("=" * 80)

# Read current .env file
env_path = Path("ibm-content-services-mcp-server-main/.env")
with open(env_path, 'r') as f:
    current_content = f.read()

# Check if Zen/IAM is already configured
if "ZENIAM_ZEN_URL=" in current_content and not current_content.startswith("#ZENIAM_ZEN_URL"):
    print("\n[INFO] Zen/IAM configuration already exists in .env file")
    print("Current configuration:")
    for line in current_content.split('\n'):
        if 'ZENIAM' in line and not line.strip().startswith('#'):
            print(f"  {line}")
else:
    print("\n[ACTION NEEDED] Zen/IAM configuration not found or commented out")
    print("\nTo fix authentication:")
    print("1. Uncomment the Zen/IAM section in .env file")
    print("2. Update the URLs and credentials")
    print("3. Set SSL_ENABLED=false (Cloud Pak often has certificate issues)")
    print("4. Restart Docker containers")

print("\n" + "=" * 80)
print("SOLUTION")
print("=" * 80)
print("Update ibm-content-services-mcp-server-main/.env with:")
print()
print("# Disable SSL for Cloud Pak (certificate issues)")
print("SSL_ENABLED=false")
print("TOKEN_SSL_ENABLED=false")
print()
print("# Enable Zen/IAM Authentication")
print(ZENIAM_CONFIG.strip())
print()
print("=" * 80)

# Made with Bob
