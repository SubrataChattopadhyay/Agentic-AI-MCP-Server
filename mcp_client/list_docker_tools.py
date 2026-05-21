"""
List Tools from Docker MCP Server
Directly queries MCP server running in Docker container
"""

import subprocess
import json
import sys


def send_mcp_request(container_name: str, method: str, params: dict | None = None):
    """
    Send an MCP request to a Docker container via stdio
    
    Args:
        container_name: Name of the Docker container
        method: MCP method to call (e.g., 'tools/list')
        params: Optional parameters for the method
    
    Returns:
        dict: Response from the MCP server
    """
    # Construct MCP JSON-RPC request
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": method
    }
    
    if params:
        request["params"] = params
    
    request_json = json.dumps(request) + "\n"
    
    try:
        # Send request to Docker container via stdin
        result = subprocess.run(
            ["docker", "exec", "-i", container_name, f"{container_name}"],
            input=request_json,
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode != 0:
            print(f"Error executing command: {result.stderr}")
            return None
        
        # Parse response (may have multiple lines, we want the JSON response)
        lines = result.stdout.strip().split('\n')
        for line in lines:
            try:
                response = json.loads(line)
                if 'result' in response or 'error' in response:
                    return response
            except json.JSONDecodeError:
                continue
        
        return None
        
    except subprocess.TimeoutExpired:
        print(f"Timeout waiting for response from {container_name}")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None


def list_tools_from_container(container_name: str):
    """
    List all tools from an MCP server container
    
    Args:
        container_name: Name of the Docker container
    """
    print(f"\n{'='*70}")
    print(f"  Listing Tools from {container_name}")
    print(f"{'='*70}\n")
    
    # First, try to initialize connection
    print("Initializing connection...")
    init_response = send_mcp_request(container_name, "initialize", {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {
            "name": "mcp-client",
            "version": "1.0.0"
        }
    })
    
    if not init_response:
        print("[ERROR] Failed to initialize connection")
        return None
    
    if 'error' in init_response:
        print(f"[ERROR] Initialization error: {init_response['error']}")
        return None
    
    print("[OK] Connection initialized\n")
    
    # Now list tools
    print("Fetching tools list...")
    tools_response = send_mcp_request(container_name, "tools/list")
    
    if not tools_response:
        print("[ERROR] Failed to get tools list")
        return None
    
    if 'error' in tools_response:
        print(f"[ERROR] Tools list error: {tools_response['error']}")
        return None
    
    if 'result' not in tools_response or 'tools' not in tools_response['result']:
        print("[ERROR] Invalid response format")
        return None
    
    tools = tools_response['result']['tools']
    print(f"[OK] Found {len(tools)} tools\n")
    
    # Display tools
    print(f"{'='*70}")
    print(f"  Tools List ({len(tools)} total)")
    print(f"{'='*70}\n")
    
    for i, tool in enumerate(tools, 1):
        print(f"{i}. {tool['name']}")
        print(f"   Description: {tool.get('description', 'No description')}")
        
        # Print input schema if available
        if 'inputSchema' in tool:
            schema = tool['inputSchema']
            if 'properties' in schema and schema['properties']:
                print(f"   Parameters:")
                required = schema.get('required', [])
                for param_name, param_info in schema['properties'].items():
                    param_type = param_info.get('type', 'unknown')
                    param_desc = param_info.get('description', 'No description')
                    req_marker = " (required)" if param_name in required else " (optional)"
                    print(f"     - {param_name} ({param_type}){req_marker}")
                    if param_desc != 'No description':
                        print(f"       {param_desc}")
        print()
    
    return tools


def main():
    """Main function"""
    print("""
================================================================
                                                              
     Docker MCP Tools Lister
     List tools from MCP server running in Docker
                                                              
================================================================
    """)
    
    # Default to core server, but allow command line argument
    container_name = "core-cs-mcp-server"
    
    if len(sys.argv) > 1:
        container_name = sys.argv[1]
    
    print(f"Target Container: {container_name}\n")
    
    # Check if container is running
    try:
        result = subprocess.run(
            ["docker", "ps", "--filter", f"name={container_name}", "--format", "{{.Names}}"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if container_name not in result.stdout:
            print(f"[ERROR] Container '{container_name}' is not running")
            print("\nAvailable MCP containers:")
            print("  - core-cs-mcp-server")
            print("  - ai-document-insight-cs-mcp-server")
            print("  - legal-hold-cs-mcp-server")
            print("  - property-extraction-cs-mcp-server")
            print("  - vector-search-cs-mcp-server")
            print("\nUsage: python list_docker_tools.py [container-name]")
            sys.exit(1)
        
        print(f"[OK] Container is running\n")
        
    except Exception as e:
        print(f"[ERROR] Failed to check Docker: {e}")
        sys.exit(1)
    
    # List tools
    tools = list_tools_from_container(container_name)
    
    if tools:
        # Save to file
        output_file = f"{container_name}_tools.json"
        with open(output_file, 'w') as f:
            json.dump({
                'container': container_name,
                'tool_count': len(tools),
                'tools': tools
            }, f, indent=2)
        
        print(f"\n{'='*70}")
        print(f"  Summary")
        print(f"{'='*70}\n")
        print(f"[OK] Total Tools: {len(tools)}")
        print(f"[INFO] Tools list saved to: {output_file}")
    else:
        print("\n[ERROR] Failed to retrieve tools list")
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        sys.exit(1)

# Made with Bob