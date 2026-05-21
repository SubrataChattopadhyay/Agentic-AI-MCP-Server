@echo off
REM Run script for Document Property Viewer

echo ========================================
echo Document Property Viewer
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found
    echo Please run setup.bat first
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if .env exists
if not exist .env (
    echo WARNING: .env file not found
    echo Creating from template...
    copy .env.example .env
)

echo Starting Document Property Viewer...
echo.
echo Server will be available at: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.

REM Run the Flask application
python app.py

pause

@REM Made with Bob
