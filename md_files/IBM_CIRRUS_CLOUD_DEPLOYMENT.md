# IBM Cirrus Cloud Deployment Guide

This guide explains how to deploy MCP servers to IBM Cirrus Cloud and configure Bob to connect via HTTP.

## Deployment Architecture

### Local Development (Current Setup)
- **Protocol:** stdio via Docker exec
- **Configuration:** [`.bob/mcp.json`](.bob/mcp.json) with Docker commands
- **Servers:** 5 stdio MCP servers in Docker containers

### IBM Cirrus Cloud Deployment
- **Protocol:** HTTP REST API
- **Configuration:** Bob connects to remote HTTP endpoint
- **Servers:** MCP servers exposed via HTTP wrapper

## Step 1: Build and Push Docker Images

### 1.1 Build Images
```powershell
cd ibm-content-services-mcp-server-main

# Build all images
docker-compose -f docker-compose-http.yml build

# Tag images for IBM Cloud Container Registry
$REGISTRY="us.icr.io/your-namespace"
docker tag ibm-content-services-mcp-server-main-core-mcp-server:latest $REGISTRY/core-cs-mcp-server:latest
docker tag ibm-content-services-mcp-server-main-ai-document-insight-mcp-server:latest $REGISTRY/ai-document-insight-cs-mcp-server:latest
docker tag ibm-content-services-mcp-server-main-legal-hold-mcp-server:latest $REGISTRY/legal-hold-cs-mcp-server:latest
docker tag ibm-content-services-mcp-server-main-property-extraction-mcp-server:latest $REGISTRY/property-extraction-cs-mcp-server:latest
docker tag ibm-content-services-mcp-server-main-vector-search-mcp-server:latest $REGISTRY/vector-search-cs-mcp-server:latest
docker tag ibm-content-services-mcp-server-main-mcp-http-server:latest $REGISTRY/mcp-http-server:latest
```

### 1.2 Push to Registry
```powershell
# Login to IBM Cloud Container Registry
ibmcloud cr login

# Push images
docker push $REGISTRY/core-cs-mcp-server:latest
docker push $REGISTRY/ai-document-insight-cs-mcp-server:latest
docker push $REGISTRY/legal-hold-cs-mcp-server:latest
docker push $REGISTRY/property-extraction-cs-mcp-server:latest
docker push $REGISTRY/vector-search-cs-mcp-server:latest
docker push $REGISTRY/mcp-http-server:latest
```

## Step 2: Deploy to IBM Cirrus Cloud

### 2.1 Create Kubernetes Deployment

Create `k8s-deployment.yaml`:

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: mcp-servers

---
apiVersion: v1
kind: ConfigMap
metadata:
  name: mcp-config
  namespace: mcp-servers
data:
  SERVER_URL: "https://your-filenet-server/content-services-graphql/graphql"
  OBJECT_STORE: "GEJS-MEALA-OS"
  SSL_ENABLED: "true"
  LOG_LEVEL: "INFO"

---
apiVersion: v1
kind: Secret
metadata:
  name: mcp-credentials
  namespace: mcp-servers
type: Opaque
stringData:
  USERNAME: "your-username"
  PASSWORD: "your-password"

---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: core-mcp-server
  namespace: mcp-servers
spec:
  replicas: 1
  selector:
    matchLabels:
      app: core-mcp-server
  template:
    metadata:
      labels:
        app: core-mcp-server
    spec:
      containers:
      - name: core-mcp-server
        image: us.icr.io/your-namespace/core-cs-mcp-server:latest
        envFrom:
        - configMapRef:
            name: mcp-config
        - secretRef:
            name: mcp-credentials
        ports:
        - containerPort: 8080

---
# Repeat similar deployments for other servers:
# - ai-document-insight-mcp-server
# - legal-hold-mcp-server
# - property-extraction-mcp-server
# - vector-search-mcp-server

---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mcp-http-server
  namespace: mcp-servers
spec:
  replicas: 1
  selector:
    matchLabels:
      app: mcp-http-server
  template:
    metadata:
      labels:
        app: mcp-http-server
    spec:
      containers:
      - name: mcp-http-server
        image: us.icr.io/your-namespace/mcp-http-server:latest
        envFrom:
        - configMapRef:
            name: mcp-config
        - secretRef:
            name: mcp-credentials
        ports:
        - containerPort: 8000

