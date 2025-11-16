@echo off
REM LMP - Line Maintenance Planning System
REM Startup script for Windows

setlocal enabledelayedexpansion

echo ================================
echo LMP - Line Maintenance Planning
echo ================================
echo.

REM Check if directories exist
if not exist "frontend" (
    echo Error: frontend directory not found
    exit /b 1
)
if not exist "backend" (
    echo Error: backend directory not found
    exit /b 1
)

REM Create necessary directories
if not exist "backend\uploads" mkdir backend\uploads
if not exist "logs" mkdir logs

echo Starting Backend...

REM Start Backend
cd backend

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install/update dependencies
echo Installing backend dependencies...
pip install -r requirements.txt >nul 2>&1

REM Start Flask server
echo Backend starting on http://localhost:8000
start "LMP Backend" python app.py

cd ..

REM Wait a bit for backend to start
timeout /t 2 /nobreak

echo.
echo Starting Frontend...

REM Start Frontend
cd frontend

REM Check if node_modules exists
if not exist "node_modules" (
    echo Installing frontend dependencies...
    call npm install >nul 2>&1
)

echo Frontend starting on http://localhost:5173
start "LMP Frontend" npm run dev

cd ..

echo.
echo ================================
echo LMP is ready!
echo ================================
echo.
echo Frontend:  http://localhost:5173
echo Backend:   http://localhost:8000
echo.
echo Press Ctrl+C in each window to stop services
echo.

pause
