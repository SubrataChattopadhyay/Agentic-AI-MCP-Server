@echo off
REM Script to update credentials and redeploy Docker containers
REM You need to edit this file and provide your valid credentials

echo ================================================================================
echo Update Credentials and Redeploy MCP Servers
echo ================================================================================
echo.

REM ============================================================================
REM STEP 1: PROVIDE YOUR VALID CREDENTIALS HERE
REM ============================================================================
REM Replace these with your actual FileNet credentials:

set VALID_USERNAME=subrata_c@in.ibm.com
set VALID_PASSWORD=IBMIndia01May@2026
set OBJECT_STORE=GEJS-MEALA-OS

echo Current credentials:
echo   USERNAME: %VALID_USERNAME%
echo   PASSWORD: ********
echo   OBJECT_STORE: %OBJECT_STORE%
echo.

REM ============================================================================
REM STEP 2: UPDATE .env FILE
REM ============================================================================
echo [1/5] Updating .env file with new credentials...

(
echo # IBM Content Services MCP Server Configuration
echo # Copy this file to .env and fill in your values
echo.
echo # Required: FileNet Content Services GraphQL API Configuration
echo SERVER_URL=https://cpd-ejsentdemo.ibmejsentdemo-a77d60340023a6bc6f520169685a0756-0000.us-south.containers.appdomain.cloud/content-services-graphql/graphql
echo USERNAME=%VALID_USERNAME%
echo PASSWORD=%VALID_PASSWORD%
echo OBJECT_STORE=%OBJECT_STORE%
echo.
echo # SSL Configuration
echo # Options: true ^(use system certs^), false ^(disable SSL - not recommended^), or path to certificate file
echo # Disabled for Cloud Pak due to certificate issues
echo SSL_ENABLED=false
echo TOKEN_SSL_ENABLED=false
echo.
echo # Optional: OAuth Configuration ^(if using OAuth authentication^)
echo #TOKEN_URL=https://your-oauth-server/token
echo #GRANT_TYPE=password
echo #SCOPE=openid
echo #CLIENT_ID=your_client_id
echo #CLIENT_SECRET=your_client_secret
echo.
echo # Optional: Cloud Pak for Business Automation ^(Zen/IAM^) Configuration
echo # Disabled - using Basic Auth instead
echo #ZENIAM_ZEN_URL=https://cpd-ejsentdemo.ibmejsentdemo-a77d60340023a6bc6f520169685a0756-0000.us-south.containers.appdomain.cloud/v1/preauth/validateAuth
echo #ZENIAM_ZEN_SSL_ENABLED=false
echo #ZENIAM_IAM_URL=https://cpd-ejsentdemo.ibmejsentdemo-a77d60340023a6bc6f520169685a0756-0000.us-south.containers.appdomain.cloud/idprovider/v1/auth/identitytoken
echo #ZENIAM_IAM_SSL_ENABLED=false
echo #ZENIAM_IAM_GRANT_TYPE=password
echo #ZENIAM_IAM_SCOPE=openid
echo #ZENIAM_IAM_USER=subrata_c@in.ibm.com
echo #ZENIAM_IAM_PASSWORD=IBMIndia01May@2026
echo #ZENIAM_CLIENT_ID=
echo #ZENIAM_CLIENT_SECRET=
echo.
echo # Optional: Performance and Logging Configuration
echo LOG_LEVEL=INFO
echo REQUEST_TIMEOUT=30.0
echo POOL_CONNECTIONS=100
echo POOL_MAXSIZE=100
echo TOKEN_REFRESH=1800
echo.
echo # Optional: Resources Configuration ^(per server type^)
echo RESOURCES_FOLDER_CORE=/resources
echo RESOURCES_FOLDER_AI=/resources/AIDocumentInsight
echo RESOURCES_FOLDER_LH=/resources/LegalHold
echo RESOURCES_FOLDER_PE=/resources/Classification
echo RESOURCES_PREFIX_VALIDATION=warn
) > ibm-content-services-mcp-server-main\.env

echo [SUCCESS] .env file updated
echo.

REM ============================================================================
REM STEP 3: STOP DOCKER CONTAINERS
REM ============================================================================
echo [2/5] Stopping Docker containers...
docker-compose -f ibm-content-services-mcp-server-main\docker-compose-http.yml down
echo [SUCCESS] Containers stopped
echo.

REM ============================================================================
REM STEP 4: START DOCKER CONTAINERS
REM ============================================================================
echo [3/5] Starting Docker containers with new credentials...
docker-compose -f ibm-content-services-mcp-server-main\docker-compose-http.yml up -d
echo [SUCCESS] Containers started
echo.

REM ============================================================================
REM STEP 5: WAIT FOR INITIALIZATION
REM ============================================================================
echo [4/5] Waiting 15 seconds for containers to initialize...
timeout /t 15 /nobreak > nul
echo [SUCCESS] Initialization complete
echo.

REM ============================================================================
REM STEP 6: CHECK LOGS
REM ============================================================================
echo [5/5] Checking core server logs...
echo.
docker logs core-cs-mcp-server --tail 20
echo.

REM ============================================================================
REM STEP 7: TEST BACKEND
REM ============================================================================
echo ================================================================================
echo Testing Backend with New Credentials
echo ================================================================================
echo.
echo Running backend test...
.\mcp_client\venv\Scripts\python.exe test_backend_http.py
echo.

echo ================================================================================
echo Deployment Complete!
echo ================================================================================
echo.
echo Next steps:
echo 1. Check the test results above
echo 2. If you see [PASS] for all tests, open http://localhost:5000
echo 3. Enter document GUID: {70EA259E-0000-CF13-9D28-8DF998189BB9}
echo 4. Click "Get Properties"
echo.
echo If tests still fail with 401, your credentials are still invalid.
echo Update the credentials at the top of this script and run again.
echo ================================================================================

pause

@REM Made with Bob
