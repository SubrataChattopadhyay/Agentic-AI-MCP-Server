# Configuration Guide - Setting Up Your .env File

## ✅ Success! Docker is Working

Your Docker build succeeded and the container is running! The error you're seeing is expected because you need to configure your actual FileNet server details.

## Current Status

**Error Message Explained:**
```
Failed to resolve 'your-graphql-server'
```

This means the `.env` file still has placeholder values. You need to replace them with your actual FileNet Content Platform Engine details.

---

## 📝 Step-by-Step Configuration

### Step 1: Locate Your .env File

The file is already created at:
```
c:\Bob_Projects_2026\FILENET_MCP_SERVER_MAY_2026\ibm-content-services-mcp-server-main\.env
```

### Step 2: Gather Required Information

You need these details from your FileNet administrator:

| Setting | Description | Example |
|---------|-------------|---------|
| **SERVER_URL** | FileNet GraphQL API endpoint | `https://filenet.company.com/content-services-graphql/graphql` |
| **USERNAME** | FileNet username | `admin` or `P8Admin` |
| **PASSWORD** | FileNet password | Your password |
| **OBJECT_STORE** | Object Store name | `OS1` or `TargetOS` |

### Step 3: Edit the .env File

Open the `.env` file in a text editor and replace the placeholder values:

**Before (Current - Placeholders):**
```env
SERVER_URL=https://your-graphql-server/content-services-graphql/graphql
USERNAME=your_username
PASSWORD=your_password
OBJECT_STORE=your_object_store
```

**After (Your Actual Values):**
```env
SERVER_URL=https://your-actual-server.com/content-services-graphql/graphql
USERNAME=your_actual_username
PASSWORD=your_actual_password
OBJECT_STORE=your_actual_objectstore
```

### Step 4: Configure SSL Settings

**Option A - Use SSL (Recommended for Production):**
```env
SSL_ENABLED=true
TOKEN_SSL_ENABLED=true
```

**Option B - Disable SSL (Testing/Development Only):**
```env
SSL_ENABLED=false
TOKEN_SSL_ENABLED=false
```

**Option C - Use Custom Certificate:**
```env
SSL_ENABLED=/path/to/your/certificate.pem
TOKEN_SSL_ENABLED=/path/to/your/certificate.pem
```

---

## 🔍 Finding Your FileNet Server Details

### Method 1: Check FileNet Administration Console

1. Open FileNet Administration Console (ACCE)
2. The URL typically looks like: `https://server:port/acce`
3. The GraphQL endpoint is usually: `https://server:port/content-services-graphql/graphql`

### Method 2: Ask Your FileNet Administrator

Contact your FileNet administrator and request:
- GraphQL API endpoint URL
- Username and password for API access
- Object Store name
- SSL certificate (if using custom SSL)

### Method 3: Check Existing Configuration

If you have other applications connecting to FileNet, check their configuration files for:
- Connection URLs
- Object Store names
- Authentication details

---

## 📋 Complete .env File Example

Here's a complete example with common settings:

```env
# IBM Content Services MCP Server Configuration

# Required: FileNet Content Services GraphQL API Configuration
SERVER_URL=https://filenet.mycompany.com/content-services-graphql/graphql
USERNAME=P8Admin
PASSWORD=MySecurePassword123
OBJECT_STORE=TargetOS

# SSL Configuration
SSL_ENABLED=true
TOKEN_SSL_ENABLED=true

# Optional: Performance and Logging Configuration
LOG_LEVEL=INFO
REQUEST_TIMEOUT=30.0
POOL_CONNECTIONS=100
POOL_MAXSIZE=100
TOKEN_REFRESH=1800

# Optional: Resources Configuration (per server type)
RESOURCES_FOLDER_CORE=/resources
RESOURCES_FOLDER_AI=/resources/AIDocumentInsight
RESOURCES_FOLDER_LH=/resources/LegalHold
RESOURCES_FOLDER_PE=/resources/Classification
RESOURCES_PREFIX_VALIDATION=warn
```

---

## 🧪 Testing Your Configuration

### Step 1: Save Your Changes

After editing `.env`, save the file.

### Step 2: Rebuild and Test

```powershell
cd ibm-content-services-mcp-server-main

# Stop any running containers
docker-compose down

# Rebuild with new configuration
docker build -t cs-mcp-server:test .

# Test the connection
.\test-docker-local.bat
```

### Step 3: Check the Logs

Look for these success indicators:

**✅ Good Signs:**
```
INFO - Successfully connected to FileNet
INFO - Authenticated as: your_username
INFO - Object Store: your_object_store
INFO - Tools registered successfully
```

**❌ Common Errors and Solutions:**

