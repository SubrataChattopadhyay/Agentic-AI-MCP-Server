"""
List All Tools from MCP Servers
Connects to MCP HTTP server and lists all available tools from all servers
"""

from mcp_client import MCPHTTPClient
import json


def print_section(title: str):
    """Print a formatted section header"""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")


def list_all_tools():
    """List all tools from all MCP servers"""
    
    # Initialize client (change URL if server is on different host)
    client = MCPHTTPClient(base_url="http://localhost:8000")
    
    try:
        # 1. Health Check
        print_section("1. Health Check")
        health = client.health_check()
        print(f"Status: {health['status']}")
        print(f"Connected Servers: {health['connected_servers']}")
        print(f"Servers: {', '.join(health['servers'])}")
        
        # 2. List All Servers
        print_section("2. Available Servers")
        servers = client.list_servers()
        for server in servers:
            status_icon = "✅" if server['status'] == 'connected' else "❌"
            print(f"  {status_icon} {server['name']}: {server['status']}")
        
        # 3. List Tools for Each Server
        print_section("3. Tools by Server")
        
        total_tools = 0
        all_tools_data = {}
        
        for server in servers:
            if server['status'] == 'connected':
                server_name = server['name']
                print(f"\n{server_name.upper()} Server")
                print("-" * 70)
                
                try:
                    tools = client.list_tools(server_name)
                    tool_count = len(tools)
                    total_tools += tool_count
                    all_tools_data[server_name] = tools
                    
                    print(f"Total Tools: {tool_count}\n")
                    
                    for i, tool in enumerate(tools, 1):
                        print(f"{i}. {tool['name']}")
                        print(f"   Description: {tool['description']}")
                        
                        # Print input schema if available
                        if 'input_schema' in tool and tool['input_schema']:
                            schema = tool['input_schema']
                            if 'properties' in schema and schema['properties']:
                                print(f"   Parameters:")
                                for param_name, param_info in schema['properties'].items():
                                    param_type = param_info.get('type', 'unknown')
                                    param_desc = param_info.get('description', 'No description')
                                    required = param_name in schema.get('required', [])
                                    req_marker = " (required)" if required else " (optional)"
                                    print(f"     - {param_name} ({param_type}){req_marker}")
                                    print(f"       {param_desc}")
                        print()
                
                except Exception as e:
                    print(f"❌ Error listing tools for {server_name}: {e}\n")
        
        # 4. Summary
        print_section("Summary")
        connected_count = len([s for s in servers if s['status'] == 'connected'])
        print(f"✅ Total Servers: {len(servers)}")
        print(f"✅ Connected Servers: {connected_count}")
        print(f"✅ Total Tools: {total_tools}")
        
        # 5. Save to JSON file
        output_file = "mcp_tools_list.json"
        with open(output_file, 'w') as f:
            json.dump({
                'servers': servers,
                'tools': all_tools_data,
                'summary': {
                    'total_servers': len(servers),
                    'connected_servers': connected_count,
                    'total_tools': total_tools
                }
            }, f, indent=2)
        
        print(f"\n📄 Tools list saved to: {output_file}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure MCP HTTP server is running:")
        print("   cd ibm-content-services-mcp-server-main")
        print("   docker-compose -f docker-compose-http.yml up -d")
        print("\n2. Check if server is accessible:")
        print("   curl http://localhost:8000/health")
        print("\n3. View server logs:")
        print("   docker logs mcp-http-server")


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║           MCP Tools Lister                                   ║
║           List all tools from all MCP servers                ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    list_all_tools()

# Made with Bob
