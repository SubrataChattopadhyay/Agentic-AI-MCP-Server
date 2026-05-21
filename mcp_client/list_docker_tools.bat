@echo off
REM List Tools from Docker MCP Server
REM This script lists all tools from a specific MCP server container

echo ========================================
echo Docker MCP Tools Lister
echo ========================================
echo.

REM Get the directory where this script is located
set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found
    echo Please run setup.bat first
    echo.
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Get container name from argument or use default
set CONTAINER_NAME=%1
if "%CONTAINER_NAME%"=="" set CONTAINER_NAME=core-cs-mcp-server

echo Target Container: %CONTAINER_NAME%
echo.

REM Run the script
python list_docker_tools.py %CONTAINER_NAME%

REM Keep window open if there was an error
if errorlevel 1 (
    echo.
    echo Press any key to exit...
    pause >nul
)

@REM Made with Bob