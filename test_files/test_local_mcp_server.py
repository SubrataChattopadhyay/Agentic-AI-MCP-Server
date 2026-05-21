#!/usr/bin/env python3
"""Test MCP server locally without Docker to verify credentials"""

import os
import sys
import subprocess
import time

def test_local_mcp_server():
    """Run MCP HTTP server locally and test document retrieval"""
    
    print("=" * 80)
    print("Testing MCP Server Locally (Without Docker)")
    print("=" * 80)
    
    # Set environment variables from .env file
    env = os.environ.copy()
    env.update({
        'SERVER_URL': 'https://cpd-ejsentdemo.ibmejsentdemo-a77d60340023a6bc6f520169685a0756-0000.us-south.containers.appdomain.cloud/content-services-graphql/graphql',
        'USERNAME': 'ghrierad@us.ibm.com',
        'PASSWORD': 'gG3iEt*w-Eza9FLC',
        'OBJECT_STORE': 'GEJS-MEALA-OS',
        'SSL_ENABLED': 'C:/Bob_Projects_2026/FILENET_MCP_SERVER_MAY_2026/ibmejsentdemo.us-south.containers.appdomain.cloud-Dev.crt',
        'TOKEN_SSL_ENABLED': 'C:/Bob_Projects_2026/FILENET_MCP_SERVER_MAY_2026/ibmejsentdemo.us-south.containers.appdomain.cloud-Dev.crt',
        'LOG_LEVEL': 'INFO'
    })
    
    print("\n1. Starting local MCP HTTP server...")
    print(f"   Server URL: {env['SERVER_URL']}")
    print(f"   Username: {env['USERNAME']}")
    print(f"   Object Store: {env['OBJECT_STORE']}")
    print(f"   SSL Certificate: {env['SSL_ENABLED']}")
    
    # Start the MCP HTTP server locally
    server_process = None
    try:
        server_process = subprocess.Popen(
            ['python', 'ibm-content-services-mcp-server-main/mcp_http_sse_server.py'],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=os.getcwd()
        )
        
        print("\n2. Waiting for server to start (15 seconds)...")
        time.sleep(15)
        
        # Check if server is still running
        if server_process.poll() is not None:
            stdout, stderr = server_process.communicate()
            print("\n[FAILED] Server failed to start!")
            print("\nSTDOUT:")
            print(stdout)
            print("\nSTDERR:")
            print(stderr)
            return False
        
        print("   [OK] Server started successfully")
        
        # Now test the document retrieval
        print("\n3. Testing document retrieval with GUID...")
        import requests
        import json
        
        guid = "{809D259E-0000-CF1D-AA15-CE74C43C95C5}"
        url = "http://localhost:8000/servers/core/tools/get_document_properties"
        
        payload = {
            "arguments": {
                "identifier": guid
            }
        }
        
        print(f"   GUID: {guid}")
        print(f"   URL: {url}")
        
        response = requests.post(url, json=payload, timeout=60)
        
        print(f"\n4. Response received:")
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            result_text = result.get('result', [{}])[0].get('text', '')
            
            if 'isError' in result_text and '"isError":true' in result_text:
                print("   [ERROR] Error in response:")
                print(f"   {result_text}")
                return False
            else:
                print("   [SUCCESS] Document properties retrieved!")
                print(f"\n   Response:")
                print(json.dumps(result, indent=2))
                return True
        else:
            print(f"   [FAILED] Failed with status {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"\n[ERROR] Error: {type(e).__name__}: {e}")
        return False
    finally:
        if server_process:
            print("\n5. Stopping server...")
            server_process.terminate()
            try:
                server_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server_process.kill()
            print("   Server stopped")

if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("LOCAL MCP SERVER TEST")
    print("This test runs the MCP server directly on your machine (not in Docker)")
    print("to verify if the credentials work outside of Docker environment")
    print("=" * 80 + "\n")
    
    success = test_local_mcp_server()
    
    print("\n" + "=" * 80)
    if success:
        print("[SUCCESS] LOCAL TEST PASSED - Credentials work locally!")
        print("   This means the issue is Docker-specific (network/environment)")
    else:
        print("[FAILED] LOCAL TEST FAILED - Credentials don't work locally either")
        print("   This means the credentials themselves are invalid")
    print("=" * 80 + "\n")
    
    sys.exit(0 if success else 1)

# Made with Bob
