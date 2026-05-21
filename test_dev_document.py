#!/usr/bin/env python3
"""
Test script to retrieve document properties from DEV environment
GUID: {809D259E-0000-CF1D-AA15-CE74C43C95C5}
"""

import requests
import json
from datetime import datetime

# Configuration
HTTP_ENDPOINT = "http://localhost:8000/sse"
GUID = "{809D259E-0000-CF1D-AA15-CE74C43C95C5}"

def get_document_properties(guid: str):
    """Retrieve document properties using the MCP HTTP endpoint"""
    
    print(f"\n{'='*80}")
    print(f"Testing Document Property Retrieval - DEV Environment")
    print(f"{'='*80}")
    print(f"Timestamp: {datetime.now().isoformat()}")
    print(f"Endpoint: {HTTP_ENDPOINT}")
    print(f"Document GUID: {guid}")
    print(f"{'='*80}\n")
    
    # Prepare the MCP request
    mcp_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": "get_document_by_id",
            "arguments": {
                "document_id": guid
            }
        }
    }
    
    print("Sending request to MCP server...")
    print(f"Request payload:\n{json.dumps(mcp_request, indent=2)}\n")
    
    try:
        # Send request
        start_time = datetime.now()
        response = requests.post(
            HTTP_ENDPOINT,
            json=mcp_request,
            headers={"Content-Type": "application/json"},
            timeout=60
        )
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        print(f"Response received in {duration:.2f} seconds")
        print(f"Status Code: {response.status_code}")
        print(f"{'='*80}\n")
        
        if response.status_code == 200:
            result = response.json()
            print("[SUCCESS] - Document Retrieved")
            print(f"\nFull Response:\n{json.dumps(result, indent=2)}\n")
            
            # Extract and display document properties
            if "result" in result and "content" in result["result"]:
                content = result["result"]["content"]
                if isinstance(content, list) and len(content) > 0:
                    text_content = content[0].get("text", "")
                    try:
                        doc_data = json.loads(text_content)
                        print(f"{'='*80}")
                        print("DOCUMENT PROPERTIES:")
                        print(f"{'='*80}")
                        for key, value in doc_data.items():
                            print(f"{key}: {value}")
                        print(f"{'='*80}\n")
                        return doc_data
                    except json.JSONDecodeError:
                        print(f"Document content (raw):\n{text_content}\n")
            
            return result
        else:
            print(f"[ERROR] - HTTP {response.status_code}")
            print(f"Response: {response.text}\n")
            return None
            
    except requests.exceptions.Timeout:
        print("[ERROR] - Request timed out after 60 seconds\n")
        return None
    except requests.exceptions.ConnectionError as e:
        print(f"[ERROR] - Connection failed: {e}\n")
        return None
    except Exception as e:
        print(f"[ERROR] - Unexpected error: {e}\n")
        return None

if __name__ == "__main__":
    result = get_document_properties(GUID)
    
    if result:
        print("\n[SUCCESS] Test completed successfully")
    else:
        print("\n[FAILED] Test failed")

# Made with Bob
