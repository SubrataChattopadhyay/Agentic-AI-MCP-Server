# Remote MCP Configuration Files

This directory contains example configuration files for connecting to the MCP HTTP server from any computer.

## Files

### 1. bob_remote_config.json ✅ RECOMMENDED
Basic configuration using network IP - works on this computer AND remote computers.

**Use when:**
- Connecting from any computer on your local network
- Testing the setup
- No authentication needed (trusted network)

**Copy to:** `.bob/mcp.json` on any computer

### 2. bob_remote_with_auth.json
Configuration with API key authentication for secure access.

**Use when:**
- Exposing server to internet
- Multiple users accessing the server
- Production deployments
- Security is a concern

**Setup:**
1. Replace `YOUR_API_KEY_HERE` with your actual API key
2. Copy to `.bob/mcp.json` on any computer

## Quick Start

### On Server Computer (192.168.1.3)

1. **Ensure HTTP server is running:**
   ```bash
   docker ps --filter "name=mcp-http-server"
   ```

2. **Configure firewall:**
   ```powershell
   # Run as Administrator
   New-NetFirewallRule -DisplayName "MCP HTTP Server" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow
   ```

3. **Test local access:**
   ```bash
   curl http://192.168.1.3:8000/health
   ```

### On This Computer OR Any Remote Computer

1. **Test network connectivity:**
   ```bash
   curl http://192.168.1.3:8000/health
   ```

2. **Copy configuration:**
   - Copy `bob_remote_config.json` to `.bob/mcp.json`
   - Or copy `bob_remote_with_auth.json` if using authentication

3. **Restart Bob/Claude**

4. **Test connection:**
   ```
   @bob Can you list all available MCP tools?
   ```

## Configuration Details

### Network IP Configuration (Recommended)

```json
{
  "mcpServers": {
    "filenet-http-network": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-http",
        "http://192.168.1.3:8000"
      ]
    }
  }
}
```

**Why Network IP (192.168.1.3) instead of localhost:**
- ✅ Works on the server computer (192.168.1.3)
- ✅ Works on any other computer on the network
- ✅ Same configuration for all computers
- ✅ No need to change URLs when copying to remote computers

### With Authentication

Add environment variable for API key:

```json
{
  "mcpServers": {
    "filenet-http-network": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-http",
        "http://192.168.1.3:8000"
      ],
      "env": {
        "HTTP_AUTHORIZATION": "Bearer YOUR_API_KEY_HERE"
      }
    }
  }
}
```

## Server Endpoints

The HTTP server exposes all 5 MCP servers through a single endpoint:

- **Server URL:** `http://192.168.1.3:8000`
- **Available Servers:** 
  - core (26 tools)
  - ai-insight
  - legal-hold
  - property-extraction
  - vector-search

### REST API Endpoints

- **Health:** `GET http://192.168.1.3:8000/health`
- **List Servers:** `GET http://192.168.1.3:8000/servers`
- **List Tools:** `GET http://192.168.1.3:8000/servers/core/tools`
- **Call Tool:** `POST http://192.168.1.3:8000/servers/core/tools/{tool_name}`

## Customization

### Change Server IP

If your server IP is different, replace `192.168.1.3` with your actual IP:

```bash
# Find your IP
ipconfig | Select-String -Pattern "IPv4"
```

### Change Port

If using a different port, update `8000` to your port number.

## Troubleshooting

### Connection Refused

**Problem:** Cannot connect to server

**Solutions:**
1. Check server is running: `docker ps`
2. Verify firewall allows port 8000
3. Test with curl: `curl http://192.168.1.3:8000/health`
4. Check network connectivity: `ping 192.168.1.3`

### Authentication Failed

**Problem:** 401 Unauthorized error

**Solutions:**
1. Verify API key is correct
2. Check environment variable name is `HTTP_AUTHORIZATION`
3. Ensure server has authentication enabled
4. Review server logs: `docker logs mcp-http-server`

### Timeout Errors

**Problem:** Requests timeout

**Solutions:**
1. Tool listing takes 30-60 seconds (normal - spawns MCP process)
2. Check network latency
3. Verify server is not overloaded
4. Check Docker container health

### Tools Not Loading

**Problem:** Bob/Claude doesn't see tools

**Solutions:**
1. Restart Bob/Claude after config change
2. Check config file syntax (valid JSON)
3. Verify server endpoints are correct
4. Test endpoints manually with curl

## Security Best Practices

1. **For Local Network:** Current setup is sufficient
2. **For Internet Access:** 
   - Add API key authentication
   - Use HTTPS with SSL certificate
   - Implement rate limiting
   - Use VPN for sensitive data

## Advanced: Internet Access

### Using Ngrok

```bash
# Start tunnel
ngrok http 8000

# Update config with ngrok URL
"http://abc123.ngrok.io"
```

### Using Cloudflare Tunnel

```bash
# Create tunnel
cloudflared tunnel create mcp-server

# Update config with tunnel URL
"https://mcp.yourdomain.com"
```

## Support

For detailed setup instructions, see:
- [`STREAMABLE_HTTP_SETUP_GUIDE.md`](../STREAMABLE_HTTP_SETUP_GUIDE.md)
- [`HTTP_CONNECTION_SUMMARY.md`](../HTTP_CONNECTION_SUMMARY.md)
- [`MCP_CLIENT_TEST_RESULTS.md`](../MCP_CLIENT_TEST_RESULTS.md)

For issues, check:
- Server logs: `docker logs mcp-http-server`
- Health endpoint: `http://192.168.1.3:8000/health`
- Network connectivity: `ping 192.168.1.3`

---

**Configuration Status:** ✅ Ready - Using network IP (192.168.1.3:8000) for universal access