@echo off
echo Resume & Job Match Agent - Quick Start
echo =====================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate
echo.

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt
echo.

REM Check for .env file
if not exist ".env" (
    echo WARNING: No .env file found!
    echo Please copy .env.example to .env and add your API keys.
    echo.
    pause
    exit /b 1
)

REM Start the server
echo Starting the server...
echo.
echo Access the application at: http://localhost:8000
echo API documentation at: http://localhost:8000/docs
echo.
python -m uvicorn backend.api.main:app --reload --port 8000
