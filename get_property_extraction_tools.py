"""
Get Property Extraction and Classification Server Tools
Retrieves all tools from the property-extraction-and-classification MCP server
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'mcp_client'))

from mcp_client import MCPHTTPClient
import json

def get_property_extraction_tools():
    """Get all tools from property-extraction-and-classification server"""
    
    client = MCPHTTPClient(base_url="http://localhost:8000")
    
    try:
        # Check health
        health = client.health_check()
        print(f"✅ Server Status: {health['status']}")
        print(f"Connected Servers: {health['connected_servers']}")
        
        # Get tools from property-extraction-and-classification server
        server_name = "property-extraction-and-classification"
        print(f"\n📋 Fetching tools from '{server_name}' server...")
        
        tools = client.list_tools(server_name)
        
        print(f"✅ Found {len(tools)} tools\n")
        
        # Save to JSON
        output_data = {
            "server": server_name,
            "connection": "http",
            "url": "http://localhost:8000",
            "tool_count": len(tools),
            "tools": tools
        }
        
        output_file = "property_extraction_tools_http.json"
        with open(output_file, 'w') as f:
            json.dump(output_data, f, indent=2)
        
        print(f"💾 Saved to: {output_file}\n")
        
        # Print tool names
        print("Tools:")
        for i, tool in enumerate(tools, 1):
            print(f"{i}. {tool['name']}")
            print(f"   {tool['description'][:100]}...")
            print()
        
        return tools
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nMake sure the MCP HTTP server is running:")
        print("  docker-compose -f ibm-content-services-mcp-server-main/docker-compose-http.yml up -d")
        return None

if __name__ == "__main__":
    get_property_extraction_tools()

# Made with Bob
