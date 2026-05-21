"""
MCP HTTP Client Example
Demonstrates how to call MCP servers via HTTP endpoints
"""

import requests
import json
from typing import Dict, List, Any, Optional


class MCPHTTPClient:
    """Client for interacting with MCP servers via HTTP"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize MCP HTTP Client
        
        Args:
            base_url: Base URL of the MCP HTTP server
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
    
    def health_check(self) -> Dict[str, Any]:
        """Check if the MCP HTTP server is healthy"""
        response = self.session.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()
    
    def list_servers(self) -> List[Dict[str, str]]:
        """List all available MCP servers"""
        response = self.session.get(f"{self.base_url}/servers")
        response.raise_for_status()
        return response.json()["servers"]
    
    def list_tools(self, server_name: str) -> List[Dict[str, Any]]:
        """
        List all tools available on a specific server
        
        Args:
            server_name: Name of the MCP server (e.g., 'core', 'ai-insight')
        
        Returns:
            List of tools with their descriptions and schemas
        """
        response = self.session.get(f"{self.base_url}/servers/{server_name}/tools")
        response.raise_for_status()
        return response.json()["tools"]
    
    def call_tool(
        self,
        server_name: str,
        tool_name: str,
        arguments: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute a tool on a specific server
        
        Args:
            server_name: Name of the MCP server
            tool_name: Name of the tool to execute
            arguments: Tool arguments (optional)
        
        Returns:
            Tool execution result
        """
        if arguments is None:
            arguments = {}
        
        payload = {
            "tool_name": tool_name,
            "arguments": arguments
        }
        
        response = self.session.post(
            f"{self.base_url}/servers/{server_name}/tools/{tool_name}",
            json=payload
        )
        response.raise_for_status()
        return response.json()
    
    def list_resources(self, server_name: str) -> List[Dict[str, Any]]:
        """
        List all resources available on a specific server
        
        Args:
            server_name: Name of the MCP server
        
        Returns:
            List of resources
        """
        response = self.session.get(f"{self.base_url}/servers/{server_name}/resources")
        response.raise_for_status()
        return response.json()["resources"]
    
    def read_resource(self, server_name: str, resource_uri: str) -> Dict[str, Any]:
        """
        Read a specific resource from a server
        
        Args:
            server_name: Name of the MCP server
            resource_uri: URI of the resource to read
        
        Returns:
            Resource content
        """
        response = self.session.get(
            f"{self.base_url}/servers/{server_name}/resources/{resource_uri}"
        )
        response.raise_for_status()
        return response.json()


def print_section(title: str):
    """Print a formatted section header"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def main():
    """Main example demonstrating MCP HTTP client usage"""
    
    # Initialize client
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
            print(f"  - {server['name']}: {server['status']}")
        
        # 3. List Tools for Each Server
        print_section("3. Tools by Server")
        for server in servers:
            if server['status'] == 'connected':
                server_name = server['name']
                print(f"\n{server_name.upper()} Server Tools:")
                print("-" * 40)
                
                try:
                    tools = client.list_tools(server_name)
                    print(f"Total Tools: {len(tools)}\n")
                    
                    for i, tool in enumerate(tools, 1):
                        print(f"{i}. {tool['name']}")
                        print(f"   Description: {tool['description']}")
                        
                        # Print input schema if available
                        if 'input_schema' in tool and tool['input_schema']:
                            schema = tool['input_schema']
                            if 'properties' in schema:
                                print(f"   Parameters:")
                                for param_name, param_info in schema['properties'].items():
                                    param_type = param_info.get('type', 'unknown')
                                    param_desc = param_info.get('description', 'No description')
                                    required = param_name in schema.get('required', [])
                                    req_marker = " (required)" if required else " (optional)"
                                    print(f"     - {param_name} ({param_type}){req_marker}: {param_desc}")
                        print()
                
                except Exception as e:
                    print(f"Error listing tools for {server_name}: {e}\n")
        
        # 4. Example: Call a Tool
        print_section("4. Example Tool Call")
        print("Attempting to list object stores using Core server...")
        
        try:
            result = client.call_tool(
                server_name="core",
                tool_name="list_object_stores",
                arguments={}
            )
            print(f"Result: {json.dumps(result, indent=2)}")
        except Exception as e:
            print(f"Error calling tool: {e}")
        
        # 5. List Resources
        print_section("5. Available Resources")
        for server in servers:
            if server['status'] == 'connected':
                server_name = server['name']
                try:
                    resources = client.list_resources(server_name)
                    if resources:
                        print(f"\n{server_name.upper()} Server Resources:")
                        print("-" * 40)
                        for resource in resources:
                            print(f"  - {resource['name']}")
                            print(f"    URI: {resource['uri']}")
                            if resource.get('description'):
                                print(f"    Description: {resource['description']}")
                            print()
                except Exception as e:
                    print(f"Error listing resources for {server_name}: {e}")
        
        # 6. Summary
        print_section("Summary")
        print("✅ Successfully connected to MCP HTTP server")
        print(f"✅ Found {len([s for s in servers if s['status'] == 'connected'])} active servers")
        print("✅ Retrieved tools and resources from all servers")
        print("\nYou can now use these tools in your applications!")
        
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to MCP HTTP server")
        print("   Make sure the server is running on http://localhost:8000")
        print("   Start it with: python mcp_http_server.py")
    except Exception as e:
        print(f"❌ Error: {e}")


def example_search_documents():
    """Example: Search for documents"""
    client = MCPHTTPClient()
    
    print_section("Example: Search Documents")
    
    try:
        result = client.call_tool(
            server_name="core",
            tool_name="search_documents",
            arguments={
                "query": "contract",
                "max_results": 10
            }
        )
        print(f"Search Results: {json.dumps(result, indent=2)}")
    except Exception as e:
        print(f"Error: {e}")


def example_ai_document_summary():
    """Example: Get AI document summary"""
    client = MCPHTTPClient()
    
    print_section("Example: AI Document Summary")
    
    try:
        result = client.call_tool(
            server_name="ai-insight",
            tool_name="document_quick_summary",
            arguments={
                "document_ids": ["your-document-id-here"]
            }
        )
        print(f"Summary: {json.dumps(result, indent=2)}")
    except Exception as e:
        print(f"Error: {e}")


def example_create_legal_hold():
    """Example: Create a legal hold"""
    client = MCPHTTPClient()
    
    print_section("Example: Create Legal Hold")
    
    try:
        result = client.call_tool(
            server_name="legal-hold",
            tool_name="create_hold",
            arguments={
                "display_name": "Case-2024-001",
                "hold_class": "CmHold"
            }
        )
        print(f"Legal Hold Created: {json.dumps(result, indent=2)}")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║           MCP HTTP Client - Example Usage                   ║
║                                                              ║
║  This script demonstrates how to interact with MCP servers  ║
║  via HTTP REST API endpoints                                ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    main()
    
    # Uncomment to run additional examples:
    # example_search_documents()
    # example_ai_document_summary()
    # example_create_legal_hold()

# Made with Bob
