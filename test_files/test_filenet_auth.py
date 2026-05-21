"""
Test FileNet GraphQL API Authentication
Diagnose the 401 authentication issue
"""

import requests
import json
import os
from dotenv import load_dotenv
import base64

# Load environment variables
load_dotenv('ibm-content-services-mcp-server-main/.env')

SERVER_URL = os.getenv('SERVER_URL')
USERNAME = os.getenv('USERNAME')
PASSWORD = os.getenv('PASSWORD')
OBJECT_STORE = os.getenv('OBJECT_STORE')
SSL_ENABLED = os.getenv('SSL_ENABLED', 'true')

print("=" * 80)
print("FileNet GraphQL API Authentication Test")
print("=" * 80)
print(f"Server URL: {SERVER_URL}")
print(f"Username: {USERNAME}")
print(f"Object Store: {OBJECT_STORE}")
print(f"SSL Enabled: {SSL_ENABLED}")
print("=" * 80)

# Test 1: Basic connectivity
print("\n[TEST 1] Testing basic connectivity...")
try:
    response = requests.get(
        SERVER_URL.replace('/graphql', ''),
        timeout=10,
        verify=(SSL_ENABLED.lower() == 'true')
    )
    print(f"Status: {response.status_code}")
    print(f"Response headers: {dict(response.headers)}")
except Exception as e:
    print(f"[FAIL] Connectivity test failed: {e}")

# Test 2: GraphQL endpoint with Basic Auth
print("\n[TEST 2] Testing GraphQL endpoint with Basic Auth...")
try:
    # Create Basic Auth header
    credentials = f"{USERNAME}:{PASSWORD}"
    encoded_credentials = base64.b64encode(credentials.encode()).decode()
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Basic {encoded_credentials}'
    }
    
    # Simple introspection query
    query = {
        "query": "{ __typename }"
    }
    
    print(f"Sending request to: {SERVER_URL}")
    print(f"Headers: {headers}")
    
    response = requests.post(
        SERVER_URL,
        json=query,
        headers=headers,
        timeout=30,
        verify=(SSL_ENABLED.lower() == 'true')
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    print(f"Response Body: {response.text[:500]}")
    
    if response.status_code == 200:
        print("[SUCCESS] Authentication successful!")
        data = response.json()
        print(f"Response data: {json.dumps(data, indent=2)}")
    elif response.status_code == 401:
        print("[FAIL] 401 Unauthorized - Invalid credentials or authentication method")
        print("Possible causes:")
        print("  1. Username or password is incorrect")
        print("  2. Account is locked or disabled")
        print("  3. Password has expired")
        print("  4. Server requires different authentication method (OAuth, Zen/IAM)")
    else:
        print(f"[FAIL] Unexpected status code: {response.status_code}")
        
except Exception as e:
    print(f"[ERROR] Request failed: {e}")

# Test 3: Try without SSL verification (if SSL is enabled)
if SSL_ENABLED.lower() == 'true':
    print("\n[TEST 3] Testing without SSL verification...")
    try:
        credentials = f"{USERNAME}:{PASSWORD}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Basic {encoded_credentials}'
        }
        
        query = {"query": "{ __typename }"}
        
        response = requests.post(
            SERVER_URL,
            json=query,
            headers=headers,
            timeout=30,
            verify=False  # Disable SSL verification
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("[SUCCESS] Authentication works without SSL verification!")
            print("Issue: SSL certificate validation is failing")
            print("Solution: Set SSL_ENABLED=false in .env file (for testing only)")
        elif response.status_code == 401:
            print("[FAIL] Still 401 - SSL is not the issue")
        else:
            print(f"Status: {response.status_code}")
            
    except Exception as e:
        print(f"[ERROR] Request failed: {e}")

# Test 4: Check if it's a Cloud Pak environment requiring Zen/IAM
print("\n[TEST 4] Checking if Cloud Pak Zen/IAM authentication is required...")
zen_url = SERVER_URL.replace('/content-services-graphql/graphql', '/v1/preauth/validateAuth')
print(f"Zen URL: {zen_url}")

try:
    response = requests.get(zen_url, timeout=10, verify=False)
    print(f"Zen endpoint status: {response.status_code}")
    if response.status_code in [200, 401, 403]:
        print("[INFO] This appears to be a Cloud Pak environment")
        print("You may need to use Zen/IAM authentication instead of Basic Auth")
        print("\nTo configure Zen/IAM authentication, update .env with:")
        print("ZENIAM_ZEN_URL=https://your-zen-host/v1/preauth/validateAuth")
        print("ZENIAM_IAM_URL=https://your-iam-host/idprovider/v1/auth/identitytoken")
        print("ZENIAM_IAM_USER=your_username")
        print("ZENIAM_IAM_PASSWORD=your_password")
        print("ZENIAM_CLIENT_ID=your_client_id")
        print("ZENIAM_CLIENT_SECRET=your_client_secret")
except Exception as e:
    print(f"Zen endpoint not accessible: {e}")

print("\n" + "=" * 80)
print("RECOMMENDATIONS")
print("=" * 80)
print("1. Verify credentials are correct and not expired")
print("2. Check if account is locked in the FileNet admin console")
print("3. If using Cloud Pak, switch to Zen/IAM authentication")
print("4. Try disabling SSL verification temporarily: SSL_ENABLED=false")
print("5. Contact FileNet administrator to verify account status")
print("=" * 80)

# Made with Bob
