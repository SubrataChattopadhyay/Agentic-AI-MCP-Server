# MCP HTTP Endpoint Guide

Complete guide for exposing MCP servers as HTTP REST API endpoints and calling them from Python code.

## 📋 Overview

This guide shows you how to:
1. Expose Docker-deployed MCP servers as HTTP REST API endpoints
2. Call these endpoints from Python code
3. List and execute tools from any programming language

## 🏗️ Architecture

```
┌─────────────────┐
│  Python Client  │
│  (Your Code)    │
└────────┬────────┘
         │ HTTP REST API
         ↓
┌─────────────────┐
│ MCP HTTP Server │ (Port 8000)
│  (FastAPI)      │
└────────┬────────┘
         │ stdio
         ↓
┌─────────────────────────────────────┐
│  MCP Servers (Docker Containers)    │
│  - Core                             │
│  - AI Document Insight              │
│  - Legal Hold                       │
│  - Property Extraction              │
│  - Vector Search                    │
└─────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Step 1: Install Required Dependencies

```powershell
# Install Python dependencies
pip install fastapi uvicorn requests mcp
```

### Step 2: Deploy with HTTP Endpoint

```powershell
cd ibm-content-services-mcp-server-main

# Stop existing containers
docker-compose down

# Start with HTTP endpoint exposed
docker-compose -f docker-compose-http.yml up -d
```

### Step 3: Verify HTTP Server is Running

```powershell
# Check if HTTP server is accessible
curl http://localhost:8000/health

# Or in PowerShell
Invoke-WebRequest -Uri http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "connected_servers": 5,
  "servers": ["core", "ai-insight", "legal-hold", "property-extraction", "vector-search"]
}
```

### Step 4: Run the Python Client Example

```powershell
# Run the example client
python mcp_client_example.py
```

---

## 📡 HTTP API Endpoints

### Base URL
```
http://localhost:8000
```

### Available Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API information |
| GET | `/health` | Health check |
| GET | `/servers` | List all MCP servers |
| GET | `/servers/{server_name}/tools` | List tools for a server |
| POST | `/servers/{server_name}/tools/{tool_name}` | Execute a tool |
| GET | `/servers/{server_name}/resources` | List resources |
| GET | `/servers/{server_name}/resources/{uri}` | Read a resource |

---

## 🔧 Using the Python Client

### Basic Usage

```python
from mcp_client_example import MCPHTTPClient

# Initialize client
client = MCPHTTPClient(base_url="http://localhost:8000")

# Check health
health = client.health_check()
print(health)

# List all servers
servers = client.list_servers()
print(servers)

# List tools for Core server
tools = client.list_tools("core")
for tool in tools:
    print(f"Tool: {tool['name']}")
    print(f"Description: {tool['description']}")
```

### List All Tools from All Servers

```python
from mcp_client_example import MCPHTTPClient

client = MCPHTTPClient()

# Get all servers
servers = client.list_servers()

# List tools for each server
for server in servers:
    if server['status'] == 'connected':
        server_name = server['name']
        print(f"\n{server_name.upper()} Server Tools:")
        print("=" * 50)
        
        tools = client.list_tools(server_name)
        for i, tool in enumerate(tools, 1):
            print(f"{i}. {tool['name']}")
            print(f"   {tool['description']}")
```

### Execute a Tool

```python
from mcp_client_example import MCPHTTPClient

client = MCPHTTPClient()

# Example 1: List object stores
result = client.call_tool(
    server_name="core",
    tool_name="list_object_stores",
    arguments={}
)
print(result)

# Example 2: Search documents
result = client.call_tool(
    server_name="core",
    tool_name="search_documents",
    arguments={
        "query": "contract",
        "max_results": 10
    }
)
print(result)

# Example 3: AI document summary
result = client.call_tool(
    server_name="ai-insight",
    tool_name="document_quick_summary",
    arguments={
        "document_ids": ["your-document-id"]
    }
)
print(result)
```

---

## 🌐 Using with cURL

### List All Servers

```bash
curl http://localhost:8000/servers
```

### List Tools for Core Server

```bash
curl http://localhost:8000/servers/core/tools
```

### Execute a Tool

```bash
curl -X POST http://localhost:8000/servers/core/tools/list_object_stores \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "list_object_stores",
    "arguments": {}
  }'
