# Terminal Commands Reference for MCP Servers

## Docker Container Management

### Check Container Status
```powershell
# List all running containers
docker ps

# List all containers (including stopped)
docker ps -a

# Formatted view with names and status
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
```

### View Container Logs
```powershell
# View last 20 lines of logs
docker logs --tail 20 <container-name>

# View last 50 lines
docker logs --tail 50 <container-name>

# Follow logs in real-time
docker logs -f <container-name>

# View logs with timestamps
docker logs -t <container-name>
```

**Container Names:**
- `core-cs-mcp-server`
- `ai-document-insight-cs-mcp-server`
- `legal-hold-cs-mcp-server`
- `property-extraction-cs-mcp-server`
- `vector-search-cs-mcp-server`

**Examples:**
```powershell
docker logs --tail 30 core-cs-mcp-server
docker logs -f vector-search-cs-mcp-server
```

### Start/Stop Containers
```powershell
# Start all containers
docker-compose -f ibm-content-services-mcp-server-main/docker-compose.yml up -d

# Stop all containers
docker-compose -f ibm-content-services-mcp-server-main/docker-compose.yml down

# Restart a specific container
docker restart <container-name>

# Stop a specific container
docker stop <container-name>

# Start a specific container
docker start <container-name>
```

### Rebuild Containers
```powershell
# Rebuild all containers (after code changes)
docker-compose -f ibm-content-services-mcp-server-main/docker-compose.yml down
docker-compose -f ibm-content-services-mcp-server-main/docker-compose.yml up -d --build

# Rebuild without cache
docker-compose -f ibm-content-services-mcp-server-main/docker-compose.yml build --no-cache
docker-compose -f ibm-content-services-mcp-server-main/docker-compose.yml up -d
```

### Container Health Checks
```powershell
# Check container health status
docker inspect --format='{{.State.Health.Status}}' <container-name>

# View detailed health check logs
docker inspect <container-name> | findstr Health
```

## MCP Server Testing

### Run Connection Test
```powershell
# Run the automated test script
mcp_client\test_docker.bat

# Or run Python script directly (if venv is activated)
python mcp_client/connect_docker_servers.py
```

### Check Test Results
```powershell
# View test results
type mcp_client\docker_connection_test.json

# Or in PowerShell
Get-Content mcp_client\docker_connection_test.json | ConvertFrom-Json
```

## Interactive Container Access

### Execute Commands in Container
```powershell
# Open bash shell in container
docker exec -it <container-name> /bin/bash

# Run a specific command
docker exec <container-name> <command>

# Examples:
docker exec core-cs-mcp-server ls -la /app
docker exec core-cs-mcp-server cat /app/.env
```

### Test MCP Server Directly
```powershell
# Test server connection (stdio mode)
docker exec -i core-cs-mcp-server core-cs-mcp-server

# This will start the MCP server in stdio mode
# Press Ctrl+C to exit
```

## Troubleshooting Commands

### Check Docker Status
```powershell
# Check if Docker is running
docker info

# Check Docker version
docker --version
docker-compose --version
```

### View Container Resource Usage
```powershell
# Real-time resource usage
docker stats

# One-time snapshot
docker stats --no-stream
```

### Clean Up Docker Resources
```powershell
# Remove stopped containers
docker container prune

# Remove unused images
docker image prune

# Remove all unused resources (careful!)
docker system prune

# Remove everything including volumes (VERY careful!)
docker system prune -a --volumes
```

### Network Inspection
```powershell
# List Docker networks
docker network ls

# Inspect MCP network
docker network inspect ibm-content-services-mcp-server-main_mcp-network

# Check container network connectivity
docker exec <container-name> ping -c 3 google.com
```

## Environment and Configuration

### Check Environment Variables
```powershell
# View environment variables in container
docker exec <container-name> env

# View specific variable
docker exec <container-name> printenv SERVER_URL
```

### View Configuration Files
```powershell
# View .env file
type ibm-content-services-mcp-server-main\.env

# View docker-compose.yml
type ibm-content-services-mcp-server-main\docker-compose.yml

# View Bob's MCP configuration
type .bob\mcp.json
```

