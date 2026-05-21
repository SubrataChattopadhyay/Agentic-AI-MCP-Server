# MCP Client Setup Guide

Step-by-step guide to set up and run the MCP client in a separate Python environment.

## 📋 Prerequisites

- Python 3.8 or higher
- MCP HTTP server running in Docker (see server documentation)

## 🚀 Setup Steps

### Step 1: Navigate to Client Directory

```powershell
cd c:\Bob_Projects_2026\FILENET_MCP_SERVER_MAY_2026\mcp_client
```

### Step 2: Create Virtual Environment

```powershell
# Create virtual environment
python -m venv venv

# Verify it was created
dir venv
```

You should see:
```
Directory: C:\Bob_Projects_2026\FILENET_MCP_SERVER_MAY_2026\mcp_client\venv

Mode                 LastWriteTime         Length Name
----                 -------------         ------ ----
d-----                                            Include
d-----                                            Lib
d-----                                            Scripts
-a----                                            pyvenv.cfg
```

### Step 3: Activate Virtual Environment

```powershell
# Activate (Windows)
.\venv\Scripts\activate

# Your prompt should change to show (venv)
# Example: (venv) PS C:\Bob_Projects_2026\FILENET_MCP_SERVER_MAY_2026\mcp_client>
```

**For Linux/Mac:**
```bash
source venv/bin/activate
```

### Step 4: Install Dependencies

```powershell
# Make sure venv is activated (you should see (venv) in prompt)
pip install -r requirements.txt
```

Expected output:
```
Collecting requests>=2.31.0
  Downloading requests-2.31.0-py3-none-any.whl
Installing collected packages: requests
Successfully installed requests-2.31.0
```

### Step 5: Verify Installation

```powershell
# Check installed packages
pip list
```

You should see:
```
Package    Version
---------- -------
pip        XX.X.X
requests   2.31.0
setuptools XX.X.X
```

### Step 6: Ensure MCP HTTP Server is Running

Before running the client, make sure the server is running:

```powershell
# Open a new terminal (keep this one with venv activated)
# Navigate to server directory
cd ..\ibm-content-services-mcp-server-main

# Start the HTTP server
docker-compose -f docker-compose-http.yml up -d

# Verify it's running
docker-compose -f docker-compose-http.yml ps
```

Expected output:
```
NAME                                    STATUS
mcp-http-server                         Up
core-cs-mcp-server                      Up
ai-document-insight-cs-mcp-server       Up
legal-hold-cs-mcp-server                Up
property-extraction-cs-mcp-server       Up
vector-search-cs-mcp-server             Up
```

### Step 7: Test Connection

```powershell
# In the client terminal (with venv activated)
# Test if server is accessible
curl http://localhost:8000/health

# Or in PowerShell
Invoke-RestMethod -Uri http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "connected_servers": 5,
  "servers": ["core", "ai-insight", "legal-hold", "property-extraction", "vector-search"]
}
```

### Step 8: Run the Client

```powershell
# Make sure you're in mcp_client directory with venv activated
python list_all_tools.py
```

Expected output:
```
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║           MCP Tools Lister                                   ║
║           List all tools from all MCP servers                ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝

==================================================================
  1. Health Check
==================================================================

Status: healthy
Connected Servers: 5
Servers: core, ai-insight, legal-hold, property-extraction, vector-search

==================================================================
  2. Available Servers
==================================================================

  ✅ core: connected
  ✅ ai-insight: connected
  ✅ legal-hold: connected
  ✅ property-extraction: connected
  ✅ vector-search: connected

==================================================================
  3. Tools by Server
==================================================================

CORE Server
----------------------------------------------------------------------
Total Tools: XX

1. list_object_stores
   Description: List all available object stores
   ...
```

## 🎯 What You Should See

After running `list_all_tools.py`, you should see:

1. ✅ Health check showing "healthy" status
2. ✅ List of 5 connected servers
3. ✅ Complete list of tools from each server with descriptions
4. ✅ A JSON file created: `mcp_tools_list.json`

## 📁 Project Structure After Setup

```
mcp_client/
├── __init__.py              # Package initialization
├── mcp_client.py            # Client library
├── list_all_tools.py        # Tool listing script
├── requirements.txt         # Dependencies
├── README.md               # Documentation
├── SETUP_GUIDE.md          # This file
├── venv/                   # Virtual environment (created)
│   ├── Scripts/            # Activation scripts
│   ├── Lib/                # Installed packages
│   └── pyvenv.cfg          # Config
└── mcp_tools_list.json     # Generated output (after running)
```

