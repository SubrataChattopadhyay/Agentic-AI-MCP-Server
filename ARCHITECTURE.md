# IBM Content Services MCP Server - Complete Architecture Documentation

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture Components](#architecture-components)
3. [Deployment Architecture](#deployment-architecture)
4. [Network Architecture](#network-architecture)
5. [Authentication Flow](#authentication-flow)
6. [Data Flow](#data-flow)
7. [Configuration Management](#configuration-management)
8. [Security Architecture](#security-architecture)
9. [Testing Architecture](#testing-architecture)
10. [Troubleshooting Guide](#troubleshooting-guide)

---

## System Overview

The IBM Content Services MCP Server provides a standardized Model Context Protocol (MCP) interface that enables AI models to interact with IBM FileNet Content Manager (FNCM). The system is designed with a modular architecture supporting multiple specialized server types and deployment modes.

### Key Features
- **Multi-Server Architecture**: Core, Property Extraction, Legal Hold, AI Document Insight, and Vector Search servers
- **Flexible Deployment**: Standalone, Docker, and HTTP-wrapped modes
- **Protocol Support**: Native MCP over stdio and HTTP REST API
- **Enterprise Integration**: FileNet CPE via GraphQL API
- **AI-Ready**: Resources support for LLM context injection

---

## Architecture Components

### 1. MCP Server Layer

#### Core Components
```
src/cs_mcp_server/
├── mcp_server_main.py          # Main MCP server implementation
├── cache/                       # Metadata caching layer
│   ├── metadata.py             # Cache management
│   └── metadata_loader.py      # Lazy loading logic
├── client/                      # FileNet client layer
│   ├── graphql_client.py       # GraphQL API client
│   ├── ssl_adapter.py          # SSL/TLS handling
│   └── csdeploy/               # Deployment utilities
├── resources/                   # MCP resources implementation
│   ├── documents.py            # Document resources
│   └── dynamic_resources.py    # Dynamic resource loading
├── tools/                       # MCP tools implementation
│   ├── documents.py            # Document management tools
│   ├── folders.py              # Folder operations
│   ├── search.py               # Search capabilities
│   ├── property_extraction.py  # AI property extraction
│   ├── classification.py       # Document classification
│   ├── legal_hold.py           # Legal hold management
│   └── vector_search.py        # Vector search operations
└── utils/                       # Shared utilities
    ├── common.py               # Common functions
    ├── constants.py            # System constants
    └── model/                  # Data models
```

#### Server Types

**1. Core Server (`core-cs-mcp-server`)**
- **Purpose**: Comprehensive document and content management
- **Tools**: 26 tools across document, folder, class, and search operations
- **Resources**: Exposes documents from `/resources` folder
- **Dependencies**: FileNet CPE 5.5.8+, Persistent Text Extract add-on

**2. Property Extraction Server (`property-extraction-and-classification-cs-mcp-server`)**
- **Purpose**: AI-powered document analysis and classification
- **Tools**: 2 specialized tools (property_extraction, list_all_classes)
- **Resources**: Documents from `/resources/Classification` with `CL_` or `PE_` prefix
- **Dependencies**: Core Server, Persistent Text Extract add-on

**3. Legal Hold Server (`legal-hold-cs-mcp-server`)**
- **Purpose**: Legal compliance and hold management
- **Tools**: 6 tools for hold lifecycle management
- **Resources**: Documents from `/resources/LegalHold` with `LH_` prefix
- **Dependencies**: FileNet CPE 5.5.8+

**4. AI Document Insight Server (`ai-document-insight-cs-mcp-server`)**
- **Purpose**: Vector search, summarization, and Q&A
- **Tools**: 6 AI-powered tools using Content Assistant
- **Resources**: Documents from `/resources/AIDocumentInsight` with `DI_` prefix
- **Dependencies**: FileNet CPE 5.7.0 IF003+, Content Assistant add-on, Persistent Text Extract

**5. Vector Search Server (`vector-search-cs-mcp-server`)**
- **Purpose**: Semantic search capabilities
- **Tools**: Vector-based document search
- **Dependencies**: Content Assistant add-on

### 2. HTTP Wrapper Layer

#### HTTP Server Architecture
```
mcp_http_sse_server.py          # SSE-based HTTP server (recommended)
mcp_http_server.py              # Basic HTTP server (legacy)
```

**Purpose**: Exposes MCP servers via HTTP REST API for remote access

**Key Features**:
- FastAPI-based REST endpoints
- Server-Sent Events (SSE) for streaming
- Multi-server orchestration
- Health check endpoints
- Tool discovery and execution

**Endpoints**:
```
GET  /                          # API information
GET  /health                    # Health check
GET  /servers                   # List available servers
GET  /servers/{name}/tools      # List server tools
POST /servers/{name}/tools/{tool} # Execute tool
GET  /servers/{name}/resources  # List resources
```

### 3. Client Layer

#### MCP Client Components
```
mcp_client/
├── mcp_client.py               # Base MCP client
├── connect_docker_servers.py  # Docker connection helper
├── test_http_connection.py    # HTTP endpoint testing
├── test_streamable_connection.py # SSE connection testing
└── list_all_tools.py           # Tool discovery utility
```

#### Document Property Viewer
```
document_property_viewer/
├── app.py                      # Flask web application
├── static/                     # Frontend assets
│   ├── css/style.css
│   └── js/app.js
└── templates/
    └── index.html              # Web UI
```

**Purpose**: Web-based interface for document property viewing and testing

---

## Deployment Architecture

### 1. Docker Deployment

#### Container Architecture
```
Docker Network: mcp-network (bridge)
├── mcp-http-server              # HTTP wrapper (port 8000)
├── core-cs-mcp-server           # Core MCP server
├── ai-document-insight-cs-mcp-server
├── legal-hold-cs-mcp-server
├── property-extraction-cs-mcp-server
└── vector-search-cs-mcp-server
```

#### Docker Compose Configuration
- **File**: `docker-compose-http.yml`
- **Network**: Bridge network for inter-container communication
- **Volumes**: Certificate mounting for SSL/TLS
- **Environment**: Centralized .env configuration
- **Health Checks**: Automated container health monitoring

#### Port Mappings
```
8000:8000  # HTTP server (exposed to host)
Internal:  # MCP servers (container-only access)
```

### 2. Standalone Deployment

**Direct Execution**:
```bash
uvx --from /path/to/server core-cs-mcp-server
```

**Use Cases**:
- Local development
- Claude Desktop integration
- Direct MCP client connections

### 3. Remote Deployment

**HTTP-based Access**:
- Clients connect via HTTP REST API
- Supports remote AI agents
- Cross-platform compatibility

---

## Network Architecture

### Communication Flows

#### 1. Docker Internal Communication
```
Client Request → HTTP Server (8000)
    ↓
HTTP Server → MCP Server (stdio)
    ↓
MCP Server → FileNet CPE (GraphQL)
    ↓
Response Flow (reverse)
```

#### 2. External Access Pattern
```
External Client → localhost:8000 (Docker port mapping)
    ↓
Docker Bridge Network
    ↓
mcp-http-server container
    ↓
Internal MCP servers
    ↓
FileNet CPE (external)
```

### Network Configuration

**Docker Network**:
- Type: Bridge
- Name: mcp-network
- Isolation: Container-to-container communication
- DNS: Automatic service discovery

**Port Binding**:
- Host: 0.0.0.0:8000
- Container: 8000
- Protocol: HTTP/1.1 with SSE support

**Firewall Considerations**:
- Outbound: HTTPS to FileNet CPE (443)
- Inbound: HTTP on port 8000 (if remote access needed)
- Certificate validation: SSL/TLS required

---

## Authentication Flow

### 1. Basic Authentication
```
Client → MCP Server
    ↓
Username/Password → GraphQL API
    ↓
Session Token ← GraphQL API
    ↓
Authenticated Requests
```

### 2. OAuth Authentication
```
Client → MCP Server
    ↓
Client Credentials → OAuth Server
    ↓
Access Token ← OAuth Server
    ↓
Token → GraphQL API
    ↓
Authenticated Requests
```

### 3. Zen/IAM Authentication (Cloud Pak)
```
Client → MCP Server
    ↓
User/Password → IAM Server
    ↓
IAM Token ← IAM Server
    ↓
IAM Token → Zen Exchange
    ↓
Zen Token ← Zen Exchange
    ↓
Zen Token → GraphQL API
    ↓
Authenticated Requests
```

### Token Management
- **Refresh Interval**: Configurable (default: 1800s)
- **Caching**: In-memory token storage
- **Expiration**: Automatic refresh before expiry
- **SSL/TLS**: Certificate validation for all endpoints

---

## Data Flow

### Document Retrieval Flow
```
1. AI Agent Request
   ↓
2. MCP Tool Call (get_document_properties)
   ↓
3. GraphQL Query Construction
   ↓
4. FileNet CPE Query
   ↓
5. Document Metadata Retrieval
   ↓
6. Response Formatting
   ↓
7. MCP Response to Agent
```

### Document Creation Flow
```
1. AI Agent Request
   ↓
2. Class Determination (determine_class)
   ↓
3. Property Schema Retrieval (get_class_property_descriptions)
   ↓
4. Document Creation (create_document)
   ↓
5. Content Upload (if files provided)
   ↓
6. GraphQL Mutation
   ↓
7. FileNet CPE Processing
   ↓
8. Document ID Response
```

### Search Flow
```
1. Search Request
   ↓
2. Property Schema Discovery (get_searchable_property_descriptions)
   ↓
3. Query Construction
   ↓
4. Search Execution (document_search/repository_object_search)
   ↓
5. Result Ranking
   ↓
6. Formatted Results
```

### Resource Loading Flow
```
1. Server Startup
   ↓
2. Resource Folder Discovery (RESOURCES_FOLDER)
   ↓
3. Document Enumeration
   ↓
4. Prefix Validation (if enabled)
   ↓
5. Text Extract Retrieval
   ↓
6. Resource Registration
   ↓
7. Available to LLM Context
```

---

## Configuration Management

### Environment Variables Hierarchy

#### Required Configuration
```
SERVER_URL          # FileNet GraphQL endpoint
USERNAME            # Authentication username
PASSWORD            # Authentication password
OBJECT_STORE        # Target object store
```

#### SSL/TLS Configuration
```
SSL_ENABLED         # GraphQL SSL (true|path|false)
TOKEN_SSL_ENABLED   # OAuth SSL (true|path|false)
ZENIAM_ZEN_SSL_ENABLED    # Zen SSL
ZENIAM_IAM_SSL_ENABLED    # IAM SSL
```

#### Performance Tuning
```
REQUEST_TIMEOUT     # Request timeout (default: 30.0s)
POOL_CONNECTIONS    # Connection pool size (default: 100)
POOL_MAXSIZE        # Max pool size (default: 100)
TOKEN_REFRESH       # Token refresh interval (default: 1800s)
```

#### Resources Configuration
```
RESOURCES_FOLDER              # Resource folder path
RESOURCES_PREFIX_VALIDATION   # Validation mode (strict|warn|off)
```

#### Logging
```
LOG_LEVEL           # Logging level (DEBUG|INFO|WARNING|ERROR|CRITICAL)
```

### Configuration Files

**Docker Environment**:
- `.env` - Main configuration file
- `docker-compose-http.yml` - Docker orchestration
- Certificate files mounted as volumes

**Client Configuration**:
- `claude_desktop_config.json` - Claude Desktop
- Watson Orchestrate UI - Connection variables
- Custom client configurations

---

## Security Architecture

### 1. Authentication Security
- **Credential Storage**: Environment variables only
- **Token Management**: In-memory, automatic refresh
- **SSL/TLS**: Enforced for production
- **Certificate Validation**: Configurable per endpoint

### 2. Network Security
- **Container Isolation**: Docker bridge network
- **Port Exposure**: Minimal (only HTTP server)
- **Internal Communication**: stdio pipes (no network)
- **Firewall**: Outbound HTTPS only

### 3. Access Control
- **FileNet Permissions**: Enforced at CPE level
- **Resource Folders**: Admin-only write access
- **MCP Tools**: Permission-aware operations
- **Audit Trail**: FileNet audit logs

### 4. Data Security
- **In-Transit**: TLS encryption
- **At-Rest**: FileNet storage encryption
- **Credentials**: Never logged or exposed
- **Content**: Temporary processing only

---

## Testing Architecture

### Test Components

#### 1. Backend Tests
```
test_files/
├── test_backend_http.py        # HTTP endpoint testing
├── test_document_backend.py    # Document operations
├── test_document_guid.py       # GUID-based retrieval
├── test_filenet_auth.py        # Authentication testing
└── test_local_mcp_server.py    # Local server testing
```

#### 2. Client Tests
```
mcp_client/
├── test_http_connection.py     # HTTP connectivity
├── test_streamable_connection.py # SSE testing
├── test_docker.bat             # Docker integration
└── list_all_tools.py           # Tool discovery
```

#### 3. Integration Tests
```
test_guid.py                    # End-to-end GUID test
test_dev_document.py            # DEV environment test
deploy_and_test.bat             # Deployment validation
```

### Test Data
- **GUID**: `{809D259E-0000-CF1D-AA15-CE74C43C95C5}`
- **Object Store**: GEJS-MEALA-OS
- **Environment**: DEV (cpd-ejsentdemo)

---

## Troubleshooting Guide

### Common Issues

#### 1. HTTP Timeout Issues
**Symptoms**: Requests to localhost:8000 timeout
**Causes**:
- Docker container not running
- Port binding failure
- Network connectivity issues
- Server process not listening

**Diagnosis**:
```bash
# Check container status
docker ps -a

# Check container logs
docker logs mcp-http-server

# Test port binding
netstat -an | findstr 8000

# Test endpoint
curl http://localhost:8000/health
```

#### 2. Authentication Failures
**Symptoms**: 401/403 errors, "Invalid credentials"
**Causes**:
- Incorrect credentials in .env
- Token expiration
- SSL certificate issues
- Network connectivity to FileNet

**Diagnosis**:
- Verify .env credentials
- Check SSL_ENABLED configuration
- Test FileNet connectivity
- Review server logs

#### 3. Resource Loading Issues
**Symptoms**: Resources not appearing in MCP clients
**Causes**:
- Incorrect RESOURCES_FOLDER path
- Prefix validation failures
- Missing Persistent Text Extract add-on
- Permission issues

**Diagnosis**:
- Check RESOURCES_FOLDER configuration
- Review prefix validation mode
- Verify add-on installation
- Check folder permissions

#### 4. Docker Container Issues
**Symptoms**: Container exits immediately
**Causes**:
- Missing environment variables
- Invalid configuration
- Port conflicts
- Volume mount failures

**Diagnosis**:
```bash
# Check container logs
docker logs mcp-http-server

# Inspect container
docker inspect mcp-http-server

# Check environment
docker exec mcp-http-server env
```

### Diagnostic Commands

```bash
# Docker Status
docker-compose -f docker-compose-http.yml ps
docker-compose -f docker-compose-http.yml logs

# Network Testing
curl http://localhost:8000/health
curl http://localhost:8000/servers

# Container Shell Access
docker exec -it mcp-http-server /bin/bash

# Environment Verification
docker exec mcp-http-server env | grep SERVER_URL
```

---

## Performance Considerations

### Optimization Strategies

1. **Connection Pooling**
   - Configure POOL_CONNECTIONS and POOL_MAXSIZE
   - Balance between memory and performance

2. **Token Caching**
   - Adjust TOKEN_REFRESH interval
   - Minimize authentication overhead

3. **Resource Loading**
   - Use prefix validation to limit resources
   - Organize resources by server type

4. **Request Timeouts**
   - Adjust REQUEST_TIMEOUT for large operations
   - Consider network latency

### Scaling Considerations

1. **Horizontal Scaling**
   - Deploy multiple HTTP server instances
   - Load balance across containers

2. **Vertical Scaling**
   - Increase container resources
   - Optimize connection pool sizes

3. **Caching**
   - Metadata caching layer
   - Resource content caching

---

## Maintenance and Operations

### Regular Maintenance

1. **Log Rotation**
   - Monitor container logs
   - Implement log rotation policies

2. **Certificate Updates**
   - Renew SSL certificates
   - Update volume mounts

3. **Dependency Updates**
   - Update Python packages
   - Rebuild Docker images

4. **Configuration Reviews**
   - Audit environment variables
   - Review security settings

### Monitoring

1. **Health Checks**
   - Docker health check endpoint
   - Regular /health polling

2. **Performance Metrics**
   - Request latency
   - Error rates
   - Resource utilization

3. **Audit Logs**
   - FileNet audit trail
   - Application logs
   - Access logs

---

## Future Enhancements

### Planned Features

1. **Enhanced Caching**
   - Persistent cache layer
   - Distributed caching

2. **Advanced Security**
   - OAuth 2.0 PKCE flow
   - Certificate-based authentication

3. **Monitoring Integration**
   - Prometheus metrics
   - Grafana dashboards

4. **High Availability**
   - Multi-instance deployment
   - Failover mechanisms

---

## Appendix

### A. Environment Variables Reference

See [Configuration Management](#configuration-management) section for complete list.

### B. API Endpoints Reference

See [HTTP Wrapper Layer](#http-wrapper-layer) section for endpoint details.

### C. Tool Reference

See README.md for complete tool documentation.

### D. Deployment Guides

- [Docker Deployment Guide](DOCKER_DEPLOYMENT.md)
- [Configuration Guide](CONFIGURATION_GUIDE.md)
- [HTTP Endpoint Guide](HTTP_ENDPOINT_GUIDE.md)

---

**Document Version**: 1.0  
**Last Updated**: 2026-05-19  
**Maintained By**: IBM Content Services MCP Server Team