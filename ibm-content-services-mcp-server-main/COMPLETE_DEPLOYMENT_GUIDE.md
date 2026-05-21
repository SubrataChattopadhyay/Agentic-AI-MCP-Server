# Complete Deployment Guide

Comprehensive guide covering all deployment scenarios for IBM Content Services MCP Servers.

## 📋 Table of Contents

1. [Local Development Setup](#local-development-setup)
2. [Docker Desktop Deployment](#docker-desktop-deployment)
3. [Remote Server Deployment](#remote-server-deployment)
4. [Bob/Claude Integration](#bobclaude-integration)
5. [Testing and Verification](#testing-and-verification)
6. [Troubleshooting](#troubleshooting)

---

## 1. Local Development Setup

### Prerequisites
- Python 3.13+
- uv package manager
- FileNet Content Platform Engine access

### Installation

```powershell
# Navigate to project
cd c:\Bob_Projects_2026\FILENET_MCP_SERVER_MAY_2026\ibm-content-services-mcp-server-main

# Install with uv
uvx --from . core-cs-mcp-server
```

### Configuration

Create `.env` file:
```env
SERVER_URL=https://your-server.com/content-services-graphql/graphql
USERNAME=your_username
PASSWORD=your_password
OBJECT_STORE=your_object_store
SSL_ENABLED=true
```

### Running Locally

```powershell
# Run Core Server
uvx --from . core-cs-mcp-server

# Run AI Document Insight
uvx --from . ai-document-insight-cs-mcp-server

# Run Legal Hold
uvx --from . legal-hold-cs-mcp-server

# Run Property Extraction
uvx --from . property-extraction-and-classification-cs-mcp-server

# Run Vector Search
uvx --from . vector-search-cs-mcp-server
```

---

## 2. Docker Desktop Deployment

### Prerequisites
- Docker Desktop 4.0+
- 8GB+ RAM recommended
- 10GB+ free disk space

### Quick Start

```powershell
cd ibm-content-services-mcp-server-main

# 1. Configure environment
copy .env.example .env
# Edit .env with your credentials

# 2. Build and start
docker-compose up -d

# 3. Verify
docker-compose ps
docker-compose logs -f
```

### Available Containers

| Container Name | Purpose | Port |
|----------------|---------|------|
| `core-cs-mcp-server` | Core document management | - |
| `ai-document-insight-cs-mcp-server` | AI-powered analysis | - |
| `legal-hold-cs-mcp-server` | Legal compliance | - |
| `property-extraction-cs-mcp-server` | Property extraction | - |
| `vector-search-cs-mcp-server` | Semantic search | - |

### Management Commands

```powershell
# Start all servers
docker-compose up -d

# Stop all servers
docker-compose down

# View logs
docker-compose logs -f

# Restart specific server
docker-compose restart core-mcp-server

# Rebuild after changes
docker-compose build --no-cache
docker-compose up -d
```

### Testing Docker Deployment

```powershell
# Test Core Server
docker exec -it core-cs-mcp-server core-cs-mcp-server

# View logs for errors
docker logs core-cs-mcp-server | Select-String "ERROR"

# Check connection
docker logs core-cs-mcp-server | Select-String "Successfully connected"
```

---

## 3. Remote Server Deployment

### Option A: SSH + Docker (Development)

**On Remote Server:**
```bash
# Deploy containers
cd /opt/mcp-servers
docker-compose up -d

# Verify
docker ps
docker logs core-cs-mcp-server
```

**On Local Machine:**

Configure Bob/Claude to connect via SSH (see section 4).

### Option B: HTTP REST API (Production)

**On Remote Server:**

1. **Update docker-compose-http.yml:**
```yaml
services:
  mcp-http-server:
    ports:
      - "0.0.0.0:8000:8000"
```

2. **Configure Firewall:**
```bash
sudo ufw allow 8000/tcp
```

3. **Set up Nginx (Recommended):**
```nginx
server {
    listen 443 ssl;
    server_name mcp.your-domain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

4. **Start Services:**
```bash
docker-compose -f docker-compose-http.yml up -d
```

**On Local Machine:**

Use Python client to connect:
```python
from mcp_client import MCPHTTPClient

client = MCPHTTPClient(base_url="https://mcp.your-domain.com")
tools = client.list_tools("core")
```

---

## 4. Bob/Claude Integration

### Bob (Roo-Cline) Configuration

**File:** `.bob/mcp.json`

#### Local uvx Servers (Direct)

```json
{
  "mcpServers": {
    "filenet-core-local": {
      "command": "uvx",
      "args": [
        "--from",
        "C:/Bob_Projects_2026/FILENET_MCP_SERVER_MAY_2026/ibm-content-services-mcp-server-main",
        "core-cs-mcp-server"
      ],
      "env": {
        "USERNAME": "your_username",
        "PASSWORD": "your_password",
        "SERVER_URL": "https://your-server.com/content-services-graphql/graphql",
        "OBJECT_STORE": "your_object_store"
      }
    }
  }
}
```

#### Docker Containers (Local)

```json
{
  "mcpServers": {
    "filenet-docker-core": {
      "command": "docker",
      "args": [
        "exec",
        "-i",
        "core-cs-mcp-server",
        "core-cs-mcp-server"
      ],
      "disabled": false,
      "alwaysAllow": []
    },
    "filenet-docker-ai-insight": {
      "command": "docker",
      "args": [
        "exec",
        "-i",
        "ai-document-insight-cs-mcp-server",
        "ai-document-insight-cs-mcp-server"
      ],
      "disabled": false,
      "alwaysAllow": []
    },
    "filenet-docker-legal-hold": {
      "command": "docker",
      "args": [
        "exec",
        "-i",
        "legal-hold-cs-mcp-server",
        "legal-hold-cs-mcp-server"
      ],
      "disabled": false,
      "alwaysAllow": []
    },
    "filenet-docker-property-extraction": {
      "command": "docker",
      "args": [
        "exec",
        "-i",
        "property-extraction-cs-mcp-server",
        "property-extraction-and-classification-cs-mcp-server"
      ],
      "disabled": false,
      "alwaysAllow": []
    },
    "filenet-docker-vector-search": {
      "command": "docker",
      "args": [
        "exec",
        "-i",
        "vector-search-cs-mcp-server",
        "vector-search-cs-mcp-server"
      ],
      "disabled": false,
      "alwaysAllow": []
    }
  }
}
```

#### Remote Server via SSH

```json
{
  "mcpServers": {
    "filenet-remote-core": {
      "command": "ssh",
      "args": [
        "user@remote-server.com",
        "docker", "exec", "-i", "core-cs-mcp-server", "core-cs-mcp-server"
      ],
      "disabled": false,
      "alwaysAllow": []
    }
  }
}
```

### Claude Desktop Configuration

**File:** `%APPDATA%\Claude\claude_desktop_config.json` (Windows)

```json
{
  "mcpServers": {
    "filenet-docker-core": {
      "command": "docker",
      "args": [
        "exec",
        "-i",
        "core-cs-mcp-server",
        "core-cs-mcp-server"
      ]
    },
    "filenet-docker-ai": {
      "command": "docker",
      "args": [
        "exec",
        "-i",
        "ai-document-insight-cs-mcp-server",
        "ai-document-insight-cs-mcp-server"
      ]
    }
  }
}
```

### Restart Required

After updating configuration:
- **Bob**: Restart VS Code
- **Claude**: Restart Claude Desktop application

---

## 5. Testing and Verification

### Method 1: Using Bob

After configuring `.bob/mcp.json`:

```
@bob Can you list all available MCP tools?

@bob Search for documents with "contract" in the title

@bob What are the properties of document ID: {document-id}?
```

### Method 2: Using Python Client

```powershell
cd c:\Bob_Projects_2026\FILENET_MCP_SERVER_MAY_2026\mcp_client

# Setup (one time)
.\setup.bat

# Run client
.\run.bat
```

This will:
- Connect to Docker containers
- List all tools from all servers
- Save results to `mcp_tools_list.json`

### Method 3: Direct Docker Testing

```powershell
# Test Core Server
docker exec -it core-cs-mcp-server core-cs-mcp-server

# View logs
docker logs core-cs-mcp-server

# Check for successful connection
docker logs core-cs-mcp-server | Select-String "Successfully connected"
```

### Method 4: MCP Inspector

```powershell
# Install
npm install -g @modelcontextprotocol/inspector

# Test server
docker exec -it core-cs-mcp-server npx @modelcontextprotocol/inspector
```

---

## 6. Troubleshooting

### Docker Issues

#### Container Won't Start

```powershell
# Check logs
docker logs core-cs-mcp-server

# Common issues:
# 1. Missing .env file
# 2. Invalid credentials
# 3. Network connectivity

# Solution: Verify .env configuration
type .env
```

#### Connection Failed

```powershell
# Check if FileNet server is accessible
docker exec core-cs-mcp-server curl -k https://your-server.com

# Check environment variables
docker exec core-cs-mcp-server env | Select-String "SERVER_URL"
```

#### Authentication Failed

```
ERROR: 401 Unauthorized
```

**Solution:**
1. Verify credentials in `.env`
2. Check if OAuth/Zen/IAM is required
3. Test credentials manually

### Bob Integration Issues

#### Tools Not Showing

**Solution:**
1. Verify `.bob/mcp.json` syntax
2. Restart VS Code
3. Check Bob output panel for errors

#### Docker Exec Fails

```
Error: No such container: core-cs-mcp-server
```

**Solution:**
```powershell
# Start Docker containers
cd ibm-content-services-mcp-server-main
docker-compose up -d

# Verify running
docker ps
```

### Remote Server Issues

#### SSH Connection Failed

```powershell
# Test SSH
ssh user@remote-server.com

# Check SSH key
ssh -v user@remote-server.com
```

#### HTTP API Not Accessible

```powershell
# Test connectivity
Test-NetConnection -ComputerName remote-server.com -Port 8000

# Check firewall
# On remote server:
sudo ufw status
```

---

## Quick Reference

### Start Everything

```powershell
# 1. Start Docker containers
cd ibm-content-services-mcp-server-main
docker-compose up -d

# 2. Verify
docker-compose ps

# 3. Test with Bob
# Open VS Code and ask Bob to list tools
```

### Stop Everything

```powershell
# Stop Docker containers
docker-compose down
```

### View Logs

```powershell
# All containers
docker-compose logs -f

# Specific container
docker logs -f core-cs-mcp-server
```

### Restart After Configuration Change

```powershell
# 1. Update .env file
# 2. Recreate containers
docker-compose up -d --force-recreate

# 3. Restart Bob/Claude
```

---

## Deployment Checklist

### Local Development
- [ ] Python 3.13+ installed
- [ ] uv installed
- [ ] `.env` configured
- [ ] Can run `uvx --from . core-cs-mcp-server`
- [ ] Bob configured with uvx command

### Docker Desktop
- [ ] Docker Desktop installed and running
- [ ] `.env` configured
- [ ] Containers started: `docker-compose up -d`
- [ ] Containers healthy: `docker-compose ps`
- [ ] Bob configured with docker exec command
- [ ] Can query tools via Bob

### Remote Server
- [ ] Docker installed on remote server
- [ ] Containers deployed and running
- [ ] Firewall configured (if using HTTP)
- [ ] SSH access configured (if using SSH)
- [ ] Bob/Claude configured for remote access
- [ ] Can connect and query tools

---

## Next Steps

1. **Choose deployment method** based on your needs
2. **Configure credentials** in `.env`
3. **Start services** (local, Docker, or remote)
4. **Configure Bob/Claude** with appropriate connection method
5. **Test integration** by querying tools
6. **Monitor logs** for any issues

---

## Related Documentation

- **[DOCKER_DESKTOP_GUIDE.md](DOCKER_DESKTOP_GUIDE.md)** - Detailed Docker deployment
- **[REMOTE_SERVER_CONNECTION_GUIDE.md](REMOTE_SERVER_CONNECTION_GUIDE.md)** - Remote server setup
- **[TESTING_MCP_SERVERS.md](TESTING_MCP_SERVERS.md)** - Testing methods
- **[CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md)** - Configuration reference
- **[mcp_client/](../mcp_client/)** - Python client project

---

Made with Bob