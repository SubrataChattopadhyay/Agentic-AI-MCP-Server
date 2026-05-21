#!/usr/bin/env python3
"""Test document retrieval for GUID {20CD4C98-0000-C315-99A4-83D94BAD67F9} - After MCP Reload"""

import requests
import json
import sys
from datetime import datetime

def test_document_retrieval():
    """Test retrieving document properties via MCP HTTP server"""
    
    print("=" * 80)
    print("MCP SERVER RELOAD TEST - GUID VERIFICATION")
    print("=" * 80)
    print(f"Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80 + "\n")
    
    guid = "{20CD4C98-0000-C315-99A4-83D94BAD67F9}"
    url = "http://localhost:8000/servers/core/tools/get_document_properties"
    
    payload = {
        "arguments": {
            "identifier": guid
        }
    }
    
    print(f"Testing document retrieval for GUID: {guid}")
    print(f"URL: {url}")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    print(f"Timestamp: {datetime.now().isoformat()}")
    print("-" * 80)
    
    try:
        response = requests.post(url, json=payload, timeout=60)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Time: {response.elapsed.total_seconds():.2f}s")
        print(f"Response Headers: {dict(response.headers)}")
        print("-" * 80)
        
        if response.status_code == 200:
            result = response.json()
            print("SUCCESS! Document properties retrieved:")
            print(json.dumps(result, indent=2))
            print("\n" + "=" * 80)
            print("TEST RESULT: PASSED")
            print("=" * 80)
            return True
        else:
            print(f"FAILED with status {response.status_code}")
            print(f"Response: {response.text}")
            print("\n" + "=" * 80)
            print("TEST RESULT: FAILED")
            print("=" * 80)
            return False
            
    except requests.exceptions.Timeout:
        print("ERROR: Request timed out after 60 seconds")
        print("\n" + "=" * 80)
        print("TEST RESULT: FAILED")
        print("=" * 80)
        return False
    except requests.exceptions.ConnectionError as e:
        print(f"ERROR: Connection failed - {e}")
        print("  Make sure the HTTP MCP server is running on localhost:8000")
        print("\n" + "=" * 80)
        print("TEST RESULT: FAILED")
        print("=" * 80)
        return False
    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}")
        print("\n" + "=" * 80)
        print("TEST RESULT: FAILED")
        print("=" * 80)
        return False

if __name__ == "__main__":
    success = test_document_retrieval()
    sys.exit(0 if success else 1)

# Made with Bob
