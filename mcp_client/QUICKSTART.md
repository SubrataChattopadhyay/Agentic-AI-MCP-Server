# MCP Client - Quick Start

The fastest way to get started with the MCP client.

## 🚀 Super Quick Start (2 Steps)

### Step 1: Run Setup

**Option A: Double-click `setup.bat` in File Explorer**

**Option B: Run in PowerShell:**

```powershell
cd c:\Bob_Projects_2026\FILENET_MCP_SERVER_MAY_2026\mcp_client
.\setup.bat
```

**Option C: Run in Command Prompt:**

```cmd
cd c:\Bob_Projects_2026\FILENET_MCP_SERVER_MAY_2026\mcp_client
setup.bat
```

This will:
- ✅ Check Python installation
- ✅ Create virtual environment
- ✅ Install dependencies

### Step 2: Run Client

**Option A: Double-click `run.bat` in File Explorer**

**Option B: Run in PowerShell:**

```powershell
.\run.bat
```

**Option C: Run in Command Prompt:**

```cmd
run.bat
```

This will:
- ✅ Activate virtual environment
- ✅ Connect to MCP HTTP server
- ✅ List all tools from all servers
- ✅ Save results to `mcp_tools_list.json`

## ⚠️ Prerequisites

Before running the client, make sure the MCP HTTP server is running:

```powershell
# In a separate terminal
cd c:\Bob_Projects_2026\FILENET_MCP_SERVER_MAY_2026\ibm-content-services-mcp-server-main
docker-compose -f docker-compose-http.yml up -d
```

Verify server is running:
```powershell
curl http://localhost:8000/health
```

## 📋 What You'll See

When you run `run.bat`, you'll see:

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

[... more tools ...]

==================================================================
Summary
==================================================================

✅ Total Servers: 5
✅ Connected Servers: 5
✅ Total Tools: XX

📄 Tools list saved to: mcp_tools_list.json
```

## 🐛 Troubleshooting

### Error: "Python is not installed"

**Solution:**
1. Download Python from https://www.python.org/downloads/
2. During installation, check "Add Python to PATH"
3. Restart terminal and run `setup.bat` again

### Error: "Could not connect to MCP HTTP server"

**Solution:**
1. Start the MCP HTTP server:
   ```powershell
   cd ..\ibm-content-services-mcp-server-main
   docker-compose -f docker-compose-http.yml up -d
   ```

2. Verify it's running:
   ```powershell
   docker-compose -f docker-compose-http.yml ps
   curl http://localhost:8000/health
   ```

### Error: "Virtual environment not found"

**Solution:**
Run `setup.bat` first to create the virtual environment.

## 📁 Files Created

After running setup and the client, you'll have:

```
mcp_client/
├── venv/                    # Virtual environment (created by setup.bat)
├── mcp_tools_list.json      # Generated output (created by run.bat)
└── [other files...]
```

## 🎯 Next Steps

1. ✅ **View the results**: Open `mcp_tools_list.json` to see all tools
2. ✅ **Create custom scripts**: Use `mcp_client.py` library in your own code
3. ✅ **Read documentation**: Check `README.md` for API reference

## 📝 Manual Commands (Alternative)

If you prefer manual commands:

```powershell
# Setup (one time)
cd c:\Bob_Projects_2026\FILENET_MCP_SERVER_MAY_2026\mcp_client
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# Run (every time)
venv\Scripts\activate
python list_all_tools.py
```

## 🔗 Related Files

- **`setup.bat`** - Automated setup script
- **`run.bat`** - Automated run script
- **`README.md`** - Complete documentation
- **`SETUP_GUIDE.md`** - Detailed setup instructions

---

Made with Bob