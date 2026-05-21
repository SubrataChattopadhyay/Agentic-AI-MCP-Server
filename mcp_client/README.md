# MCP Client

Standalone Python client for interacting with MCP servers via HTTP REST API.

## 📋 Overview

This is a separate client project that connects to the MCP HTTP server running in Docker and allows you to:
- List all available MCP servers
- List all tools from each server
- Execute tools with parameters
- Access resources

## 🚀 Quick Start

### Step 1: Set Up Python Environment

```powershell
# Navigate to client directory
cd mcp_client

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Ensure MCP HTTP Server is Running

The client connects to the MCP HTTP server running in Docker. Make sure it's running:

```powershell
# Navigate to server directory
cd ..\ibm-content-services-mcp-server-main

# Start HTTP server
docker-compose -f docker-compose-http.yml up -d

# Verify it's running
curl http://localhost:8000/health
```

### Step 3: Run the Client

```powershell
# Navigate back to client directory
cd ..\mcp_client

# List all tools from all servers
python list_all_tools.py
```

## 📁 Project Structure

```
mcp_client/
├── __init__.py              # Package initialization
├── mcp_client.py            # Main client library
├── list_all_tools.py        # Example: List all tools
├── requirements.txt         # Python dependencies
├── README.md               # This file
└── venv/                   # Virtual environment (created by you)
```

## 📚 Usage Examples

### Example 1: List All Tools

```python
from mcp_client import MCPHTTPClient

# Initialize client
client = MCPHTTPClient(base_url="http://localhost:8000")

# Get all servers
servers = client.list_servers()

# List tools for each server
for server in servers:
    if server['status'] == 'connected':
        tools = client.list_tools(server['name'])
        print(f"\n{server['name']} has {len(tools)} tools:")
        for tool in tools:
            print(f"  - {tool['name']}: {tool['description']}")
```

### Example 2: Execute a Tool

```python
from mcp_client import MCPHTTPClient

client = MCPHTTPClient()

# List object stores
result = client.call_tool(
    server_name="core",
    tool_name="list_object_stores",
    arguments={}
)
print(result)
```

### Example 3: Search Documents

```python
from mcp_client import MCPHTTPClient

client = MCPHTTPClient()

# Search for documents
result = client.call_tool(
    server_name="core",
    tool_name="search_documents",
    arguments={
        "query": "contract",
        "max_results": 10
    }
)
print(result)
```

### Example 4: AI Document Summary

```python
from mcp_client import MCPHTTPClient

client = MCPHTTPClient()

# Get AI summary of a document
result = client.call_tool(
    server_name="ai-insight",
    tool_name="document_quick_summary",
    arguments={
        "document_ids": ["your-document-id"]
    }
)
print(result)
```

## 🔧 API Reference

### MCPHTTPClient

Main client class for interacting with MCP servers.

#### Methods

**`__init__(base_url: str = "http://localhost:8000")`**
- Initialize the client
- Parameters:
  - `base_url`: URL of the MCP HTTP server

**`health_check() -> Dict`**
- Check if the server is healthy
- Returns: Health status and connected servers

**`list_servers() -> List[Dict]`**
- List all available MCP servers
- Returns: List of servers with their status

**`list_tools(server_name: str) -> List[Dict]`**
- List all tools for a specific server
- Parameters:
  - `server_name`: Name of the server (e.g., "core", "ai-insight")
- Returns: List of tools with descriptions and schemas

**`call_tool(server_name: str, tool_name: str, arguments: Dict = None) -> Dict`**
- Execute a tool on a server
- Parameters:
  - `server_name`: Name of the server
  - `tool_name`: Name of the tool
  - `arguments`: Tool parameters (optional)
- Returns: Tool execution result

**`list_resources(server_name: str) -> List[Dict]`**
- List all resources for a server
- Parameters:
  - `server_name`: Name of the server
- Returns: List of resources

**`read_resource(server_name: str, resource_uri: str) -> Dict`**
- Read a specific resource
- Parameters:
  - `server_name`: Name of the server
  - `resource_uri`: URI of the resource
- Returns: Resource content

## 🌐 Available Servers

The client can connect to these MCP servers:

1. **core** - Core document management
   - Document operations
   - Folder management
   - Search functionality

2. **ai-insight** - AI-powered document analysis
   - Document summarization
   - Smart search
   - Document comparison
   - Q&A on documents

3. **legal-hold** - Legal compliance management
   - Create and manage holds
   - Add objects to holds
   - List held objects

4. **property-extraction** - Document property extraction
   - Extract properties from documents
   - Document classification

5. **vector-search** - Semantic search
   - Vector-based document search
   - Similarity search

## 🔍 Troubleshooting

### Error: Connection Refused

```
Error: Could not connect to MCP HTTP server
```

**Solution:**
1. Make sure the HTTP server is running:
   ```powershell
   cd ..\ibm-content-services-mcp-server-main
   docker-compose -f docker-compose-http.yml ps
   ```

2. Check if port 8000 is accessible:
   ```powershell
   curl http://localhost:8000/health
   ```

3. View server logs:
   ```powershell
   docker logs mcp-http-server
   ```

### Error: Module Not Found

```
ModuleNotFoundError: No module named 'requests'
```

**Solution:**
1. Activate virtual environment:
   ```powershell
   .\venv\Scripts\activate
   ```

2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

### Error: Server Not Connected

```
Error listing tools for core: Server 'core' not found or not connected
```

**Solution:**
1. Check server status:
   ```powershell
   cd ..\ibm-content-services-mcp-server-main
   docker-compose -f docker-compose-http.yml ps
   ```

2. Restart servers:
   ```powershell
   docker-compose -f docker-compose-http.yml restart
   ```

## 📝 Creating Custom Scripts

You can create your own scripts using the client library:

```python
# my_custom_script.py
from mcp_client import MCPHTTPClient

def main():
    client = MCPHTTPClient()
    
    # Your custom logic here
    health = client.health_check()
    print(f"Server status: {health['status']}")
    
    # List tools
    tools = client.list_tools("core")
    print(f"Found {len(tools)} tools")

if __name__ == "__main__":
    main()
```

Run it:
```powershell
python my_custom_script.py
```

## 🔐 Configuration

### Change Server URL

If the MCP HTTP server is running on a different host or port:

```python
# Connect to remote server
client = MCPHTTPClient(base_url="http://192.168.1.100:8000")

# Or use environment variable
import os
server_url = os.getenv("MCP_SERVER_URL", "http://localhost:8000")
client = MCPHTTPClient(base_url=server_url)
```

### Add Authentication (if enabled on server)

```python
import requests

class AuthenticatedMCPClient(MCPHTTPClient):
    def __init__(self, base_url, api_key):
        super().__init__(base_url)
        self.session.headers.update({"X-API-Key": api_key})

# Use authenticated client
client = AuthenticatedMCPClient(
    base_url="http://localhost:8000",
    api_key="your-api-key"
)
```

## 📦 Dependencies

- **requests** (>=2.31.0) - HTTP client library

## 🤝 Contributing

This is a standalone client that can be used independently of the server project. Feel free to:
- Add new example scripts
- Extend the client library
- Create custom integrations

## 📄 License

Same as the main MCP server project.

## 🔗 Related Documentation

- **Server Documentation**: `../ibm-content-services-mcp-server-main/HTTP_ENDPOINT_GUIDE.md`
- **Docker Deployment**: `../ibm-content-services-mcp-server-main/DOCKER_DESKTOP_GUIDE.md`
- **Configuration**: `../ibm-content-services-mcp-server-main/CONFIGURATION_GUIDE.md`

---

Made with Bob