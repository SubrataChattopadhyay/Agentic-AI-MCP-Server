# Remote Server Connection Guide

Complete guide for connecting to MCP servers deployed on a remote server via Docker.

## 📋 Overview

When MCP servers are deployed on a remote server, you have several options to connect from your local machine:

1. **SSH Tunnel + Docker Exec** (Recommended for development)
2. **HTTP REST API** (Recommended for production)
3. **SSH Remote Command** (Simple but less efficient)

---

## Method 1: SSH Tunnel + Docker Exec (Recommended)

This method creates an SSH tunnel to the remote server and uses `docker exec` through the tunnel.

### Architecture

```
Local Machine          SSH Tunnel          Remote Server
┌─────────────┐       ┌──────────┐       ┌──────────────┐
│   Bob/      │       │          │       │   Docker     │
│   Claude    │──SSH──│  Tunnel  │──────▶│  Containers  │
│   Desktop   │       │          │       │              │
└─────────────┘       └──────────┘       └──────────────┘
```

### Step 1: Set Up SSH Access

Ensure you have SSH access to the remote server:

```powershell
# Test SSH connection
ssh user@remote-server.com

# If using SSH key
ssh -i path/to/key.pem user@remote-server.com
```

### Step 2: Configure MCP Client (Bob/Claude)

**For Bob (Roo-Cline):**

Edit `.bob/mcp.json`:

```json
{
  "mcpServers": {
    "filenet-core-remote": {
      "command": "ssh",
      "args": [
        "user@remote-server.com",
        "docker", "exec", "-i", "core-cs-mcp-server", "core-cs-mcp-server"
      ],
      "disabled": false
    },
    "filenet-ai-remote": {
      "command": "ssh",
      "args": [
        "user@remote-server.com",
        "docker", "exec", "-i", "ai-document-insight-cs-mcp-server", "ai-document-insight-cs-mcp-server"
      ],
      "disabled": false
    },
    "filenet-legal-hold-remote": {
      "command": "ssh",
      "args": [
        "user@remote-server.com",
        "docker", "exec", "-i", "legal-hold-cs-mcp-server", "legal-hold-cs-mcp-server"
      ],
      "disabled": false
    }
  }
}
```

**For Claude Desktop:**

Edit `%APPDATA%\Claude\claude_desktop_config.json` (Windows) or `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac):

```json
{
  "mcpServers": {
    "filenet-core-remote": {
      "command": "ssh",
      "args": [
        "user@remote-server.com",
        "docker", "exec", "-i", "core-cs-mcp-server", "core-cs-mcp-server"
      ]
    },
    "filenet-ai-remote": {
      "command": "ssh",
      "args": [
        "user@remote-server.com",
        "docker", "exec", "-i", "ai-document-insight-cs-mcp-server", "ai-document-insight-cs-mcp-server"
      ]
    }
  }
}
```

### Step 3: Configure SSH Key Authentication (Recommended)

To avoid password prompts:

```powershell
# Generate SSH key if you don't have one
ssh-keygen -t rsa -b 4096 -C "your_email@example.com"

# Copy public key to remote server
ssh-copy-id user@remote-server.com

# Or manually copy
type $env:USERPROFILE\.ssh\id_rsa.pub | ssh user@remote-server.com "cat >> ~/.ssh/authorized_keys"
```

### Step 4: Test Connection

```powershell
# Test SSH connection
ssh user@remote-server.com "docker ps"

# Should show running containers
```

### Step 5: Restart Bob/Claude

Restart your MCP client (Bob or Claude Desktop) to load the new configuration.

---

## Method 2: HTTP REST API (Recommended for Production)

This method exposes MCP servers via HTTP REST API, which is more suitable for production environments.

### Architecture

```
Local Machine          HTTPS/HTTP          Remote Server
┌─────────────┐       ┌──────────┐       ┌──────────────┐
│   Python    │       │          │       │ HTTP Server  │
│   Client    │──────▶│ Internet │──────▶│ (Port 8000)  │
│             │       │          │       │   ↓          │
└─────────────┘       └──────────┘       │ MCP Servers  │
                                         └──────────────┘
```

### Step 1: Deploy HTTP Server on Remote

On the remote server, update `docker-compose-http.yml` to expose port:

```yaml
services:
  mcp-http-server:
    ports:
      - "0.0.0.0:8000:8000"  # Expose to all interfaces
    # ... rest of config
```

### Step 2: Configure Firewall

```bash
# On remote server (Ubuntu/Debian)
sudo ufw allow 8000/tcp

# Or for specific IP
sudo ufw allow from YOUR_IP_ADDRESS to any port 8000
```

### Step 3: Set Up Reverse Proxy (Recommended)

Use Nginx or Apache as reverse proxy with SSL:

**Nginx configuration:**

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

### Step 4: Use Python Client

On your local machine:

```python
from mcp_client import MCPHTTPClient

# Connect to remote server
client = MCPHTTPClient(base_url="https://mcp.your-domain.com")

# List tools
tools = client.list_tools("core")
for tool in tools:
    print(f"{tool['name']}: {tool['description']}")

# Execute tool
result = client.call_tool(
    server_name="core",
    tool_name="list_object_stores",
    arguments={}
)
```

### Step 5: Add Authentication

For production, add API key authentication:

**On server side** (update `mcp_http_server.py`):

```python
from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader

API_KEY = os.getenv("MCP_API_KEY", "your-secret-key")
api_key_header = APIKeyHeader(name="X-API-Key")

async def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return api_key

@app.get("/servers", dependencies=[Depends(verify_api_key)])
async def list_servers():
    # ... implementation
