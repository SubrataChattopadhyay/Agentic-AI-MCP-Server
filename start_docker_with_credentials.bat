@echo off
REM Start Docker containers with DEV credentials passed as environment variables

echo ========================================
echo Starting Docker MCP Servers (DEV)
echo ========================================
echo.

REM Set DEV credentials as environment variables
set SERVER_URL=https://cpd-ejsentdemo.ibmejsentdemo-a77d60340023a6bc6f520169685a0756-0000.us-south.containers.appdomain.cloud/content-services-graphql/graphql
set USERNAME=ghrierad@us.ibm.com
set PASSWORD=gG3iEt*w-Eza9FLC
set OBJECT_STORE=GEJS-MEALA-OS
set SSL_ENABLED=/certs/server.crt
set TOKEN_SSL_ENABLED=/certs/server.crt

echo Credentials configured:
echo   SERVER_URL: %SERVER_URL%
echo   USERNAME: %USERNAME%
echo   OBJECT_STORE: %OBJECT_STORE%
echo   SSL_ENABLED: %SSL_ENABLED%
echo.

echo Starting Docker containers...
docker-compose -f ibm-content-services-mcp-server-main/docker-compose-http.yml up -d

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ========================================
    echo SUCCESS! Docker containers started
    echo ========================================
    echo.
    echo MCP HTTP Server: http://localhost:8000
    echo.
    echo To test the GUID, run:
    echo   py test_guid.py
    echo.
) else (
    echo.
    echo ========================================
    echo ERROR! Failed to start containers
    echo ========================================
    echo.
)

@REM Made with Bob
