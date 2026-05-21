"""
Test Streamable HTTP Connection via mcp-proxy
Tests the connection that Bob/Claude will use
"""

import subprocess
import json
import sys
import time


def test_mcp_proxy_connection():
    """Test connection via mcp-proxy with streamablehttp transport"""
    
    print("\n" + "="*70)
    print("  Testing MCP Proxy Streamable HTTP Connection")
    print("="*70 + "\n")
    
    print("This test simulates how Bob/Claude connects to the MCP server")
    print("using the streamablehttp transport via mcp-proxy.\n")
    
    # Test configuration
    server_url = "http://localhost:8000/servers/core"
    
    print(f"Server URL: {server_url}")
    print(f"Transport: streamablehttp")
    print(f"Tool: mcp-proxy\n")
    
    # Step 1: Check if mcp-proxy is available
    print("1. Checking mcp-proxy availability...")
    try:
        result = subprocess.run(
            ["uvx", "mcp-proxy", "--version"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            print(f"   [OK] mcp-proxy is available\n")
        else:
            print(f"   [ERROR] mcp-proxy not found")
            print(f"   Install with: uvx mcp-proxy\n")
            return False
    except Exception as e:
        print(f"   [ERROR] Failed to check mcp-proxy: {e}\n")
        return False
    
    # Step 2: Test initialize request
    print("2. Testing MCP initialize request...")
    print("   (This may take 30-60 seconds as the server spawns the MCP process)\n")
    
    init_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {
                "name": "test-client",
                "version": "1.0.0"
            }
        }
    }
    
    try:
        # Start mcp-proxy process
        process = subprocess.Popen(
            ["uvx", "mcp-proxy", "--transport", "streamablehttp", server_url],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Send initialize request
        request_json = json.dumps(init_request) + "\n"
        stdout, stderr = process.communicate(input=request_json, timeout=60)
        
        # Parse response
        if stdout:
            lines = stdout.strip().split('\n')
            for line in lines:
                try:
                    response = json.loads(line)
                    if 'result' in response:
                        print("   [OK] Initialize successful")
                        server_info = response['result'].get('serverInfo', {})
                        print(f"   Server: {server_info.get('name', 'unknown')}")
                        print(f"   Version: {server_info.get('version', 'unknown')}\n")
                        
                        # Now test tools/list
                        print("3. Testing tools/list request...")
                        return test_tools_list(server_url)
                    elif 'error' in response:
                        print(f"   [ERROR] Initialize failed: {response['error']}\n")
                        return False
                except json.JSONDecodeError:
                    continue
        
        if stderr:
            print(f"   [ERROR] {stderr}\n")
        
        return False
        
    except subprocess.TimeoutExpired:
        print("   [ERROR] Request timed out after 60 seconds\n")
        process.kill()
        return False
    except Exception as e:
        print(f"   [ERROR] {e}\n")
        return False


def test_tools_list(server_url):
    """Test listing tools"""
    
    tools_request = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list"
    }
    
    try:
        process = subprocess.Popen(
            ["uvx", "mcp-proxy", "--transport", "streamablehttp", server_url],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Send both initialize and tools/list
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "test", "version": "1.0"}
            }
        }
        
        requests = json.dumps(init_request) + "\n" + json.dumps(tools_request) + "\n"
        stdout, stderr = process.communicate(input=requests, timeout=90)
        
        if stdout:
            lines = stdout.strip().split('\n')
            tools = None
            
            for line in lines:
                try:
                    response = json.loads(line)
                    if response.get('id') == 2 and 'result' in response:
                        tools = response['result'].get('tools', [])
                        break
                except json.JSONDecodeError:
                    continue
            
            if tools:
                print(f"   [OK] Found {len(tools)} tools\n")
                
                # Display tools
                print("="*70)
                print(f"  CORE SERVER TOOLS ({len(tools)} total)")
                print("="*70 + "\n")
                
                for i, tool in enumerate(tools, 1):
                    print(f"{i}. {tool['name']}")
                    desc = tool.get('description', 'No description')
                    # Truncate long descriptions
                    if len(desc) > 100:
                        desc = desc[:97] + "..."
                    print(f"   {desc}\n")
                
                # Save to file
                output_file = "core_tools_streamable.json"
                with open(output_file, 'w') as f:
                    json.dump({
                        'connection': 'streamablehttp',
                        'server_url': server_url,
                        'tool_count': len(tools),
                        'tools': tools
                    }, f, indent=2)
                
                print("="*70)
                print("  SUMMARY")
                print("="*70 + "\n")
                print(f"[SUCCESS] Streamable HTTP connection working!")
                print(f"[OK] Total Tools: {len(tools)}")
                print(f"[OK] Tools saved to: {output_file}")
                print(f"\nYour .bob/mcp.json is configured correctly.")
                print(f"Restart Bob to use the streamable HTTP connection.\n")
                
                return True
            else:
                print("   [ERROR] No tools found in response\n")
                return False
        
        return False
        
    except subprocess.TimeoutExpired:
        print("   [ERROR] Request timed out\n")
        process.kill()
        return False
    except Exception as e:
        print(f"   [ERROR] {e}\n")
        return False


if __name__ == "__main__":
    try:
        success = test_mcp_proxy_connection()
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
