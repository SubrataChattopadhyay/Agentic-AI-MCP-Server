# Docker Desktop Troubleshooting Checklist

Quick checklist to resolve the "Docker Desktop is unable to start" error.

## ✅ Step-by-Step Resolution

### Step 1: Check if Docker Desktop is Installed
```powershell
# Check if Docker Desktop is installed
Get-Command docker
```

**If not found:** Download and install from https://www.docker.com/products/docker-desktop

---

### Step 2: Launch Docker Desktop Application

1. Press `Windows Key`
2. Type "Docker Desktop"
3. Click on "Docker Desktop" application
4. **Wait 30-60 seconds** for it to start

**Look for:** Docker whale icon in system tray (bottom-right corner)

---

### Step 3: Verify Docker is Running

```powershell
# This should show container list (even if empty)
docker ps
```

**Expected output:**
```
CONTAINER ID   IMAGE   COMMAND   CREATED   STATUS   PORTS   NAMES
```

**If you see error:** Continue to Step 4

---

### Step 4: Check Docker Service Status

```powershell
# Run PowerShell as Administrator
# Right-click PowerShell → "Run as Administrator"

# Check Docker services
Get-Service -Name "com.docker.*"
```

**Expected output:** Services should be "Running"

**If stopped:** Try restarting:
```powershell
Restart-Service -Name "com.docker.service"
```

---

### Step 5: Check WSL 2 Installation (Windows)

```powershell
# Check WSL status
wsl --status
```

**If WSL not installed:**
```powershell
# Install WSL 2
wsl --install

# Restart your computer after installation
```

**If WSL installed but outdated:**
```powershell
# Update WSL
wsl --update
```

---

### Step 6: Enable Required Windows Features

1. Press `Windows Key` + `R`
2. Type: `optionalfeatures`
3. Press Enter
4. Enable these features:
   - ☑️ Windows Subsystem for Linux
   - ☑️ Virtual Machine Platform
   - ☑️ Hyper-V (if available - Windows Pro/Enterprise only)
5. Click OK
6. **Restart your computer**

---

### Step 7: Check Docker Desktop Settings

1. Open Docker Desktop
2. Click Settings (gear icon)
3. Go to **General** tab
4. Verify these settings:
   - ☑️ "Use WSL 2 based engine" is checked
   - ☑️ "Start Docker Desktop when you log in" is checked
5. Click "Apply & Restart"

---

### Step 8: Check System Resources

Docker Desktop requires:
- **Minimum:** 4GB RAM
- **Recommended:** 8GB+ RAM
- **Disk Space:** 10GB+ free

**Check available resources:**
```powershell
# Check memory
systeminfo | findstr /C:"Available Physical Memory"

# Check disk space
Get-PSDrive C
```

**If low on resources:**
- Close unnecessary applications
- Free up disk space
- Consider increasing virtual memory

---

### Step 9: Check Antivirus/Firewall

Some antivirus software blocks Docker Desktop.

**Temporary test:**
1. Temporarily disable antivirus
2. Try starting Docker Desktop
3. If it works, add Docker to antivirus exceptions

**Common antivirus issues:**
- Windows Defender
- McAfee
- Norton
- Kaspersky

---

### Step 10: View Docker Desktop Logs

```powershell
# View recent logs
type "$env:LOCALAPPDATA\Docker\log.txt" | Select-Object -Last 50
```

**Look for error messages** that indicate the specific problem.

---

### Step 11: Reinstall Docker Desktop (Last Resort)

**Complete uninstall:**
```powershell
# Uninstall Docker Desktop
# Go to: Settings → Apps → Docker Desktop → Uninstall

# Clean up remaining files
Remove-Item -Recurse -Force "$env:LOCALAPPDATA\Docker" -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force "$env:APPDATA\Docker" -ErrorAction SilentlyContinue
```

**Fresh install:**
1. Download latest Docker Desktop: https://www.docker.com/products/docker-desktop
2. Run installer
3. **Restart computer**
4. Launch Docker Desktop
5. Wait for initialization

---

## 🎯 Quick Test After Each Step

After completing each step, test if Docker is working:

```powershell
# Test 1: Check Docker version
docker --version

# Test 2: Check if Docker daemon is running
docker ps

# Test 3: Run a simple container
docker run --rm hello-world
```

**If all tests pass:** Docker Desktop is working! Proceed with building your MCP server.

---

## 🚀 Once Docker is Running

Return to the main guide and continue:

```powershell
# Navigate to project
cd c:\Bob_Projects_2026\FILENET_MCP_SERVER_MAY_2026\ibm-content-services-mcp-server-main

# Configure environment
copy .env.example .env
# Edit .env with your credentials

# Build and test
.\test-docker-local.bat
```

---

## 📞 Still Having Issues?

### Check Docker Desktop System Requirements

**Windows:**
- Windows 10 64-bit: Pro, Enterprise, or Education (Build 19041 or higher)
- OR Windows 11 64-bit: Home, Pro, Enterprise, or Education
- WSL 2 feature enabled
- 4GB RAM minimum
- BIOS-level hardware virtualization support enabled

**Hardware:**
- 64-bit processor with Second Level Address Translation (SLAT)
- 4GB system RAM
- BIOS-level hardware virtualization support must be enabled

### Common Error Messages and Solutions

| Error Message | Solution |
|---------------|----------|
| "WSL 2 installation is incomplete" | Run `wsl --install` and restart |
| "Hardware assisted virtualization" | Enable VT-x/AMD-V in BIOS |
| "Hyper-V is not available" | Enable Hyper-V in Windows Features |
| "Docker daemon is not running" | Restart Docker Desktop service |
| "Access denied" | Run PowerShell as Administrator |

### Get More Help

1. **Docker Desktop Logs:** `%LOCALAPPDATA%\Docker\log.txt`
2. **Docker Documentation:** https://docs.docker.com/desktop/troubleshoot/overview/
3. **Docker Community:** https://forums.docker.com/
4. **Project Documentation:** [DOCKER_DESKTOP_GUIDE.md](DOCKER_DESKTOP_GUIDE.md)

---

Made with Bob