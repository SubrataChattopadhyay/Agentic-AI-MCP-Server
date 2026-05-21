# Next Steps - Docker Deployment

Your Docker environment is now configured and ready to test!

## ✅ What's Been Set Up

1. **Dockerfile** - Production-ready multi-stage build
2. **docker-compose.yml** - All 5 MCP servers configured
3. **.env** - Configured with your FileNet credentials from mcp.json
4. **Testing scripts** - Automated test scripts for Windows and Linux
5. **Makefile** - Convenient commands for all operations
6. **Documentation** - Complete deployment guides

## 🚀 Quick Test (Choose One Method)

### Method 1: Using Test Script

**Windows:**
```cmd
cd ibm-content-services-mcp-server-main
test-docker-local.bat
```

**Linux/Mac:**
```bash
cd ibm-content-services-mcp-server-main
chmod +x test-docker-local.sh
./test-docker-local.sh
```

### Method 2: Using Make

```bash
cd ibm-content-services-mcp-server-main
make test
```

### Method 3: Manual Docker Commands

```bash
cd ibm-content-services-mcp-server-main

# Build image
docker build -t cs-mcp-server:latest .

# Test Core Server (run for 10 seconds)
docker run --rm --env-file .env cs-mcp-server:latest core-cs-mcp-server
```

## 📦 Run All Servers

Once testing is successful, start all 5 servers:

```bash
cd ibm-content-services-mcp-server-main
docker-compose up -d
```

Check status:
```bash
docker-compose ps
```

View logs:
```bash
docker-compose logs -f
```

Stop servers:
```bash
docker-compose down
```

## 🔍 Verify Connection

After starting servers, verify they can connect to FileNet:

```bash
# Check Core Server logs
docker-compose logs core-mcp-server | grep -i "initialized\|error"

# Check all servers
docker-compose logs | grep -i "error"
```

You should see initialization messages without errors.

## 📊 Available Servers

Your deployment includes:

1. **core-mcp-server** - Document and content management (26 tools)
2. **ai-document-insight-mcp-server** - AI-powered search and analysis (6 tools)
3. **legal-hold-mcp-server** - Legal compliance management (6 tools)
4. **property-extraction-mcp-server** - Document property extraction (2 tools)
5. **vector-search-mcp-server** - Semantic search capabilities

## 🌐 Production Deployment Options

### Option 1: OpenShift

See [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md) section "Deploy to OpenShift"

Key steps:
1. Push image to registry
2. Create namespace and secrets
3. Apply deployment manifests
4. Monitor with `oc logs`

### Option 2: IBM Cloud (Cirrus)

See [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md) section "Deploy to IBM Cloud"

Key steps:
1. Login to IBM Cloud
2. Push to IBM Container Registry
3. Deploy to Kubernetes cluster
4. Configure secrets and services

### Option 3: Other Kubernetes

Use the OpenShift manifests as a template, adjusting for your K8s environment.

## 🛠️ Useful Commands

```bash
# Build image
make build

# Test all servers
make test

# Run individual server
make run-core
make run-ai
make run-legal
make run-property
make run-vector

# Start all with docker-compose
make up

# View logs
make logs

# Stop all
make down

# Clean up
make clean
```

## 📝 Configuration

Your current configuration (from .env):
- **Server**: cpd-ejsentdemo.ibmejsentdemo-a77d60340023a6bc6f520169685a0756-0000.us-south.containers.appdomain.cloud
- **Object Store**: GEJS-MEALA-OS
- **Username**: subrata_c@in.ibm.com
- **SSL**: Enabled

To modify configuration, edit `.env` file.

## 🔒 Security Notes

⚠️ **Important**: The `.env` file contains sensitive credentials!

- Never commit `.env` to version control
- For production, use Kubernetes/OpenShift secrets
- Consider using external secret managers (Vault, etc.)
- The `.gitignore` already excludes `.env` files

## 📚 Documentation

- **Quick Start**: [DOCKER_QUICKSTART.md](DOCKER_QUICKSTART.md)
- **Full Deployment Guide**: [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md)
- **Project README**: [README.md](README.md)
- **AI Assistant Guide**: [../AGENTS.md](../AGENTS.md)

## 🐛 Troubleshooting

### Build Fails
```bash
# Clean and rebuild
docker-compose down -v
docker system prune -f
docker build --no-cache -t cs-mcp-server:latest .
```

### Connection Issues
- Verify SERVER_URL is accessible from your network
- Check SSL_ENABLED setting
- Ensure firewall allows connection
- Test credentials with FileNet directly

### Container Won't Start
```bash
# Check logs
docker logs <container-name>

# Inspect container
docker inspect <container-name>

# Check environment variables
docker exec <container-name> env
```

## 📞 Support

For issues:
1. Check logs: `docker-compose logs -f`
2. Review [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md) troubleshooting section
3. Verify credentials in `.env`
4. Check network connectivity to FileNet server

## ✨ What's Next?

1. **Test locally** - Run `make test` or `test-docker-local.bat`
2. **Verify connection** - Check logs for successful initialization
3. **Run all servers** - Use `docker-compose up -d`
4. **Plan production** - Review DOCKER_DEPLOYMENT.md for your target platform
5. **Deploy** - Follow OpenShift or IBM Cloud deployment steps

---

**Ready to start?** Run `make test` or `test-docker-local.bat` now!