@echo off
REM Startup Batch File for Anomaly Detection System
REM This file ensures the system starts automatically after shutdown/restart

echo =================================
echo 🛡️ ANOMALY DETECTION STARTUP
echo =================================
echo Starting security monitoring system...

REM Change to the correct directory
cd /d "d:\Anomoly_Detection"

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python not found! Please install Python first.
    pause
    exit /b 1
)

REM Check if required files exist
if not exist "main.py" (
    echo ❌ main.py not found! Please check installation.
    pause
    exit /b 1
)

if not exist "prelogin_monitor.py" (
    echo ❌ prelogin_monitor.py not found! Please check installation.
    pause
    exit /b 1
)

echo ✅ Python found
echo ✅ Required files found
echo 🚀 Starting complete monitoring system...
echo.
echo 💡 This window will show system status
echo 💡 The system will monitor for:
echo    - Failed login attempts
echo    - Wrong password attempts
echo    - Silent webcam capture
echo    - Email alerts
echo.
echo ⏹️ Press Ctrl+C to stop monitoring
echo.

REM Start the main system
python main.py --silent

echo.
echo 🛑 Monitoring stopped
pause