| Error | Cause | Solution |
|-------|-------|----------|
| `Failed to resolve 'your-graphql-server'` | Placeholder URL still in use | Replace with actual server URL |
| `401 Unauthorized` | Wrong username/password | Verify credentials |
| `404 Not Found` | Wrong URL path | Check GraphQL endpoint path |
| `SSL: CERTIFICATE_VERIFY_FAILED` | SSL certificate issue | Set `SSL_ENABLED=false` for testing |
| `Connection refused` | Server not accessible | Check firewall, VPN, network |
| `Object Store not found` | Wrong Object Store name | Verify Object Store name with admin |

---

## 🔐 Advanced Authentication Options

### OAuth Authentication

If your FileNet uses OAuth:

```env
# Uncomment and configure these lines
TOKEN_URL=https://oauth-server.com/token
GRANT_TYPE=password
SCOPE=openid
CLIENT_ID=your_client_id
CLIENT_SECRET=your_client_secret
```

### Cloud Pak for Business Automation (Zen/IAM)

If using IBM Cloud Pak:

```env
# Uncomment and configure these lines
ZENIAM_ZEN_URL=https://zen-host/v1/preauth/validateAuth
ZENIAM_ZEN_SSL_ENABLED=true
ZENIAM_IAM_URL=https://iam-host/idprovider/v1/auth/identitytoken
ZENIAM_IAM_SSL_ENABLED=true
ZENIAM_IAM_GRANT_TYPE=password
ZENIAM_IAM_SCOPE=openid
ZENIAM_IAM_USER=your_iam_user
ZENIAM_IAM_PASSWORD=your_iam_password
ZENIAM_CLIENT_ID=your_client_id
ZENIAM_CLIENT_SECRET=your_client_secret
```

---

## 🛡️ Security Best Practices

### 1. Protect Your .env File

```powershell
# The .env file is already in .gitignore
# Never commit it to version control

# Verify it's ignored
git status
# Should NOT show .env file
```

### 2. Use Strong Passwords

- Use complex passwords with special characters
- Rotate passwords regularly
- Don't share credentials

### 3. Limit Permissions

- Use service accounts with minimal required permissions
- Don't use admin accounts unless necessary

### 4. Use SSL in Production

```env
# Always use SSL in production
SSL_ENABLED=true
TOKEN_SSL_ENABLED=true
```

---

## 🚀 Next Steps After Configuration

Once your `.env` is configured correctly:

### 1. Test Individual Servers

```powershell
# Test Core Server
docker run --rm --env-file .env cs-mcp-server:test core-cs-mcp-server

# Test AI Document Insight
docker run --rm --env-file .env cs-mcp-server:test ai-document-insight-cs-mcp-server

# Test Legal Hold
docker run --rm --env-file .env cs-mcp-server:test legal-hold-cs-mcp-server
```

### 2. Deploy All Servers

```powershell
# Start all 5 MCP servers
docker-compose up -d

# View logs
docker-compose logs -f

# Check status
docker-compose ps
```

### 3. Verify Functionality

```powershell
# Check if servers are running
docker ps

# View specific server logs
docker logs core-cs-mcp-server

# Check for errors
docker logs core-cs-mcp-server 2>&1 | Select-String "ERROR"
```

---

## 📞 Getting Help

### If Connection Still Fails

1. **Verify network connectivity:**
   ```powershell
   # Test if server is reachable
   Test-NetConnection -ComputerName your-server.com -Port 443
   ```

2. **Test with curl:**
   ```powershell
   curl -k https://your-server.com/content-services-graphql/graphql
   ```

3. **Check Docker logs:**
   ```powershell
   docker logs core-cs-mcp-server --tail 100
   ```

4. **Verify environment variables are loaded:**
   ```powershell
   docker exec core-cs-mcp-server env | Select-String "SERVER_URL"
   ```

### Common Configuration Issues

| Issue | Check | Fix |
|-------|-------|-----|
| Can't connect | Network/VPN | Connect to VPN if required |
| Wrong credentials | Username/Password | Verify with FileNet admin |
| SSL errors | Certificate | Use `SSL_ENABLED=false` for testing |
| Wrong Object Store | Object Store name | Check ACCE for correct name |
| Timeout | Firewall | Check firewall rules |

---

## 📚 Related Documentation

- **[DOCKER_DESKTOP_GUIDE.md](DOCKER_DESKTOP_GUIDE.md)** - Complete Docker deployment guide
- **[DOCKER_TROUBLESHOOTING_CHECKLIST.md](DOCKER_TROUBLESHOOTING_CHECKLIST.md)** - Docker Desktop issues
- **[README.md](README.md)** - Project overview and features
- **[DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md)** - Production deployment

---

Made with Bob