```

### PowerShell Examples

```powershell
# List servers
Invoke-RestMethod -Uri http://localhost:8000/servers

# List tools
Invoke-RestMethod -Uri http://localhost:8000/servers/core/tools

# Execute tool
$body = @{
    tool_name = "list_object_stores"
    arguments = @{}
} | ConvertTo-Json

Invoke-RestMethod -Uri http://localhost:8000/servers/core/tools/list_object_stores `
    -Method Post `
    -Body $body `
    -ContentType "application/json"
```

---

## 📝 Complete Python Example

Create a file `list_all_tools.py`:

```python
"""
List all tools from all MCP servers
"""

import requests
import json


def list_all_tools():
    """List all tools from all MCP servers"""
    base_url = "http://localhost:8000"
    
    try:
        # Get all servers
        response = requests.get(f"{base_url}/servers")
        response.raise_for_status()
        servers = response.json()["servers"]
        
        print("=" * 70)
        print("MCP SERVERS AND TOOLS")
        print("=" * 70)
        
        total_tools = 0
        
        # Iterate through each server
        for server in servers:
            if server['status'] == 'connected':
                server_name = server['name']
                
                # Get tools for this server
                response = requests.get(f"{base_url}/servers/{server_name}/tools")
                response.raise_for_status()
                data = response.json()
                
                tools = data['tools']
                tool_count = len(tools)
                total_tools += tool_count
                
                print(f"\n{'─' * 70}")
                print(f"SERVER: {server_name.upper()}")
                print(f"Total Tools: {tool_count}")
                print(f"{'─' * 70}\n")
                
                # List each tool
                for i, tool in enumerate(tools, 1):
                    print(f"{i}. {tool['name']}")
                    print(f"   Description: {tool['description']}")
                    
                    # Show parameters if available
                    if 'input_schema' in tool and tool['input_schema']:
                        schema = tool['input_schema']
                        if 'properties' in schema and schema['properties']:
                            print(f"   Parameters:")
                            for param_name, param_info in schema['properties'].items():
                                param_type = param_info.get('type', 'unknown')
                                required = param_name in schema.get('required', [])
                                req_marker = " (required)" if required else " (optional)"
                                print(f"     - {param_name} ({param_type}){req_marker}")
                    print()
        
        print("=" * 70)
        print(f"SUMMARY: {total_tools} total tools across {len([s for s in servers if s['status'] == 'connected'])} servers")
        print("=" * 70)
        
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to MCP HTTP server")
        print("   Make sure the server is running:")
        print("   docker-compose -f docker-compose-http.yml up -d")
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    list_all_tools()
```

Run it:
```powershell
python list_all_tools.py
```

---

## 🔄 Deployment Commands

### Start HTTP Endpoint Server

```powershell
# Start all servers with HTTP endpoint
docker-compose -f docker-compose-http.yml up -d

# View logs
docker-compose -f docker-compose-http.yml logs -f

# View HTTP server logs only
docker-compose -f docker-compose-http.yml logs -f mcp-http-server
```

### Stop HTTP Endpoint Server

```powershell
# Stop all containers
docker-compose -f docker-compose-http.yml down

# Stop and remove volumes
docker-compose -f docker-compose-http.yml down -v
```

### Restart HTTP Endpoint Server

```powershell
# Restart all
docker-compose -f docker-compose-http.yml restart