## 🔄 Daily Usage

### Starting Your Work Session

```powershell
# 1. Navigate to client directory
cd c:\Bob_Projects_2026\FILENET_MCP_SERVER_MAY_2026\mcp_client

# 2. Activate virtual environment
.\venv\Scripts\activate

# 3. Verify server is running
curl http://localhost:8000/health

# 4. Run your scripts
python list_all_tools.py
```

### Ending Your Work Session

```powershell
# Deactivate virtual environment
deactivate

# Your prompt should return to normal (no (venv) prefix)
```

## 🛠️ Creating Your Own Scripts

### Example: Custom Tool Caller

Create `my_script.py` in the `mcp_client` directory:

```python
from mcp_client import MCPHTTPClient

def main():
    # Initialize client
    client = MCPHTTPClient()
    
    # Check health
    health = client.health_check()
    print(f"Server Status: {health['status']}")
    
    # List object stores
    result = client.call_tool(
        server_name="core",
        tool_name="list_object_stores",
        arguments={}
    )
    print(f"Object Stores: {result}")

if __name__ == "__main__":
    main()
```

Run it:
```powershell
# Make sure venv is activated
python my_script.py
```

## 🐛 Troubleshooting

### Issue: "python: command not found"

**Solution:**
```powershell
# Check Python installation
python --version

# If not found, install Python from python.org
# Or use py launcher on Windows
py --version
py -m venv venv
```

### Issue: "venv\Scripts\activate : cannot be loaded"

**Error:**
```
venv\Scripts\activate : File cannot be loaded because running scripts is disabled on this system
```

**Solution:**
```powershell
# Run PowerShell as Administrator
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then try activating again
.\venv\Scripts\activate
```

### Issue: "pip: command not found"

**Solution:**
```powershell
# Use python -m pip instead
python -m pip install -r requirements.txt
```

### Issue: "Connection refused"

**Error:**
```
Error: Could not connect to MCP HTTP server
```

**Solution:**
```powershell
# 1. Check if server is running
cd ..\ibm-content-services-mcp-server-main
docker-compose -f docker-compose-http.yml ps

# 2. If not running, start it
docker-compose -f docker-compose-http.yml up -d

# 3. Check logs
docker logs mcp-http-server

# 4. Test connection
curl http://localhost:8000/health
```

### Issue: "ModuleNotFoundError: No module named 'mcp_client'"

**Solution:**
```powershell
# Make sure you're in the mcp_client directory
cd c:\Bob_Projects_2026\FILENET_MCP_SERVER_MAY_2026\mcp_client

# Make sure venv is activated
.\venv\Scripts\activate

# Verify __init__.py exists
dir __init__.py
```

### Issue: Virtual environment not activating

**Solution:**
```powershell
# Delete and recreate venv
Remove-Item -Recurse -Force venv
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

## 📊 Verifying Everything Works

Run this verification script:

```powershell
# Create verify.py
@"
from mcp_client import MCPHTTPClient
import sys

try:
    client = MCPHTTPClient()
    health = client.health_check()
    print("✅ Client library imported successfully")
    print(f"✅ Server connection successful: {health['status']}")
    print(f"✅ Connected servers: {health['connected_servers']}")
    print("\n🎉 Everything is working correctly!")
    sys.exit(0)
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
"@ | Out-File -FilePath verify.py -Encoding UTF8

# Run verification
python verify.py
```

## 🎓 Next Steps

1. ✅ **Explore the tools**: Run `list_all_tools.py` to see all available tools
2. ✅ **Read the API docs**: Check `README.md` for API reference
3. ✅ **Create custom scripts**: Build your own integrations
4. ✅ **Check examples**: Look at `list_all_tools.py` for patterns

## 📚 Additional Resources

- **Client README**: `README.md` - Complete API documentation
- **Server Guide**: `../ibm-content-services-mcp-server-main/HTTP_ENDPOINT_GUIDE.md`
- **Docker Guide**: `../ibm-content-services-mcp-server-main/DOCKER_DESKTOP_GUIDE.md`

---

Made with Bob