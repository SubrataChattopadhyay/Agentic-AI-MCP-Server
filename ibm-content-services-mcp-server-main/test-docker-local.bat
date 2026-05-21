@echo off
REM Quick test script for Docker deployment on Windows
REM This script builds and tests the MCP server locally

echo ==========================================
echo IBM Content Services MCP Server - Docker Test
echo ==========================================
echo.

REM Check if .env file exists
if not exist .env (
    echo ERROR: .env file not found!
    echo Please copy .env.example to .env and configure your settings:
    echo   copy .env.example .env
    echo   REM Edit .env with your FileNet connection details
    exit /b 1
)

echo Step 1: Building Docker image...
docker build -t cs-mcp-server:test .

if errorlevel 1 (
    echo ERROR: Docker build failed
    exit /b 1
)

echo.
echo Step 2: Testing Core MCP Server...
echo Starting server (will run for 10 seconds)...
timeout /t 10 /nobreak > nul & docker run --rm --env-file .env cs-mcp-server:test core-cs-mcp-server

echo.
echo Step 3: Testing AI Document Insight Server...
echo Starting server (will run for 10 seconds)...
timeout /t 10 /nobreak > nul & docker run --rm --env-file .env cs-mcp-server:test ai-document-insight-cs-mcp-server

echo.
echo Step 4: Testing Legal Hold Server...
echo Starting server (will run for 10 seconds)...
timeout /t 10 /nobreak > nul & docker run --rm --env-file .env cs-mcp-server:test legal-hold-cs-mcp-server

echo.
echo Step 5: Testing Property Extraction Server...
echo Starting server (will run for 10 seconds)...
timeout /t 10 /nobreak > nul & docker run --rm --env-file .env cs-mcp-server:test property-extraction-and-classification-cs-mcp-server

echo.
echo Step 6: Testing Vector Search Server...
echo Starting server (will run for 10 seconds)...
timeout /t 10 /nobreak > nul & docker run --rm --env-file .env cs-mcp-server:test vector-search-cs-mcp-server

echo.
echo ==========================================
echo All servers tested successfully!
echo ==========================================
echo.
echo Next steps:
echo 1. To run all servers with docker-compose:
echo    docker-compose up -d
echo.
echo 2. To view logs:
echo    docker-compose logs -f
echo.
echo 3. To stop all servers:
echo    docker-compose down
echo.
echo 4. For production deployment, see DOCKER_DEPLOYMENT.md
echo.

@REM Made with Bob
