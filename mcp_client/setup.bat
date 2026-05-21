@echo off
REM MCP Client Setup Script
REM This script sets up the Python environment and installs dependencies

echo ========================================
echo MCP Client Setup
echo ========================================
echo.

REM Check if Python is installed
py --version >nul 2>&1
if errorlevel 1 (
    python --version >nul 2>&1
    if errorlevel 1 (
        echo ERROR: Python is not installed or not in PATH
        echo.
        echo Please install Python from:
        echo https://www.python.org/downloads/
        echo.
        echo Make sure to check "Add Python to PATH" during installation
        pause
        exit /b 1
    )
    set PYTHON_CMD=python
) else (
    set PYTHON_CMD=py
)

echo Step 1: Python found
%PYTHON_CMD% --version
echo.

REM Get the directory where this script is located
set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

echo Step 2: Creating virtual environment...
%PYTHON_CMD% -m venv venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)
echo Virtual environment created successfully
echo.

echo Step 3: Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)
echo Virtual environment activated
echo.

echo Step 4: Upgrading pip...
%PYTHON_CMD% -m pip install --upgrade pip
echo.

echo Step 5: Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo Dependencies installed successfully
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Make sure MCP HTTP server is running:
echo    cd ..\ibm-content-services-mcp-server-main
echo    docker-compose -f docker-compose-http.yml up -d
echo.
echo 2. Run the client (in this directory):
echo    venv\Scripts\activate
echo    python list_all_tools.py
echo.
echo Press any key to exit...
pause >nul

@REM Made with Bob
