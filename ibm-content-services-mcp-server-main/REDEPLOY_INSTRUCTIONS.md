# Redeploy Instructions - Updated Configuration

Your `.env` file has been updated with the correct server URL and username.

## ✅ Updated Configuration

```env
SERVER_URL=https://cpd-ejsentdemo.ibmejsentdemo-a77d60340023a6bc6f520169685a0756-0000.us-south.containers.appdomain.cloud/content-services-graphql/graphql
USERNAME=subrata_c@in.ibm.com
```

## ⚠️ Action Required

You still need to update these values in the `.env` file:

1. **PASSWORD** - Your actual password
2. **OBJECT_STORE** - Your Object Store name (e.g., "OS1", "TargetOS", etc.)

## 📝 Edit .env File

```powershell
# Open .env file in VS Code
code ibm-content-services-mcp-server-main\.env

# Or use notepad
notepad ibm-content-services-mcp-server-main\.env
```

Update these lines:
```env
PASSWORD=your_actual_password_here
OBJECT_STORE=your_actual_objectstore_name
```

## 🚀 Redeploy All Servers

After updating PASSWORD and OBJECT_STORE, run these commands:

### Step 1: Stop All Running Containers

```powershell
cd ibm-content-services-mcp-server-main

# Stop all containers
docker-compose down
```

### Step 2: Rebuild Docker Image (Optional but Recommended)

```powershell
# Rebuild with updated configuration
docker build -t cs-mcp-server:test .
```

### Step 3: Start All Servers with New Configuration

```powershell
# Start all 5 MCP servers with updated .env
docker-compose up -d
```

### Step 4: Verify Deployment

```powershell
# Check if containers are running
docker-compose ps

# View logs to verify connection
docker-compose logs -f
```

## 🔍 What to Look For in Logs

**✅ Success Indicators:**
```
INFO - Successfully connected to FileNet
INFO - Authenticated as: subrata_c@in.ibm.com
INFO - Object Store: [your_object_store_name]
INFO - Tools registered successfully
```

**❌ If You See Errors:**

| Error | Cause | Solution |
|-------|-------|----------|
| `401 Unauthorized` | Wrong password | Update PASSWORD in .env |
| `Object Store not found` | Wrong Object Store name | Update OBJECT_STORE in .env |
| `SSL: CERTIFICATE_VERIFY_FAILED` | SSL certificate issue | Set `SSL_ENABLED=false` in .env |
| `Connection timeout` | Network/firewall issue | Check VPN connection |

## 🔄 Quick Redeploy Commands

```powershell
# Navigate to project directory
cd c:\Bob_Projects_2026\FILENET_MCP_SERVER_MAY_2026\ibm-content-services-mcp-server-main

# Stop existing containers
docker-compose down

# Start with new configuration (no rebuild needed if only .env changed)
docker-compose up -d

# View logs
docker-compose logs -f

# Or view specific server logs
docker-compose logs -f core-mcp-server
docker-compose logs -f ai-document-insight-mcp-server
```

## 📊 Monitor Running Containers

```powershell
# Check status of all containers
docker-compose ps

# View resource usage
docker stats

# Check specific container
docker logs core-cs-mcp-server --tail 50
```

## 🛑 Stop Servers

```powershell
# Stop all servers
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

## 🔧 Troubleshooting

### If Containers Keep Restarting

```powershell
# Check logs for errors
docker-compose logs --tail=100

# Check specific container
docker logs core-cs-mcp-server
```

### If Configuration Not Applied

```powershell
# Force recreate containers with new config
docker-compose up -d --force-recreate

# Or rebuild and recreate
docker-compose up -d --build --force-recreate
```

### Verify Environment Variables Loaded

```powershell
# Check if SERVER_URL is loaded correctly
docker exec core-cs-mcp-server env | Select-String "SERVER_URL"

# Check all environment variables
docker exec core-cs-mcp-server env
```

## 📋 Complete Deployment Checklist

- [ ] Updated PASSWORD in .env file
- [ ] Updated OBJECT_STORE in .env file
- [ ] Stopped existing containers: `docker-compose down`
- [ ] Started new containers: `docker-compose up -d`
- [ ] Verified containers are running: `docker-compose ps`
- [ ] Checked logs for successful connection: `docker-compose logs -f`
- [ ] Confirmed no errors in logs

## 🎯 Next Steps After Successful Deployment

Once all servers are running successfully:

1. **Test MCP Tools** - Use the servers with your MCP client (Claude, Bob, etc.)
2. **Monitor Performance** - Check `docker stats` for resource usage
3. **Set Up Monitoring** - Consider Prometheus/Grafana for production
4. **Configure Backups** - Back up your .env file securely
5. **Review Logs Regularly** - `docker-compose logs -f`

## 📞 Need Help?

- **Configuration Issues**: See [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md)
- **Docker Issues**: See [DOCKER_TROUBLESHOOTING_CHECKLIST.md](DOCKER_TROUBLESHOOTING_CHECKLIST.md)
- **Deployment Guide**: See [DOCKER_DESKTOP_GUIDE.md](DOCKER_DESKTOP_GUIDE.md)

---

Made with Bob