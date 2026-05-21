# Testing MCP Servers in Docker

Complete guide for testing your deployed MCP servers running in Docker containers.

## Table of Contents
1. [Quick Health Check](#quick-health-check)
2. [Testing with MCP Inspector](#testing-with-mcp-inspector)
3. [Testing with Claude Desktop](#testing-with-claude-desktop)
4. [Testing with Bob (Roo-Cline)](#testing-with-bob-roo-cline)
5. [Manual Testing via Docker](#manual-testing-via-docker)
6. [Automated Testing](#automated-testing)

---

## Quick Health Check

### Step 1: Verify Containers Are Running

```powershell
# Check all containers
docker-compose ps

# Expected output: All containers should show "Up" status
# NAME                                    STATUS
# core-cs-mcp-server                      Up
# ai-document-insight-cs-mcp-server       Up
# legal-hold-cs-mcp-server                Up
# property-extraction-cs-mcp-server       Up
# vector-search-cs-mcp-server             Up
```

### Step 2: Check Logs for Successful Connection

```powershell
# View logs for all servers
docker-compose logs

# Check specific server
docker-compose logs core-mcp-server

# Look for these success messages:
# ✅ "Successfully connected to FileNet"
# ✅ "Authenticated as: subrata_c@in.ibm.com"
# ✅ "Object Store: [your_object_store]"
# ✅ "Tools registered successfully"
```

### Step 3: Verify No Errors

```powershell
# Check for errors in logs
docker-compose logs | Select-String "ERROR"

# If no errors appear, servers are healthy
```

---

## Testing with MCP Inspector

MCP Inspector is the official tool for testing MCP servers.

### Install MCP Inspector

```powershell
# Install globally with npm
npm install -g @modelcontextprotocol/inspector

# Or use npx (no installation needed)
npx @modelcontextprotocol/inspector
```

### Test Core MCP Server

```powershell
# Get the container ID
docker ps -f name=core-cs-mcp-server --format "{{.ID}}"

# Connect MCP Inspector to the running container
# Note: MCP servers in Docker use stdio transport
docker exec -it core-cs-mcp-server npx @modelcontextprotocol/inspector
```

### What to Test in MCP Inspector

1. **List Available Tools**
   - Click "Tools" tab
   - Verify all expected tools are listed
   - Example tools: `create_document`, `search_documents`, `get_document_properties`

2. **Test a Tool**
   - Select a tool (e.g., `list_object_stores`)
   - Click "Execute"
   - Verify response is successful

3. **List Resources**
   - Click "Resources" tab
   - Verify resources are available
   - Example: `filenet://documents/`

4. **Test Resource Access**
   - Select a resource
   - Click "Read"
   - Verify content is returned

---

## Testing with Claude Desktop

### Step 1: Configure Claude Desktop

Edit Claude Desktop config file:

**Windows:**
```
%APPDATA%\Claude\claude_desktop_config.json
```

**Mac:**
```
~/Library/Application Support/Claude/claude_desktop_config.json
```

### Step 2: Add Docker MCP Server Configuration

```json
{
  "mcpServers": {
    "filenet-core": {
      "command": "docker",
      "args": [
        "exec",
        "-i",
        "core-cs-mcp-server",
        "core-cs-mcp-server"
      ]
    },
    "filenet-ai": {
      "command": "docker",
      "args": [
        "exec",
        "-i",
        "ai-document-insight-cs-mcp-server",
        "ai-document-insight-cs-mcp-server"
      ]
    },
    "filenet-legal-hold": {
      "command": "docker",
      "args": [
        "exec",
        "-i",
        "legal-hold-cs-mcp-server",
        "legal-hold-cs-mcp-server"
      ]
    }
  }
}
```

### Step 3: Restart Claude Desktop

1. Close Claude Desktop completely
2. Reopen Claude Desktop
3. Look for MCP icon in the bottom-right corner
4. Click to see connected servers

### Step 4: Test in Claude

Ask Claude to use the MCP tools:

```
Can you list all object stores in FileNet?

Can you search for documents with "contract" in the title?

Can you get the properties of document ID: {document-id}?
```

---

## Testing with Bob (Roo-Cline)

### Step 1: Configure Bob MCP Settings

Edit Bob's MCP configuration:

**File location:**
```
.bob/mcp.json
```

### Step 2: Add Docker Server Configuration

```json
{
  "mcpServers": {
    "filenet-core": {
      "command": "docker",
      "args": [
        "exec",
        "-i",
        "core-cs-mcp-server",
        "core-cs-mcp-server"
      ],
      "disabled": false
    },
    "filenet-ai-insight": {
      "command": "docker",
      "args": [
        "exec",
        "-i",
        "ai-document-insight-cs-mcp-server",
        "ai-document-insight-cs-mcp-server"
      ],
      "disabled": false
    }
  }
}
```

### Step 3: Restart VS Code

1. Close VS Code
2. Reopen VS Code
3. Bob should automatically connect to the MCP servers

### Step 4: Test with Bob

Ask Bob to use the tools:

```
@bob Can you list all documents in the FileNet repository?

@bob Search for documents related to "invoice"

@bob What are the properties of this document?
```

---

## Manual Testing via Docker

### Test 1: List Available Tools

```powershell
# Execute a command inside the container to list tools
docker exec core-cs-mcp-server python -c "
from cs_mcp_server.mcp_server_main import main
import sys
sys.argv = ['core-cs-mcp-server', '--list-tools']
main()
"
```

### Test 2: Test Document Search

```powershell
# Create a test script
$testScript = @"
import asyncio
from cs_mcp_server.client.graphql_client import GraphQLClient
import os

async def test_connection():
    client = GraphQLClient(
        server_url=os.getenv('SERVER_URL'),
        username=os.getenv('USERNAME'),
        password=os.getenv('PASSWORD'),
        object_store=os.getenv('OBJECT_STORE')
    )
    
    # Test query
    query = '''
    query {
        objectStores {
            id
            displayName
        }
    }
    '''
    
    result = await client.execute_async(query)
    print('Connection successful!')
    print(f'Result: {result}')

asyncio.run(test_connection())
"@

# Save to file
$testScript | Out-File -FilePath test_connection.py -Encoding UTF8

# Copy to container and run
docker cp test_connection.py core-cs-mcp-server:/tmp/
docker exec core-cs-mcp-server python /tmp/test_connection.py
```

### Test 3: Verify Tool Registration

```powershell
# Check if tools are registered
docker exec core-cs-mcp-server python -c "
from mcp.server import Server
from cs_mcp_server.mcp_server_main import _initialize_mcp_server

mcp, _, _ = _initialize_mcp_server('core')
print(f'Registered tools: {len(mcp._tool_manager._tools)}')
for tool_name in mcp._tool_manager._tools.keys():
    print(f'  - {tool_name}')
"
```

---

## Automated Testing

### Create Test Script

Create `test_mcp_servers.ps1`:

```powershell
# Test MCP Servers Script

Write-Host "Testing MCP Servers in Docker..." -ForegroundColor Cyan
Write-Host ""

# Test 1: Check containers are running
Write-Host "Test 1: Checking container status..." -ForegroundColor Yellow
$containers = docker-compose ps --format json | ConvertFrom-Json
$runningCount = ($containers | Where-Object { $_.State -eq "running" }).Count
Write-Host "  Running containers: $runningCount/5" -ForegroundColor Green

# Test 2: Check for errors in logs
Write-Host ""
Write-Host "Test 2: Checking for errors in logs..." -ForegroundColor Yellow
$errors = docker-compose logs --tail=100 | Select-String "ERROR"
if ($errors.Count -eq 0) {
    Write-Host "  No errors found" -ForegroundColor Green
} else {
    Write-Host "  Found $($errors.Count) errors" -ForegroundColor Red
    $errors | ForEach-Object { Write-Host "    $_" -ForegroundColor Red }
}

# Test 3: Check connection success
Write-Host ""
Write-Host "Test 3: Checking connection status..." -ForegroundColor Yellow
$connected = docker-compose logs | Select-String "Successfully connected"
if ($connected.Count -gt 0) {
    Write-Host "  Connection successful" -ForegroundColor Green
} else {
    Write-Host "  Connection failed" -ForegroundColor Red
}

# Test 4: Check authentication
Write-Host ""
Write-Host "Test 4: Checking authentication..." -ForegroundColor Yellow
$authenticated = docker-compose logs | Select-String "Authenticated as"
if ($authenticated.Count -gt 0) {
    Write-Host "  Authentication successful" -ForegroundColor Green
    $authenticated | ForEach-Object { Write-Host "    $_" -ForegroundColor Gray }
} else {
    Write-Host "  Authentication failed" -ForegroundColor Red
}

# Test 5: Check tool registration
Write-Host ""
Write-Host "Test 5: Checking tool registration..." -ForegroundColor Yellow
$toolsRegistered = docker-compose logs | Select-String "Tools registered"
if ($toolsRegistered.Count -gt 0) {
    Write-Host "  Tools registered successfully" -ForegroundColor Green
} else {
    Write-Host "  Tool registration failed" -ForegroundColor Red
}

# Summary
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Test Summary" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Containers Running: $runningCount/5"
Write-Host "Errors Found: $($errors.Count)"
Write-Host "Connection: $(if ($connected.Count -gt 0) { 'Success' } else { 'Failed' })"
Write-Host "Authentication: $(if ($authenticated.Count -gt 0) { 'Success' } else { 'Failed' })"
Write-Host "Tools Registered: $(if ($toolsRegistered.Count -gt 0) { 'Success' } else { 'Failed' })"
Write-Host ""
```

### Run Automated Tests

```powershell
# Make script executable and run
.\test_mcp_servers.ps1
```

---

## Testing Individual Servers

### Core MCP Server

```powershell
# Test Core Server tools
docker exec core-cs-mcp-server python -c "
from cs_mcp_server.tools.documents import *
from cs_mcp_server.tools.folders import *
from cs_mcp_server.tools.search import *
print('Core server tools loaded successfully')
"
```

### AI Document Insight Server

```powershell
# Test AI Server tools
docker exec ai-document-insight-cs-mcp-server python -c "
from cs_mcp_server.tools.vector_search import *
print('AI Document Insight tools loaded successfully')
"
```

### Legal Hold Server

```powershell
# Test Legal Hold Server tools
docker exec legal-hold-cs-mcp-server python -c "
from cs_mcp_server.tools.legal_hold import *
print('Legal Hold tools loaded successfully')
"
```

### Property Extraction Server

```powershell
# Test Property Extraction Server tools
docker exec property-extraction-cs-mcp-server python -c "
from cs_mcp_server.tools.property_extraction import *
from cs_mcp_server.tools.classification import *
print('Property Extraction tools loaded successfully')
"
```

### Vector Search Server

```powershell
# Test Vector Search Server tools
docker exec vector-search-cs-mcp-server python -c "
from cs_mcp_server.tools.vector_search import *
print('Vector Search tools loaded successfully')
"
```

---

## Common Test Scenarios

### Scenario 1: Test Document Creation

```powershell
# Using MCP Inspector or Claude/Bob
# Ask: "Create a new document in FileNet with title 'Test Document'"
```

### Scenario 2: Test Document Search

```powershell
# Ask: "Search for all documents with 'contract' in the title"
```

### Scenario 3: Test AI Document Insight

```powershell
# Ask: "Summarize the document with ID: {document-id}"
# Ask: "What are the key topics in this document?"
```

### Scenario 4: Test Legal Hold

```powershell
# Ask: "Create a legal hold named 'Case-2024-001'"
# Ask: "Add document {document-id} to the legal hold"
```

### Scenario 5: Test Property Extraction

```powershell
# Ask: "Extract properties from document {document-id}"
# Ask: "Classify this document based on its content"
```

---

## Troubleshooting Test Failures

### Issue: Tools Not Available

```powershell
# Check if tools are registered
docker exec core-cs-mcp-server python -c "
from cs_mcp_server.mcp_server_main import _initialize_mcp_server
mcp, _, _ = _initialize_mcp_server('core')
print(list(mcp._tool_manager._tools.keys()))
"
```

### Issue: Connection Timeout

```powershell
# Check network connectivity from container
docker exec core-cs-mcp-server curl -k $env:SERVER_URL
```

### Issue: Authentication Failed

```powershell
# Verify environment variables
docker exec core-cs-mcp-server env | Select-String "USERNAME|PASSWORD|SERVER_URL"
```

---

## Performance Testing

### Test Response Time

```powershell
# Measure tool execution time
Measure-Command {
    docker exec core-cs-mcp-server python -c "
import asyncio
from cs_mcp_server.client.graphql_client import GraphQLClient
import os

async def test():
    client = GraphQLClient(
        server_url=os.getenv('SERVER_URL'),
        username=os.getenv('USERNAME'),
        password=os.getenv('PASSWORD'),
        object_store=os.getenv('OBJECT_STORE')
    )
    query = 'query { objectStores { id } }'
    await client.execute_async(query)

asyncio.run(test())
"
}
```

### Monitor Resource Usage

```powershell
# Monitor CPU and memory usage
docker stats --no-stream

# Monitor specific container
docker stats core-cs-mcp-server --no-stream
```

---

## Next Steps

After successful testing:

1. **Integrate with AI Assistants** - Configure Claude Desktop or Bob
2. **Create Custom Workflows** - Build automation using MCP tools
3. **Monitor Production** - Set up logging and monitoring
4. **Scale if Needed** - Add more container instances
5. **Document Use Cases** - Create documentation for your team

---

## Related Documentation

- **[DOCKER_DESKTOP_GUIDE.md](DOCKER_DESKTOP_GUIDE.md)** - Deployment guide
- **[CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md)** - Configuration reference
- **[REDEPLOY_INSTRUCTIONS.md](REDEPLOY_INSTRUCTIONS.md)** - Redeployment guide
- **[README.md](README.md)** - Project overview

---

Made with Bob