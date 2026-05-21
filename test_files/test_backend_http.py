"""
Test document GUID {70EA259E-0000-CF13-9D28-8DF998189BB9} via HTTP backend
"""

import requests
import json
import time

DOCUMENT_GUID = "{70EA259E-0000-CF13-9D28-8DF998189BB9}"
MCP_HTTP_URL = "http://localhost:8000"

def test_health():
    """Test HTTP server health"""
    print("=" * 80)
    print("Testing HTTP Server Health")
    print("=" * 80)
    try:
        response = requests.get(f"{MCP_HTTP_URL}/health", timeout=5)
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"[FAIL] Health check failed: {e}")
        return False

def test_core_server():
    """Test core server get_document_properties"""
    print("\n" + "=" * 80)
    print("Testing Core Server - get_document_properties")
    print("=" * 80)
    try:
        payload = {
            "tool_name": "get_document_properties",
            "arguments": {"identifier": DOCUMENT_GUID}
        }
        
        print(f"Calling: POST {MCP_HTTP_URL}/servers/core/tools/get_document_properties")
        print(f"Payload: {json.dumps(payload, indent=2)}")
        
        response = requests.post(
            f"{MCP_HTTP_URL}/servers/core/tools/get_document_properties",
            json=payload,
            timeout=60
        )
        
        print(f"\nStatus: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"[SUCCESS]")
            print(f"\nResponse:")
            print(json.dumps(result, indent=2))
            return True
        else:
            print(f"[FAILED]")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"[ERROR]: {e}")
        return False

def test_property_extraction():
    """Test property extraction server"""
    print("\n" + "=" * 80)
    print("Testing Property Extraction Server - property_extraction")
    print("=" * 80)
    try:
        payload = {
            "tool_name": "property_extraction",
            "arguments": {"identifier": DOCUMENT_GUID}
        }
        
        print(f"Calling: POST {MCP_HTTP_URL}/servers/property-extraction/tools/property_extraction")
        print(f"Payload: {json.dumps(payload, indent=2)}")
        
        response = requests.post(
            f"{MCP_HTTP_URL}/servers/property-extraction/tools/property_extraction",
            json=payload,
            timeout=60
        )
        
        print(f"\nStatus: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"[SUCCESS]")
            print(f"\nResponse:")
            print(json.dumps(result, indent=2))
            return True
        else:
            print(f"[FAILED]")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"[ERROR]: {e}")
        return False

if __name__ == "__main__":
    print(f"\n{'=' * 80}")
    print(f"BACKEND HTTP TEST FOR DOCUMENT: {DOCUMENT_GUID}")
    print(f"{'=' * 80}\n")
    
    # Wait for containers to be ready
    print("Waiting 10 seconds for containers to initialize...")
    time.sleep(10)
    
    # Test health
    health_ok = test_health()
    
    if not health_ok:
        print("\n[WARNING] HTTP server is not healthy. Waiting another 10 seconds...")
        time.sleep(10)
        health_ok = test_health()
    
    # Test core server
    core_ok = test_core_server()
    
    # Test property extraction
    pe_ok = test_property_extraction()
    
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"HTTP Server Health: {'[PASS]' if health_ok else '[FAIL]'}")
    print(f"Core Server (get_document_properties): {'[PASS]' if core_ok else '[FAIL]'}")
    print(f"Property Extraction Server: {'[PASS]' if pe_ok else '[FAIL]'}")
    print("=" * 80)

# Made with Bob
