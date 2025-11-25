@echo off
echo ===============================================================================
echo 🛡️  ANOMALY DETECTION SYSTEM - ONE-CLICK LAUNCHER
echo 🚀 Starting Complete AI-Powered Security Platform
echo ===============================================================================

REM Change to the script directory
cd /d "%~dp0"

REM Activate virtual environment
echo [INIT] Activating virtual environment...
call .\venv\Scripts\activate.bat

REM Check if activation was successful
if errorlevel 1 (
    echo [ERROR] Failed to activate virtual environment!
    echo [FIX] Please run: python -m venv venv
    pause
    exit /b 1
)

echo [INIT] ✅ Virtual environment activated

REM Install/update dependencies if needed
echo [DEPS] Checking dependencies...
pip install -q -r requirements.txt

REM Run the master launcher
echo [LAUNCH] 🚀 Starting master system...
python master_launcher.py

REM Pause on exit
echo.
echo System stopped. Press any key to exit...
pause > nul
