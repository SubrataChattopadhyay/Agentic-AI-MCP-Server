"""
MCP HTTP SSE Server
Stateless HTTP server that spawns MCP processes on-demand using Server-Sent Events (SSE)
"""

import asyncio
import json
import logging
import os
from typing import Any, Dict, List, Optional
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import uvicorn
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Server configurations
SERVER_CONFIGS = {
    "core": {
        "command": "core-cs-mcp-server",
        "description": "Core FileNet Content Services operations"
    },
    "ai-insight": {
        "command": "ai-document-insight-cs-mcp-server",
        "description": "AI Document Insight operations",
        "resources_folder": "/resources/AIDocumentInsight"
    },
    "legal-hold": {
        "command": "legal-hold-cs-mcp-server",
        "description": "Legal Hold operations",
        "resources_folder": "/resources/LegalHold"
    },
    "property-extraction": {
        "command": "property-extraction-and-classification-cs-mcp-server",
        "description": "Property Extraction and Classification operations",
        "resources_folder": "/resources/PropertyExtraction"
    },
    "vector-search": {
        "command": "vector-search-cs-mcp-server",
        "description": "Vector Search operations"
    }
}


def get_env_vars(server_name: str) -> Dict[str, str]:
    """Get environment variables for MCP server"""
    env_vars = {
        "SERVER_URL": os.getenv("SERVER_URL", ""),
        "OBJECT_STORE": os.getenv("OBJECT_STORE", ""),
        "USERNAME": os.getenv("USERNAME", ""),
        "PASSWORD": os.getenv("PASSWORD", ""),
        "SSL_ENABLED": os.getenv("SSL_ENABLED", "true"),
        "LOG_LEVEL": os.getenv("LOG_LEVEL", "INFO"),
        "TOKEN_REFRESH": os.getenv("TOKEN_REFRESH", "1800"),
        "RESOURCES_PREFIX_VALIDATION": os.getenv("RESOURCES_PREFIX_VALIDATION", "warn"),
    }
    
    # Add server-specific resources folder if configured
    if server_name in SERVER_CONFIGS and "resources_folder" in SERVER_CONFIGS[server_name]:
        env_vars["RESOURCES_FOLDER"] = SERVER_CONFIGS[server_name]["resources_folder"]
    
    # Remove empty values
    return {k: v for k, v in env_vars.items() if v}


@asynccontextmanager
async def get_mcp_session(server_name: str):
    """
    Context manager to spawn MCP server process on-demand and clean up after use.
    This ensures no persistent connections during startup.
    """
    if server_name not in SERVER_CONFIGS:
        raise ValueError(f"Unknown server: {server_name}")
    
    config = SERVER_CONFIGS[server_name]
    env_vars = get_env_vars(server_name)
    
    logger.info(f"Spawning {server_name} MCP server process...")
    
    server_params = StdioServerParameters(
        command=config["command"],
        args=[],
        env=env_vars
    )
    
    # Spawn process and create session
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            logger.info(f"{server_name} session initialized")
            yield session
    
    logger.info(f"{server_name} session closed")


# FastAPI app
app = FastAPI(
    title="MCP HTTP SSE Server",
    description="Stateless HTTP server for MCP with Server-Sent Events",
    version="2.0.0"
)


class ToolCallRequest(BaseModel):
    """Request model for tool execution"""
    arguments: Dict[str, Any] = {}


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "MCP HTTP SSE Server",
        "version": "2.0.0",
        "description": "Stateless on-demand MCP server",
        "endpoints": {
            "health": "/health",
            "servers": "/servers",
            "tools": "/servers/{server_name}/tools",
            "call_tool": "/servers/{server_name}/tools/{tool_name}",
            "resources": "/servers/{server_name}/resources",
            "sse_stream": "/sse/servers/{server_name}/tools/{tool_name}"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint - no persistent connections needed"""
    return {
        "status": "healthy",
        "mode": "stateless",
        "available_servers": list(SERVER_CONFIGS.keys())
    }


@app.get("/servers")
async def list_servers():
    """List all available MCP servers"""
    return {
        "servers": [
            {
                "name": name,
                "command": config["command"],
                "description": config["description"],
                "mode": "on-demand"
            }
            for name, config in SERVER_CONFIGS.items()
        ]
    }


@app.get("/servers/{server_name}/tools")
async def list_tools(server_name: str):
    """List all tools available on a specific MCP server (spawns process on-demand)"""
    try:
        async with get_mcp_session(server_name) as session:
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
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error listing tools for {server_name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/servers/{server_name}/tools/{tool_name}")
async def call_tool(server_name: str, tool_name: str, request: ToolCallRequest):
    """Execute a tool on a specific MCP server (spawns process on-demand)"""
    try:
        async with get_mcp_session(server_name) as session:
            result = await session.call_tool(tool_name, request.arguments)
            
            return {
                "server": server_name,
                "tool": tool_name,
                "result": result.content if hasattr(result, 'content') else result
            }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error calling tool {tool_name} on {server_name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/sse/servers/{server_name}/tools/{tool_name}")
async def stream_tool_call(server_name: str, tool_name: str, arguments: str = "{}"):
    """
    Execute a tool with Server-Sent Events streaming.
    This allows real-time progress updates for long-running operations.
    """
    async def event_generator():
        try:
            # Parse arguments
            args = json.loads(arguments)
            
            # Send start event
            yield f"event: start\ndata: {json.dumps({'server': server_name, 'tool': tool_name})}\n\n"
            
            # Spawn MCP server and execute tool
            async with get_mcp_session(server_name) as session:
                yield f"event: progress\ndata: {json.dumps({'status': 'executing'})}\n\n"
                
                result = await session.call_tool(tool_name, args)
                
                # Send result
                result_data = {
                    "server": server_name,
                    "tool": tool_name,
                    "result": result.content if hasattr(result, 'content') else result
                }
                yield f"event: result\ndata: {json.dumps(result_data)}\n\n"
                
            # Send completion event
            yield f"event: complete\ndata: {json.dumps({'status': 'success'})}\n\n"
            
        except Exception as e:
            error_data = {
                "error": str(e),
                "server": server_name,
                "tool": tool_name
            }
            yield f"event: error\ndata: {json.dumps(error_data)}\n\n"
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@app.get("/servers/{server_name}/resources")
async def list_resources(server_name: str):
    """List all resources available on a specific MCP server (spawns process on-demand)"""
    try:
        async with get_mcp_session(server_name) as session:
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
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error listing resources for {server_name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/servers/{server_name}/resources/{resource_uri:path}")
async def read_resource(server_name: str, resource_uri: str):
    """Read a specific resource from an MCP server (spawns process on-demand)"""
    try:
        async with get_mcp_session(server_name) as session:
            result = await session.read_resource(resource_uri)
            
            return {
                "server": server_name,
                "resource_uri": resource_uri,
                "content": result.contents if hasattr(result, 'contents') else result
            }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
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
