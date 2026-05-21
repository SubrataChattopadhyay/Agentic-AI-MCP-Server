"""
Test script to retrieve document properties for a specific GUID
using the MCP HTTP server endpoint.
"""
import requests
import json

# GUID to test
guid = "{D0A4DF9A-0000-CF15-9A98-FFC2D37237F0}"

# MCP HTTP server endpoint
url = "http://localhost:8000/servers/core/tools/get_document_properties"

# Prepare the request payload
payload = {
    "arguments": {
        "identifier": guid
    }
}

print(f"Testing GUID: {guid}")
print(f"Endpoint: {url}")
print(f"Payload: {json.dumps(payload, indent=2)}")
print("-" * 80)

try:
    # Make the request
    response = requests.post(url, json=payload, timeout=60)
    
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    print("-" * 80)
    
    if response.status_code == 200:
        result = response.json()
        print("SUCCESS! Document properties retrieved:")
        print(json.dumps(result, indent=2))
    else:
        print(f"ERROR: Request failed with status {response.status_code}")
        print(f"Response: {response.text}")
        
except requests.exceptions.ConnectionError as e:
    print(f"CONNECTION ERROR: Could not connect to MCP server at {url}")
    print(f"Error: {e}")
    print("\nMake sure the Docker containers are running:")
    print("  cd ibm-content-services-mcp-server-main")
    print("  docker-compose -f docker-compose-http.yml up -d")
    
except requests.exceptions.Timeout:
    print(f"TIMEOUT: Request took longer than 60 seconds")
    
except Exception as e:
    print(f"UNEXPECTED ERROR: {type(e).__name__}: {e}")

# Made with Bob
