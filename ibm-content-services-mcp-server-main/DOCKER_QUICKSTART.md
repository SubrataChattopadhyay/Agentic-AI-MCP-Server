# Docker Quick Start Guide

Get the IBM Content Services MCP Server running in Docker in 5 minutes.

## Prerequisites

- Docker 20.10+ and Docker Compose 2.0+
- Access to FileNet Content Platform Engine with GraphQL API
- Your FileNet connection credentials

## Quick Start (3 Steps)

### 1. Configure Environment

```bash
cd ibm-content-services-mcp-server-main
cp .env.example .env
```

Edit `.env` with your FileNet credentials:
```bash
SERVER_URL=https://your-graphql-server/content-services-graphql/graphql
USERNAME=your_username
PASSWORD=your_password
OBJECT_STORE=your_object_store
```

### 2. Build and Test

**Linux/Mac:**
```bash
chmod +x test-docker-local.sh
./test-docker-local.sh
```

**Windows:**
```cmd
test-docker-local.bat
```

**Or use Make:**
```bash
make test
```

### 3. Run All Servers

```bash
docker-compose up -d
```

View logs:
```bash
docker-compose logs -f
```

Stop servers:
```bash
docker-compose down
```

## Available Servers

The Docker setup includes all 5 MCP servers:

1. **Core Server** - Document and content management
2. **AI Document Insight** - AI-powered search and analysis
3. **Legal Hold** - Legal compliance management
4. **Property Extraction** - Document property extraction
5. **Vector Search** - Semantic search capabilities

## Run Individual Server

```bash
# Core Server
docker run --rm --env-file .env cs-mcp-server:latest core-cs-mcp-server

# AI Document Insight
docker run --rm --env-file .env cs-mcp-server:latest ai-document-insight-cs-mcp-server

# Legal Hold
docker run --rm --env-file .env cs-mcp-server:latest legal-hold-cs-mcp-server

# Property Extraction
docker run --rm --env-file .env cs-mcp-server:latest property-extraction-and-classification-cs-mcp-server

# Vector Search
docker run --rm --env-file .env cs-mcp-server:latest vector-search-cs-mcp-server
```

## Using Make Commands

```bash
make help           # Show all available commands
make build          # Build Docker image
make test           # Test all servers
make run-core       # Run Core server
make run-ai         # Run AI server
make up             # Start all with docker-compose
make down           # Stop all servers
make logs           # View logs
make clean          # Clean up Docker resources
```

## Verify Connection

After starting servers, check logs for successful connection:

```bash
docker-compose logs core-mcp-server | grep -i "connection\|error"
```

You should see initialization messages without errors.

## Troubleshooting

### Connection Failed
- Verify `SERVER_URL` is correct and accessible
- Check `SSL_ENABLED` setting matches your server
- Ensure firewall allows connection to FileNet server

### Authentication Failed
- Double-check `USERNAME` and `PASSWORD`
- Verify `OBJECT_STORE` name is correct
- Check if OAuth or Zen/IAM configuration is needed

### Container Won't Start
```bash
# Check container logs
docker logs <container-name>

# Check if port is already in use
docker ps -a

# Rebuild image
docker-compose build --no-cache
```

## Next Steps

- **Production Deployment**: See [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md)
- **OpenShift/Kubernetes**: Deployment manifests in DOCKER_DEPLOYMENT.md
- **IBM Cloud**: Instructions for Cirrus deployment in DOCKER_DEPLOYMENT.md
- **Configuration**: Full environment variables in [.env.example](.env.example)

## Support

- Check logs: `docker-compose logs -f`
- Review [README.md](README.md) for detailed configuration
- See [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md) for advanced deployment