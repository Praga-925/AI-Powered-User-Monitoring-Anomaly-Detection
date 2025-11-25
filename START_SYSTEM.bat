@echo off
cls
echo.
echo ████████████████████████████████████████████████████████████████████████████████
echo ███                                                                          ███
echo ███                    🛡️  ANOMALY DETECTION SYSTEM                         ███
echo ███                    🚀  ONE-CLICK LAUNCHER                                ███
echo ███                                                                          ███
echo ████████████████████████████████████████████████████████████████████████████████
echo.
echo 🎯 This will start:
echo    ✅ Enhanced Email Alerts with Interactive Buttons
echo    🌐 Remote Web Dashboard via ngrok
echo    🤖 AI-Powered Threat Detection
echo    🔐 Login Failure Monitoring
echo    📊 Real-time System Monitoring
echo    ⏰ Periodic Email Reports
echo    🎯 Demo Threat Alerts
echo.
echo 📧 Email Configuration: praga.jv@gmail.com
echo 🔗 Dashboard: http://localhost:5000/dashboard
echo.

REM Change to the script directory
cd /d "%~dp0"

REM Activate virtual environment
echo [SYSTEM] Activating virtual environment...
call .\venv\Scripts\activate.bat 2>nul

if errorlevel 1 (
    echo [ERROR] ❌ Virtual environment not found!
    echo [FIX] Please run: python -m venv venv
    echo.
    pause
    exit /b 1
)

echo [SYSTEM] ✅ Virtual environment activated
echo.

REM Install/update dependencies silently
echo [DEPS] Checking dependencies...
pip install -q -r requirements.txt >nul 2>&1

REM Run the master launcher
echo [LAUNCH] 🚀 Starting complete system...
echo.
python master_launcher.py

REM Cleanup message
echo.
echo ============================================================================
echo 🛑 SYSTEM SHUTDOWN COMPLETE
echo ============================================================================
echo.
pause