```

**On client side:**

```python
import requests

class AuthenticatedMCPClient(MCPHTTPClient):
    def __init__(self, base_url, api_key):
        super().__init__(base_url)
        self.session.headers.update({"X-API-Key": api_key})

# Use authenticated client
client = AuthenticatedMCPClient(
    base_url="https://mcp.your-domain.com",
    api_key="your-secret-key"
)
```

---

## Method 3: SSH Remote Command (Simple)

This method executes commands directly via SSH without persistent connection.

### Configuration

**For Bob:**

```json
{
  "mcpServers": {
    "filenet-core-ssh": {
      "command": "ssh",
      "args": [
        "-o", "StrictHostKeyChecking=no",
        "-i", "C:/path/to/key.pem",
        "user@remote-server.com",
        "docker", "exec", "-i", "core-cs-mcp-server", "core-cs-mcp-server"
      ]
    }
  }
}
```

**For Claude:**

```json
{
  "mcpServers": {
    "filenet-core-ssh": {
      "command": "ssh",
      "args": [
        "-o", "StrictHostKeyChecking=no",
        "-i", "/path/to/key.pem",
        "user@remote-server.com",
        "docker", "exec", "-i", "core-cs-mcp-server", "core-cs-mcp-server"
      ]
    }
  }
}
```

---

## Comparison of Methods

| Method | Pros | Cons | Best For |
|--------|------|------|----------|
| **SSH Tunnel + Docker Exec** | - Direct access<br>- No additional setup<br>- Secure | - Requires SSH access<br>- Less scalable | Development, Testing |
| **HTTP REST API** | - Scalable<br>- Language agnostic<br>- Can add auth | - Requires HTTP server setup<br>- More complex | Production, Multiple clients |
| **SSH Remote Command** | - Simple<br>- No server changes | - Slower<br>- Less efficient | Quick testing |

---

## Security Best Practices

### For SSH Method

1. **Use SSH Keys** (not passwords)
   ```powershell
   ssh-keygen -t ed25519 -C "mcp-client"
   ```

2. **Restrict SSH Access**
   ```bash
   # On remote server, edit /etc/ssh/sshd_config
   PermitRootLogin no
   PasswordAuthentication no
   PubkeyAuthentication yes
   ```

3. **Use SSH Config**
   
   Create `~/.ssh/config`:
   ```
   Host mcp-server
       HostName remote-server.com
       User your-username
       IdentityFile ~/.ssh/id_rsa
       StrictHostKeyChecking yes
   ```
   
   Then use in config:
   ```json
   {
     "command": "ssh",
     "args": ["mcp-server", "docker", "exec", "-i", "core-cs-mcp-server", "core-cs-mcp-server"]
   }
   ```

### For HTTP Method

1. **Always use HTTPS** in production
2. **Implement API key authentication**
3. **Use rate limiting**
4. **Whitelist IP addresses** if possible
5. **Monitor access logs**

---

## Troubleshooting

### SSH Connection Issues

**Problem:** "Permission denied (publickey)"

**Solution:**
```powershell
# Check SSH key permissions
icacls $env:USERPROFILE\.ssh\id_rsa

# Should be: BUILTIN\Administrators:(F) and your user:(F)
# Fix if needed:
icacls $env:USERPROFILE\.ssh\id_rsa /inheritance:r
icacls $env:USERPROFILE\.ssh\id_rsa /grant:r "$env:USERNAME:(F)"
```

**Problem:** "Connection timeout"

**Solution:**
```powershell
# Test basic connectivity
Test-NetConnection -ComputerName remote-server.com -Port 22

# Check firewall rules on remote server
sudo ufw status
```

### Docker Container Not Found

**Problem:** "Error: No such container: core-cs-mcp-server"

**Solution:**
```bash
# On remote server, check running containers
docker ps

# If not running, start them
cd /path/to/ibm-content-services-mcp-server-main
docker-compose up -d
```

### HTTP Connection Issues

**Problem:** "Connection refused on port 8000"

**Solution:**
```bash
# Check if HTTP server is running
docker logs mcp-http-server

# Check if port is exposed
docker port mcp-http-server

# Check firewall
sudo ufw status | grep 8000
```

---

## Complete Example: Production Setup

### Remote Server Setup

```bash
# 1. Deploy containers
cd /opt/mcp-servers
docker-compose -f docker-compose-http.yml up -d

# 2. Configure Nginx
sudo nano /etc/nginx/sites-available/mcp

# Add configuration (see Nginx config above)

# 3. Enable site
sudo ln -s /etc/nginx/sites-available/mcp /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx

# 4. Configure firewall
sudo ufw allow 'Nginx Full'
sudo ufw allow from YOUR_IP to any port 22
```

### Local Client Setup

```powershell
# 1. Install client
cd c:\Bob_Projects_2026\FILENET_MCP_SERVER_MAY_2026\mcp_client
.\setup.bat

# 2. Create connection script
@"
from mcp_client import MCPHTTPClient

client = MCPHTTPClient(base_url="https://mcp.your-domain.com")
health = client.health_check()
print(f"Status: {health['status']}")

tools = client.list_tools("core")
print(f"Available tools: {len(tools)}")
"@ | Out-File -FilePath connect_remote.py -Encoding UTF8

# 3. Test connection
python connect_remote.py
```

---

## Next Steps

1. **Choose your method** based on your requirements
2. **Set up authentication** for security
3. **Test the connection** thoroughly
4. **Monitor performance** and logs
5. **Document your setup** for your team

---

Made with Bob