## Quick Diagnostic Commands

### Full Health Check
```powershell
# Run all checks in sequence
docker ps
docker logs --tail 20 core-cs-mcp-server
docker logs --tail 20 ai-document-insight-cs-mcp-server
docker logs --tail 20 legal-hold-cs-mcp-server
docker logs --tail 20 property-extraction-cs-mcp-server
docker logs --tail 20 vector-search-cs-mcp-server
```

### Check for Errors
```powershell
# Search for errors in logs
docker logs core-cs-mcp-server 2>&1 | findstr /i "error"
docker logs ai-document-insight-cs-mcp-server 2>&1 | findstr /i "error"

# Search for specific patterns
docker logs core-cs-mcp-server 2>&1 | findstr /i "failed"
docker logs core-cs-mcp-server 2>&1 | findstr /i "401"
```

### Verify Server Startup
```powershell
# Check if server started successfully
docker logs core-cs-mcp-server 2>&1 | findstr /i "Starting MCP server"
docker logs core-cs-mcp-server 2>&1 | findstr /i "Tools registered"
docker logs core-cs-mcp-server 2>&1 | findstr /i "Successfully connected"
```

## Common Workflows

### After Code Changes
```powershell
# 1. Stop containers
docker-compose -f ibm-content-services-mcp-server-main/docker-compose.yml down

# 2. Rebuild
docker-compose -f ibm-content-services-mcp-server-main/docker-compose.yml up -d --build

# 3. Check status
docker ps

# 4. View logs
docker logs --tail 30 <container-name>
```

### Daily Startup
```powershell
# 1. Check Docker is running
docker ps

# 2. Start containers if not running
docker-compose -f ibm-content-services-mcp-server-main/docker-compose.yml up -d

# 3. Run connection test
mcp_client\test_docker.bat
```

### Debugging Issues
```powershell
# 1. Check container status
docker ps -a

# 2. View recent logs
docker logs --tail 50 <container-name>

# 3. Check for errors
docker logs <container-name> 2>&1 | findstr /i "error"

# 4. Restart container
docker restart <container-name>

# 5. View logs again
docker logs -f <container-name>
```

## PowerShell Specific Tips

### Using Variables
```powershell
# Set container name variable
$container = "core-cs-mcp-server"

# Use in commands
docker logs --tail 20 $container
docker restart $container
```

### Loop Through All Containers
```powershell
# Check logs for all MCP containers
$containers = @(
    "core-cs-mcp-server",
    "ai-document-insight-cs-mcp-server",
    "legal-hold-cs-mcp-server",
    "property-extraction-cs-mcp-server",
    "vector-search-cs-mcp-server"
)

foreach ($container in $containers) {
    Write-Host "`n=== $container ===" -ForegroundColor Cyan
    docker logs --tail 10 $container
}
```

### Save Logs to File
```powershell
# Save logs to file
docker logs core-cs-mcp-server > logs_core.txt 2>&1

# Save all container logs
docker logs core-cs-mcp-server > logs_core.txt 2>&1
docker logs ai-document-insight-cs-mcp-server > logs_ai.txt 2>&1
docker logs legal-hold-cs-mcp-server > logs_legal.txt 2>&1
docker logs property-extraction-cs-mcp-server > logs_property.txt 2>&1
docker logs vector-search-cs-mcp-server > logs_vector.txt 2>&1
```

## Quick Reference Card

```powershell
# Most Common Commands
docker ps                                    # Check running containers
docker logs --tail 30 <container-name>      # View logs
docker restart <container-name>             # Restart container
mcp_client\test_docker.bat                  # Run connection test

# Start/Stop All
docker-compose -f ibm-content-services-mcp-server-main/docker-compose.yml up -d
docker-compose -f ibm-content-services-mcp-server-main/docker-compose.yml down

# Rebuild After Changes
docker-compose -f ibm-content-services-mcp-server-main/docker-compose.yml down
docker-compose -f ibm-content-services-mcp-server-main/docker-compose.yml up -d --build