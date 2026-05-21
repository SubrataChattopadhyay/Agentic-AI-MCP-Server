@echo off
REM Deploy Updated MCP Server Configuration and Test Document Properties

echo ========================================
echo Deploying Updated MCP Server Config
echo ========================================
echo.

echo [1/4] Restarting MCP HTTP Server...
cd ibm-content-services-mcp-server-main
docker-compose -f docker-compose-http.yml restart
if errorlevel 1 (
    echo ERROR: Failed to restart Docker containers
    pause
    exit /b 1
)

echo [2/4] Waiting for server to initialize (10 seconds)...
timeout /t 10 /nobreak >nul

echo [3/4] Checking server health...
curl -s http://localhost:8000/health
echo.

echo [4/4] Testing document properties...
echo.
echo Testing document GUID: {70EA259E-0000-CF13-9D28-8DF998189BB9}
echo.

curl -X POST http://localhost:8000/servers/core/tools/get_document_properties ^
  -H "Content-Type: application/json" ^
  -d "{\"tool_name\":\"get_document_properties\",\"arguments\":{\"identifier\":\"{70EA259E-0000-CF13-9D28-8DF998189BB9}\"}}"

echo.
echo.
echo ========================================
echo Deployment Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Check the output above for any errors
echo 2. Open http://localhost:5000 in your browser
echo 3. Enter document GUID: {70EA259E-0000-CF13-9D28-8DF998189BB9}
echo 4. Click "Get Properties"
echo.
pause

@REM Made with Bob