---
apiVersion: v1
kind: Service
metadata:
  name: mcp-http-service
  namespace: mcp-servers
spec:
  type: LoadBalancer
  selector:
    app: mcp-http-server
  ports:
  - port: 80
    targetPort: 8000
    protocol: TCP
```

### 2.2 Deploy to Cluster
```bash
kubectl apply -f k8s-deployment.yaml

# Get external IP
kubectl get service mcp-http-service -n mcp-servers
```

## Step 3: Configure Bob for Remote Connection

### 3.1 Update `.bob/mcp.json`

Once deployed, update your Bob configuration:

```json
{
  "mcpServers": {
    "filenet-cloud-http": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-http",
        "http://your-cirrus-cloud-ip/servers/core"
      ],
      "disabled": false,
      "alwaysAllow": []
    }
  }
}
```

Replace `your-cirrus-cloud-ip` with the external IP from Step 2.2.

## Step 4: Test Connection

### 4.1 Test HTTP Endpoint
```powershell
# Test health endpoint
curl http://your-cirrus-cloud-ip/health

# List available servers
curl http://your-cirrus-cloud-ip/servers

# List tools for core server
curl http://your-cirrus-cloud-ip/servers/core/tools
```

### 4.2 Test with Bob
1. Restart VS Code/Bob
2. Bob should connect to the remote HTTP server
3. Test: `@bob Can you list all available MCP tools?`

## Alternative: Direct stdio Connection (Simpler)

If HTTP wrapper is complex, you can expose stdio servers directly:

### Option A: SSH Tunnel
```powershell
# Create SSH tunnel to remote Docker host
ssh -L 2375:localhost:2375 user@cirrus-cloud-host

# Update .bob/mcp.json to use remote Docker
{
  "mcpServers": {
    "filenet-remote-core": {
      "command": "docker",
      "args": [
        "-H", "tcp://localhost:2375",
        "exec", "-i",
        "core-cs-mcp-server",
        "core-cs-mcp-server"
      ],
      "disabled": false
    }
  }
}
```

### Option B: Direct Container Access
```json
{
  "mcpServers": {
    "filenet-cloud-core": {
      "command": "ssh",
      "args": [
        "user@cirrus-cloud-host",
        "docker", "exec", "-i",
        "core-cs-mcp-server",
        "core-cs-mcp-server"
      ],
      "disabled": false
    }
  }
}
```

## Current Status

### ✅ Working Locally
- 5 stdio MCP servers running in Docker
- Bob connects via `docker exec -i`
- All 25 tools available in core server

### 🔧 For Cloud Deployment
1. **HTTP Server Issues:** The HTTP wrapper needs environment variables passed to spawned MCP servers
2. **Recommended Approach:** Use SSH tunnel or direct Docker access (simpler and more reliable)
3. **Alternative:** Fix HTTP server to properly pass environment to child processes

## Recommended Next Steps

1. **For Quick Cloud Access:** Use SSH tunnel approach (Option A above)
2. **For Production:** Set up proper Kubernetes deployment with ingress
3. **For HTTP API:** Fix `mcp_http_server.py` to pass environment variables to spawned servers

## Files Modified

- [`Dockerfile`](ibm-content-services-mcp-server-main/Dockerfile) - Added mcp_http_server.py
- [`pyproject.toml`](ibm-content-services-mcp-server-main/pyproject.toml) - Added FastAPI and uvicorn dependencies
- [`.bob/mcp.json`](.bob/mcp.json) - Updated with both local and remote configurations

## Related Documentation

- [`CORE_MCP_SERVER_TOOLS.md`](CORE_MCP_SERVER_TOOLS.md) - Complete tools list
- [`TERMINAL_COMMANDS_REFERENCE.md`](TERMINAL_COMMANDS_REFERENCE.md) - Docker commands
- [`MCP_SERVER_FIX_SUMMARY.md`](MCP_SERVER_FIX_SUMMARY.md) - Server fixes