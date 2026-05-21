"""
Test MCP HTTP SSE Server Connection
Test connection to the HTTP server and retrieve core server tools
"""

import requests
import json
import sys


def test_http_server():
    """Test HTTP server connection and list core tools"""
    
    base_url = "http://localhost:8000"
    
    print("\n" + "="*70)
    print("  Testing MCP HTTP SSE Server")
    print("="*70 + "\n")
    
    # Step 1: Health check
    print("1. Checking server health...")
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            health = response.json()
            print(f"   [OK] Server is running")
            print(f"   Status: {health.get('status', 'unknown')}\n")
        else:
            print(f"   [WARN] Server returned status {response.status_code}")
            print(f"   Response: {response.text}\n")
    except Exception as e:
        print(f"   [ERROR] Health check failed: {e}\n")
        return False
    
    # Step 2: List available servers
    print("2. Listing available MCP servers...")
    try:
        response = requests.get(f"{base_url}/servers", timeout=5)
        if response.status_code == 200:
            data = response.json()
            servers = data.get('servers', [])
            print(f"   [OK] Found {len(servers)} server(s):\n")
            for server in servers:
                print(f"      - {server['name']}: {server.get('description', 'No description')}")
            print()
        else:
            print(f"   [ERROR] Failed to list servers: {response.status_code}")
            return False
    except Exception as e:
        print(f"   [ERROR] {e}\n")
        return False
    
    # Step 3: Get core server tools
    print("3. Fetching core server tools (this may take 30-60 seconds)...")
    try:
        response = requests.get(f"{base_url}/servers/core/tools", timeout=60)
        if response.status_code == 200:
            data = response.json()
            tools = data.get('tools', [])
            print(f"   [OK] Found {len(tools)} tool(s)\n")
            
            # Display tools
            print("="*70)
            print(f"  CORE SERVER TOOLS ({len(tools)} total)")
            print("="*70 + "\n")
            
            for i, tool in enumerate(tools, 1):
                print(f"{i}. {tool['name']}")
                desc = tool.get('description', 'No description')
                print(f"   {desc}")
                
                # Show parameters if available
                if 'inputSchema' in tool:
                    schema = tool['inputSchema']
                    if 'properties' in schema and schema['properties']:
                        print(f"   Parameters:")
                        required = schema.get('required', [])
                        for param_name, param_info in schema['properties'].items():
                            param_type = param_info.get('type', 'unknown')
                            req_marker = " (required)" if param_name in required else " (optional)"
                            print(f"     - {param_name} ({param_type}){req_marker}")
                print()
            
            # Save to file
            output_file = "core_server_tools_http.json"
            with open(output_file, 'w') as f:
                json.dump({
                    'server': 'core',
                    'connection': 'http',
                    'url': base_url,
                    'tool_count': len(tools),
                    'tools': tools
                }, f, indent=2)
            
            print("="*70)
            print("  SUMMARY")
            print("="*70 + "\n")
            print(f"[OK] Total Tools: {len(tools)}")
            print(f"[OK] Connection: HTTP SSE Server")
            print(f"[OK] URL: {base_url}")
            print(f"[OK] Tools saved to: {output_file}\n")
            
            return True
            
        else:
            print(f"   [ERROR] Failed to get tools: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"   [ERROR] {e}\n")
        return False


def test_tool_call():
    """Test calling a simple tool"""
    base_url = "http://localhost:8000"
    
    print("\n" + "="*70)
    print("  Testing Tool Call")
    print("="*70 + "\n")
    
    print("4. Testing list_object_stores tool...")
    try:
        response = requests.post(
            f"{base_url}/servers/core/tools/list_object_stores",
            json={"tool_name": "list_object_stores", "arguments": {}},
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"   [OK] Tool executed successfully")
            print(f"   Result: {json.dumps(result, indent=2)}\n")
            return True
        else:
            print(f"   [ERROR] Tool call failed: {response.status_code}")
            print(f"   Response: {response.text}\n")
            return False
            
    except Exception as e:
        print(f"   [ERROR] {e}\n")
        return False


if __name__ == "__main__":
    try:
        print("""
================================================================
                                                              
     MCP HTTP SSE Server Connection Test
     Testing HTTP connection to MCP servers
                                                              
================================================================
        """)
        
        # Test server connection and list tools
        success = test_http_server()
        
        if success:
            # Try to call a tool
            test_tool_call()
        
        sys.exit(0 if success else 1)
        
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

# Made with Bob
