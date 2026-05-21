# Docker Desktop Deployment Guide

Complete guide for testing and deploying IBM Content Services MCP Server on Docker Desktop.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Testing the Dockerfile](#testing-the-dockerfile)
3. [Deploying to Docker Desktop](#deploying-to-docker-desktop)
4. [Verification and Monitoring](#verification-and-monitoring)
5. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Software
- **Docker Desktop 4.0+** (Windows/Mac)
  - Download: https://www.docker.com/products/docker-desktop
  - Ensure Docker Desktop is running before proceeding
- **Git** (for cloning the repository)
- **Text Editor** (VS Code, Notepad++, etc.)

### Required Information
- FileNet Content Platform Engine GraphQL API URL
- FileNet username and password
- Object Store name
- SSL certificate (if using custom SSL)

### Verify Docker Installation
```powershell
# Check Docker version
docker --version

# Check Docker Compose version
docker-compose --version

# Verify Docker is running
docker ps
```

Expected output:
```
Docker version 24.0.0 or higher
Docker Compose version 2.0.0 or higher
CONTAINER ID   IMAGE   COMMAND   CREATED   STATUS   PORTS   NAMES
```

### Start Docker Desktop

**IMPORTANT:** Docker Desktop must be running before executing any Docker commands.

**Windows:**
1. Press `Windows Key` and search for "Docker Desktop"
2. Click to launch Docker Desktop
3. Wait for the Docker icon in system tray to show "Docker Desktop is running"
4. Verify with: `docker ps` (should not show errors)

**If Docker Desktop won't start:**
1. Check Windows Services:
   ```powershell
   # Run as Administrator
   Get-Service -Name "com.docker.*"
   ```
2. Restart Docker Desktop service:
   ```powershell
   # Run as Administrator
   Restart-Service -Name "com.docker.service"
   ```
3. If still failing, restart your computer
4. Check Docker Desktop logs: `%LOCALAPPDATA%\Docker\log.txt`

**Common Docker Desktop startup issues:**
- **WSL 2 not enabled**: Enable WSL 2 in Windows Features
- **Hyper-V disabled**: Enable Hyper-V in Windows Features (Windows Pro/Enterprise)
- **Insufficient resources**: Close other applications to free memory
- **Antivirus blocking**: Temporarily disable antivirus and retry
- **Corrupted installation**: Uninstall and reinstall Docker Desktop

---

## Testing the Dockerfile

### Step 1: Configure Environment Variables

1. **Navigate to project directory:**
   ```powershell
   cd c:\Bob_Projects_2026\FILENET_MCP_SERVER_MAY_2026\ibm-content-services-mcp-server-main
   ```

2. **Create `.env` file from template:**
   ```powershell
   copy .env.example .env
   ```

3. **Edit `.env` file** with your FileNet credentials:
   ```env
   # Required Settings
   SERVER_URL=https://your-server.com/content-services-graphql/graphql
   USERNAME=your_username
   PASSWORD=your_password
   OBJECT_STORE=your_object_store_name
   
   # SSL Configuration
   SSL_ENABLED=true
   # SSL_ENABLED=false  # Use this if your server doesn't have SSL
   # SSL_ENABLED=/path/to/cert.pem  # Use this for custom certificate
   
   # Optional Settings (defaults shown)
   LOG_LEVEL=INFO
   TOKEN_REFRESH=1800
   REQUEST_TIMEOUT=30.0
   POOL_CONNECTIONS=100
   POOL_MAXSIZE=100
   ```

### Step 2: Validate Dockerfile Syntax

```powershell
# Check Dockerfile for syntax errors
docker build --no-cache --progress=plain -t cs-mcp-server:test . 2>&1 | Select-String -Pattern "error|Error|ERROR"
```

If no errors appear, the Dockerfile syntax is valid.

### Step 3: Build Docker Image

```powershell
# Build the image (this may take 5-10 minutes)
docker build -t cs-mcp-server:test .
```

**What happens during build:**
- Downloads Python 3.13 base image
- Installs system dependencies (git, curl, ca-certificates)
- Installs `uv` package manager
- Copies project files
- Installs Python dependencies
- Creates production image with non-root user

**Expected output:**
```
[+] Building 180.5s (15/15) FINISHED
 => [internal] load build definition from Dockerfile
 => => transferring dockerfile: 1.45kB
 ...
 => exporting to image
 => => naming to docker.io/library/cs-mcp-server:test
```

### Step 4: Verify Image Creation

```powershell
# List Docker images
docker images cs-mcp-server

# Check image size and details
docker inspect cs-mcp-server:test
```

Expected output:
```
REPOSITORY       TAG    IMAGE ID       CREATED          SIZE
cs-mcp-server    test   abc123def456   2 minutes ago    500MB
```

### Step 5: Test Individual Servers

**Option A: Using Test Script (Recommended)**

```powershell
# Run the automated test script
.\test-docker-local.bat
```

This script will:
- Validate `.env` file exists
- Build the Docker image
- Test all 5 MCP servers (10 seconds each)
- Display results and next steps

**Option B: Manual Testing**

Test each server individually:

```powershell
# Test Core Server (Ctrl+C to stop)
docker run --rm --env-file .env cs-mcp-server:test core-cs-mcp-server

# Test AI Document Insight Server
docker run --rm --env-file .env cs-mcp-server:test ai-document-insight-cs-mcp-server

# Test Legal Hold Server
docker run --rm --env-file .env cs-mcp-server:test legal-hold-cs-mcp-server

# Test Property Extraction Server
docker run --rm --env-file .env cs-mcp-server:test property-extraction-and-classification-cs-mcp-server

# Test Vector Search Server
docker run --rm --env-file .env cs-mcp-server:test vector-search-cs-mcp-server
```

**What to look for in output:**
- ✅ Server starts without errors
- ✅ Connection to FileNet established
- ✅ Authentication successful
- ✅ Tools registered successfully
- ❌ No "Connection refused" errors
- ❌ No "Authentication failed" errors

### Step 6: Test with Docker Compose

```powershell
# Test configuration without starting
docker-compose config

# Start all servers in foreground (see logs immediately)
docker-compose up

# Press Ctrl+C to stop
```

---

## Deploying to Docker Desktop

### Method 1: Using Docker Compose (Recommended)

#### Start All Servers

```powershell
# Start all 5 MCP servers in background
docker-compose up -d
```

This starts:
- `core-cs-mcp-server` - Core document management
- `ai-document-insight-cs-mcp-server` - AI-powered analysis
- `legal-hold-cs-mcp-server` - Legal compliance
- `property-extraction-cs-mcp-server` - Property extraction
- `vector-search-cs-mcp-server` - Semantic search

#### View in Docker Desktop

1. Open **Docker Desktop** application
2. Click **Containers** in left sidebar
3. You should see 5 running containers with green status indicators

#### Start Specific Servers Only

```powershell
# Start only Core and AI servers
docker-compose up -d core-mcp-server ai-document-insight-mcp-server

# Start only Legal Hold server
docker-compose up -d legal-hold-mcp-server
```

### Method 2: Using Individual Docker Run Commands

```powershell
# Run Core Server
docker run -d --name core-cs-mcp-server --env-file .env --restart unless-stopped cs-mcp-server:test core-cs-mcp-server

# Run AI Document Insight Server
docker run -d --name ai-document-insight-cs-mcp-server --env-file .env --restart unless-stopped cs-mcp-server:test ai-document-insight-cs-mcp-server

# Run Legal Hold Server
docker run -d --name legal-hold-cs-mcp-server --env-file .env --restart unless-stopped cs-mcp-server:test legal-hold-cs-mcp-server

# Run Property Extraction Server
docker run -d --name property-extraction-cs-mcp-server --env-file .env --restart unless-stopped cs-mcp-server:test property-extraction-and-classification-cs-mcp-server

# Run Vector Search Server
docker run -d --name vector-search-cs-mcp-server --env-file .env --restart unless-stopped cs-mcp-server:test vector-search-cs-mcp-server
```

### Method 3: Using Docker Desktop GUI

1. **Open Docker Desktop**
2. **Click "Images"** in left sidebar
3. **Find `cs-mcp-server:test`** image
4. **Click "Run"** button (▶️)
5. **Configure container:**
   - Container name: `core-cs-mcp-server`
   - Environment variables: Add from `.env` file
   - Command: `core-cs-mcp-server`
6. **Click "Run"**

---

## Verification and Monitoring

### Check Container Status

```powershell
# List running containers
docker ps

# Check specific container
docker ps -f name=core-cs-mcp-server
```

Expected output:
```
CONTAINER ID   IMAGE                  COMMAND                  STATUS         PORTS     NAMES
abc123def456   cs-mcp-server:test     "core-cs-mcp-server"     Up 2 minutes   8080/tcp  core-cs-mcp-server
```

### View Logs

```powershell
# View all logs
docker-compose logs

# Follow logs in real-time
docker-compose logs -f

# View specific server logs
docker-compose logs -f core-mcp-server

# View last 100 lines
docker-compose logs --tail=100 core-mcp-server

# View logs for individual container
docker logs core-cs-mcp-server
docker logs -f core-cs-mcp-server  # Follow mode
```

### Monitor in Docker Desktop

1. **Open Docker Desktop**
2. **Click "Containers"**
3. **Click on a container name**
4. **View tabs:**
   - **Logs**: Real-time log output
   - **Inspect**: Container configuration
   - **Stats**: CPU, Memory, Network usage
   - **Files**: Browse container filesystem

### Health Checks

```powershell
# Check container health status
docker inspect --format='{{.State.Health.Status}}' core-cs-mcp-server

# View health check logs
docker inspect --format='{{json .State.Health}}' core-cs-mcp-server | ConvertFrom-Json
```

### Resource Usage

```powershell
# View resource usage for all containers
docker stats

# View specific container stats
docker stats core-cs-mcp-server
```

---

## Managing Containers

### Stop Containers

```powershell
# Stop all servers
docker-compose down

# Stop specific server
docker-compose stop core-mcp-server

# Stop individual container
docker stop core-cs-mcp-server
```

### Restart Containers

```powershell
# Restart all servers
docker-compose restart

# Restart specific server
docker-compose restart core-mcp-server

# Restart individual container
docker restart core-cs-mcp-server
```

### Update Configuration

```powershell
# 1. Update .env file with new values
# 2. Recreate containers with new config
docker-compose up -d --force-recreate

# Or restart specific service
docker-compose up -d --force-recreate core-mcp-server
```

### Remove Containers

```powershell
# Stop and remove all containers
docker-compose down

# Remove containers and volumes
docker-compose down -v

# Remove individual container
docker rm -f core-cs-mcp-server
```

---

## Troubleshooting

### Issue: Docker Desktop Not Running

**Error message:**
```
ERROR: Error response from daemon: Docker Desktop is unable to start
ERROR: Docker build failed
```

**This is the most common issue!** Docker Desktop must be running before any Docker commands work.

**Solutions:**

1. **Start Docker Desktop:**
   - Press `Windows Key` → Search "Docker Desktop" → Click to launch
   - Wait 30-60 seconds for Docker to fully start
   - Look for Docker whale icon in system tray (bottom-right)
   - Icon should show "Docker Desktop is running" when you hover over it

2. **Verify Docker is running:**
   ```powershell
   docker ps
   ```
   Should show container list (even if empty), not an error

3. **If Docker Desktop won't start:**
   
   **Option A - Restart Docker Service:**
   ```powershell
   # Open PowerShell as Administrator
   Restart-Service -Name "com.docker.service"
   ```
   
   **Option B - Check WSL 2 (Windows):**
   ```powershell
   # Check WSL status
   wsl --status
   
   # If WSL not installed, install it:
   wsl --install
   
   # Update WSL
   wsl --update
   ```
   
   **Option C - Enable Required Windows Features:**
   - Open "Turn Windows features on or off"
   - Enable: "Windows Subsystem for Linux"
   - Enable: "Virtual Machine Platform"
   - Enable: "Hyper-V" (Windows Pro/Enterprise only)
   - Restart computer
   
   **Option D - Check Docker Desktop Settings:**
   - Open Docker Desktop
   - Go to Settings → General
   - Ensure "Use WSL 2 based engine" is checked
   - Click "Apply & Restart"
   
   **Option E - Reinstall Docker Desktop:**
   - Uninstall Docker Desktop completely
   - Download latest version from https://www.docker.com/products/docker-desktop
   - Install and restart computer

4. **Check Docker Desktop logs:**
   ```powershell
   # View logs
   type "$env:LOCALAPPDATA\Docker\log.txt"
   ```

5. **Common causes:**
   - WSL 2 not installed or not updated
   - Hyper-V disabled (Windows Pro/Enterprise)
   - Antivirus blocking Docker
   - Insufficient system resources (need 4GB+ RAM)
   - Corrupted Docker installation

### Issue: Docker Build Fails

**Symptoms:**
```
ERROR: failed to solve: process "/bin/sh -c uv pip install --system -e ." did not complete successfully
```

**Solutions:**
1. **Ensure Docker Desktop is running** (see above)
2. Check internet connection
3. Clear Docker build cache:
   ```powershell
   docker builder prune -a
   docker build --no-cache -t cs-mcp-server:test .
   ```
4. Verify Python version in Dockerfile matches `.python-version`

### Issue: Container Exits Immediately

**Check logs:**
```powershell
docker logs core-cs-mcp-server
```

**Common causes:**
1. **Missing environment variables**
   - Verify `.env` file exists and is complete
   - Check `docker inspect core-cs-mcp-server` for env vars

2. **Invalid credentials**
   - Test credentials manually
   - Check for special characters in password (escape if needed)

3. **Network connectivity**
   - Verify `SERVER_URL` is accessible from container
   - Test: `docker run --rm cs-mcp-server:test curl -k https://your-server.com`

### Issue: Authentication Failed

**Error message:**
```
ERROR: Authentication failed: 401 Unauthorized
```

**Solutions:**
1. Verify credentials in `.env`:
   ```powershell
   type .env | Select-String "USERNAME|PASSWORD"
   ```
2. Check if OAuth or Zen/IAM is required
3. Test credentials with curl:
   ```powershell
   curl -u "username:password" https://your-server.com/content-services-graphql/graphql
   ```

### Issue: SSL Certificate Errors

**Error message:**
```
ERROR: SSL: CERTIFICATE_VERIFY_FAILED
```

**Solutions:**
1. **Disable SSL verification (testing only):**
   ```env
   SSL_ENABLED=false
   ```

2. **Use custom certificate:**
   ```env
   SSL_ENABLED=/path/to/certificate.pem
   ```
   Mount certificate in docker-compose.yml:
   ```yaml
   volumes:
     - ./certs:/certs:ro
   ```

3. **Use system certificates:**
   ```env
   SSL_ENABLED=true
   ```

### Issue: Port Already in Use

**Error message:**
```
Error: bind: address already in use
```

**Solutions:**
1. Check what's using the port:
   ```powershell
   netstat -ano | findstr :8080
   ```
2. Change port in docker-compose.yml:
   ```yaml
   ports:
     - "8081:8080"
   ```
3. Stop conflicting container:
   ```powershell
   docker ps
   docker stop <container-id>
   ```

### Issue: Container Running but Not Responding

**Diagnosis:**
```powershell
# Check if container is running
docker ps -f name=core-cs-mcp-server

# Check logs for errors
docker logs --tail=50 core-cs-mcp-server

# Check resource usage
docker stats core-cs-mcp-server

# Execute command inside container
docker exec -it core-cs-mcp-server python -c "import sys; print(sys.version)"
```

### Issue: Out of Memory

**Symptoms:**
- Container keeps restarting
- Logs show "Killed" or "OOMKilled"

**Solutions:**
1. Increase Docker Desktop memory:
   - Open Docker Desktop → Settings → Resources
   - Increase Memory limit (recommend 4GB minimum)
   
2. Limit container memory in docker-compose.yml:
   ```yaml
   deploy:
     resources:
       limits:
         memory: 2G
   ```

### Issue: Slow Performance

**Solutions:**
1. Check resource allocation in Docker Desktop
2. Reduce number of running containers
3. Adjust connection pool settings in `.env`:
   ```env
   POOL_CONNECTIONS=50
   POOL_MAXSIZE=50
   ```

### Getting Help

1. **Check logs first:**
   ```powershell
   docker-compose logs -f
   ```

2. **Verify configuration:**
   ```powershell
   docker-compose config
   ```

3. **Test connectivity:**
   ```powershell
   docker run --rm --env-file .env cs-mcp-server:test python -c "import requests; print(requests.get('$env:SERVER_URL').status_code)"
   ```

4. **Review documentation:**
   - [README.md](README.md) - Full configuration guide
   - [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md) - Production deployment
   - [.env.example](.env.example) - All environment variables

---

## Best Practices

### Development
- Use `docker-compose up` (foreground) to see logs immediately
- Test configuration changes with `docker-compose config`
- Use `--force-recreate` when changing environment variables

### Production
- Use `docker-compose up -d` (background/daemon mode)
- Set `restart: unless-stopped` in docker-compose.yml
- Monitor logs regularly: `docker-compose logs -f`
- Set up log rotation to prevent disk space issues
- Use health checks to monitor container status

### Security
- Never commit `.env` file to version control
- Use Docker secrets for sensitive data in production
- Run containers as non-root user (already configured)
- Keep Docker Desktop and images updated
- Use SSL/TLS for FileNet connections

### Maintenance
- Regularly update base images: `docker-compose pull`
- Clean up unused resources: `docker system prune`
- Monitor disk space: `docker system df`
- Backup configuration files (`.env`, `docker-compose.yml`)

---

## Quick Reference Commands

```powershell
# Build and test
docker build -t cs-mcp-server:test .
.\test-docker-local.bat

# Start all servers
docker-compose up -d

# View logs
docker-compose logs -f

# Check status
docker ps
docker-compose ps

# Stop all servers
docker-compose down

# Restart specific server
docker-compose restart core-mcp-server

# View resource usage
docker stats

# Clean up
docker-compose down -v
docker system prune -a
```

---

## Next Steps

- **Production Deployment**: See [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md)
- **Kubernetes/OpenShift**: Deployment manifests in DOCKER_DEPLOYMENT.md
- **CI/CD Integration**: GitHub Actions workflows in `.github/workflows/`
- **Monitoring**: Set up Prometheus/Grafana for production monitoring

---

Made with Bob