"""
MCP HTTP Server Wrapper
Exposes MCP servers via HTTP REST API endpoints
"""

import asyncio
import json
import logging
import os
from typing import Any, Dict, List, Optional
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI app
app = FastAPI(
    title="MCP HTTP Server",
    description="HTTP REST API wrapper for MCP servers",
    version="1.0.0"
)

# Store active MCP sessions
mcp_sessions: Dict[str, ClientSession] = {}


class ToolCallRequest(BaseModel):
    """Request model for tool execution"""
    tool_name: str
    arguments: Dict[str, Any] = {}


class ServerConfig(BaseModel):
    """MCP Server configuration"""
    name: str
    command: str
    args: List[str] = []
    env: Optional[Dict[str, str]] = None


@app.on_event("startup")
async def startup_event():
    """Initialize MCP server connections on startup"""
    logger.info("Starting MCP HTTP Server...")
    
    # Get environment variables to pass to MCP servers
    env_vars = {
        "SERVER_URL": os.getenv("SERVER_URL", ""),
        "OBJECT_STORE": os.getenv("OBJECT_STORE", ""),
        "USERNAME": os.getenv("USERNAME", ""),
        "PASSWORD": os.getenv("PASSWORD", ""),
        "SSL_ENABLED": os.getenv("SSL_ENABLED", "true"),
        "LOG_LEVEL": os.getenv("LOG_LEVEL", "INFO"),
        "TOKEN_REFRESH": os.getenv("TOKEN_REFRESH", "1800"),
        "RESOURCES_FOLDER": os.getenv("RESOURCES_FOLDER", ""),
        "RESOURCES_PREFIX_VALIDATION": os.getenv("RESOURCES_PREFIX_VALIDATION", "warn"),
    }
    
    # Remove empty values
    env_vars = {k: v for k, v in env_vars.items() if v}
    
    logger.info(f"Environment variables configured: {', '.join(env_vars.keys())}")
    
    # Define available MCP servers
    servers = [
        {
            "name": "core",
            "command": "core-cs-mcp-server",
            "args": [],
            "env": env_vars
        },
        {
            "name": "ai-insight",
            "command": "ai-document-insight-cs-mcp-server",
            "args": [],
            "env": {**env_vars, "RESOURCES_FOLDER": os.getenv("RESOURCES_FOLDER", "/resources/AIDocumentInsight")}
        },
        {
            "name": "legal-hold",
            "command": "legal-hold-cs-mcp-server",
            "args": [],
            "env": {**env_vars, "RESOURCES_FOLDER": os.getenv("RESOURCES_FOLDER", "/resources/LegalHold")}
        },
        {
            "name": "property-extraction",
            "command": "property-extraction-and-classification-cs-mcp-server",
            "args": [],
            "env": {**env_vars, "RESOURCES_FOLDER": os.getenv("RESOURCES_FOLDER", "/resources/PropertyExtraction")}
        },
        {
            "name": "vector-search",
            "command": "vector-search-cs-mcp-server",
            "args": [],
            "env": env_vars
        }
    ]
    
    # Initialize connections to each server
    for server in servers:
        try:
            logger.info(f"Connecting to {server['name']} server...")
            server_params = StdioServerParameters(
                command=server["command"],
                args=server.get("args", []),
                env=server.get("env")
            )
            
            # Create client session
            async with stdio_client(server_params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    mcp_sessions[server["name"]] = session
                    logger.info(f"Connected to {server['name']} server")
        except Exception as e:
            logger.error(f"Failed to connect to {server['name']}: {e}")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "MCP HTTP Server",
        "version": "1.0.0",
        "endpoints": {
            "servers": "/servers",
            "tools": "/servers/{server_name}/tools",
            "call_tool": "/servers/{server_name}/tools/{tool_name}",
            "resources": "/servers/{server_name}/resources"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "connected_servers": len(mcp_sessions),
        "servers": list(mcp_sessions.keys())
    }


@app.get("/servers")
async def list_servers():
    """List all available MCP servers"""
    return {
        "servers": [
            {
                "name": name,
                "status": "connected" if name in mcp_sessions else "disconnected"
            }
            for name in ["core", "ai-insight", "legal-hold", "property-extraction", "vector-search"]
        ]
    }


@app.get("/servers/{server_name}/tools")
async def list_tools(server_name: str):
    """List all tools available on a specific MCP server"""
    if server_name not in mcp_sessions:
        raise HTTPException(status_code=404, detail=f"Server '{server_name}' not found or not connected")
    
    try:
        session = mcp_sessions[server_name]
        tools_result = await session.list_tools()
        
        tools = []
        for tool in tools_result.tools:
            tools.append({
                "name": tool.name,
                "description": tool.description,
                "input_schema": tool.inputSchema
            })
        
        return {
            "server": server_name,
            "tool_count": len(tools),
            "tools": tools
        }
    except Exception as e:
        logger.error(f"Error listing tools for {server_name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/servers/{server_name}/tools/{tool_name}")
async def call_tool(server_name: str, tool_name: str, request: ToolCallRequest):
    """Execute a tool on a specific MCP server"""
    if server_name not in mcp_sessions:
        raise HTTPException(status_code=404, detail=f"Server '{server_name}' not found or not connected")
    
    try:
        session = mcp_sessions[server_name]
        result = await session.call_tool(tool_name, request.arguments)
        
        return {
            "server": server_name,
            "tool": tool_name,
            "result": result.content if hasattr(result, 'content') else result
        }
    except Exception as e:
        logger.error(f"Error calling tool {tool_name} on {server_name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/servers/{server_name}/resources")
async def list_resources(server_name: str):
    """List all resources available on a specific MCP server"""
    if server_name not in mcp_sessions:
        raise HTTPException(status_code=404, detail=f"Server '{server_name}' not found or not connected")
    
    try:
        session = mcp_sessions[server_name]
        resources_result = await session.list_resources()
        
        resources = []
        for resource in resources_result.resources:
            resources.append({
                "uri": resource.uri,
                "name": resource.name,
                "description": resource.description,
                "mime_type": resource.mimeType if hasattr(resource, 'mimeType') else None
            })
        
        return {
            "server": server_name,
            "resource_count": len(resources),
            "resources": resources
        }
    except Exception as e:
        logger.error(f"Error listing resources for {server_name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/servers/{server_name}/resources/{resource_uri:path}")
async def read_resource(server_name: str, resource_uri: str):
    """Read a specific resource from an MCP server"""
    if server_name not in mcp_sessions:
        raise HTTPException(status_code=404, detail=f"Server '{server_name}' not found or not connected")
    
    try:
        session = mcp_sessions[server_name]
        result = await session.read_resource(resource_uri)
        
        return {
            "server": server_name,
            "resource_uri": resource_uri,
            "content": result.contents if hasattr(result, 'contents') else result
        }
    except Exception as e:
        logger.error(f"Error reading resource {resource_uri} from {server_name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    # Run the server
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )

# Made with Bob