# Restart HTTP server only
docker-compose -f docker-compose-http.yml restart mcp-http-server
```

---

## 🧪 Testing the HTTP Endpoint

### Test 1: Health Check

```powershell
curl http://localhost:8000/health
```

Expected output:
```json
{
  "status": "healthy",
  "connected_servers": 5,
  "servers": ["core", "ai-insight", "legal-hold", "property-extraction", "vector-search"]
}
```

### Test 2: List Servers

```powershell
curl http://localhost:8000/servers
```

### Test 3: List Tools

```powershell
curl http://localhost:8000/servers/core/tools
```

### Test 4: Execute Tool

```powershell
curl -X POST http://localhost:8000/servers/core/tools/list_object_stores `
  -H "Content-Type: application/json" `
  -d '{"tool_name":"list_object_stores","arguments":{}}'
```

---

## 🔐 Security Considerations

### Production Deployment

For production, add authentication:

1. **Add API Key Authentication**

```python
# In mcp_http_server.py
from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader

API_KEY = "your-secret-api-key"
api_key_header = APIKeyHeader(name="X-API-Key")

async def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return api_key

# Add to endpoints
@app.get("/servers", dependencies=[Depends(verify_api_key)])
async def list_servers():
    ...
```

2. **Use HTTPS**

```yaml
# In docker-compose-http.yml
services:
  mcp-http-server:
    ports:
      - "443:8000"
    environment:
      - SSL_CERT_FILE=/certs/cert.pem
      - SSL_KEY_FILE=/certs/key.pem
```

3. **Limit Access**

```yaml
# Only expose to localhost
ports:
  - "127.0.0.1:8000:8000"
```

---

## 🐛 Troubleshooting

### Issue: Cannot Connect to HTTP Server

```powershell
# Check if container is running
docker ps -f name=mcp-http-server

# Check logs
docker logs mcp-http-server

# Verify port is exposed
netstat -ano | findstr :8000
```

### Issue: Tools Not Available

```powershell
# Check if MCP servers are connected
curl http://localhost:8000/health

# Check individual server logs
docker logs core-cs-mcp-server
```

### Issue: Tool Execution Fails

```powershell
# Check server logs for errors
docker-compose -f docker-compose-http.yml logs

# Verify FileNet connection
docker logs core-cs-mcp-server | Select-String "connection"
```

---

## 📊 Monitoring

### View Real-time Logs

```powershell
# All services
docker-compose -f docker-compose-http.yml logs -f

# HTTP server only
docker logs -f mcp-http-server

# Specific MCP server
docker logs -f core-cs-mcp-server
```

### Check Resource Usage

```powershell
# All containers
docker stats

# Specific container
docker stats mcp-http-server
```

### Health Monitoring Script

Create `monitor_http_server.ps1`:

```powershell
while ($true) {
    $response = Invoke-RestMethod -Uri http://localhost:8000/health -ErrorAction SilentlyContinue
    if ($response) {
        Write-Host "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') - Status: $($response.status) - Servers: $($response.connected_servers)" -ForegroundColor Green
    } else {
        Write-Host "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') - HTTP Server not responding" -ForegroundColor Red
    }
    Start-Sleep -Seconds 30
}
```

---

## 🌍 Accessing from Other Machines

### Expose to Network

Edit `docker-compose-http.yml`:

```yaml
services:
  mcp-http-server:
    ports:
      - "0.0.0.0:8000:8000"  # Expose to all interfaces
```

### Update Client Code

```python
# Connect from another machine
client = MCPHTTPClient(base_url="http://your-server-ip:8000")
```

### Firewall Configuration

```powershell
# Windows: Allow port 8000
New-NetFirewallRule -DisplayName "MCP HTTP Server" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow
```

---

## 📚 Related Documentation

- **[TESTING_MCP_SERVERS.md](TESTING_MCP_SERVERS.md)** - Testing deployed servers
- **[DOCKER_DESKTOP_GUIDE.md](DOCKER_DESKTOP_GUIDE.md)** - Docker deployment
- **[CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md)** - Configuration reference
- **[README.md](README.md)** - Project overview

---

## 🎯 Next Steps

1. **Deploy HTTP endpoint**: `docker-compose -f docker-compose-http.yml up -d`
2. **Test with Python client**: `python mcp_client_example.py`
3. **Create custom integrations** using the HTTP API
4. **Monitor and scale** as needed

---

Made with Bob