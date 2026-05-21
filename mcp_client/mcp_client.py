"""
MCP HTTP Client
Client library for interacting with MCP servers via HTTP REST API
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

# Made with Bob
