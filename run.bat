@echo off
REM Quick start script for Dota 2 Rank Checker (Windows)

echo.
echo 🎮 Dota 2 Rank Checker - Quick Start
echo ====================================
echo.

REM Check if Poetry is installed
where poetry >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Poetry is not installed!
    echo 📦 Install Poetry first:
    echo    (Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content ^| py -
    echo.
    echo Or visit: https://python-poetry.org/docs/#installation
    pause
    exit /b 1
)

echo ✓ Poetry found

REM Check if dependencies are installed
if not exist ".venv" if not exist "poetry.lock" (
    echo 📦 Installing dependencies...
    poetry install
    echo ✓ Dependencies installed
) else (
    echo ✓ Dependencies already installed
)

echo.
echo 🚀 Starting Streamlit app...
echo    App will open at: http://localhost:8501
echo.
echo    Press Ctrl+C to stop
echo ====================================
echo.

REM Run the app
poetry run streamlit run streamlit_app.py

pause
