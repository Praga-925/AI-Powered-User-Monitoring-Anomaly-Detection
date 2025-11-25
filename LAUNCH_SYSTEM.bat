@echo off
REM ============================================================================
REM   🚀 COMPLETE SYSTEM LAUNCHER
REM   Anomaly Detection & Security Monitoring System
REM ============================================================================

echo.
echo ================================================================================
echo   🛡️  ANOMALY DETECTION SYSTEM - COMPLETE LAUNCHER
echo ================================================================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.ps1" (
    echo ❌ Virtual environment not found!
    echo 💡 Creating virtual environment...
    python -m venv venv
    echo ✅ Virtual environment created
    echo.
)

echo [1/5] 📦 Activating virtual environment...
call venv\Scripts\activate.bat
echo ✅ Virtual environment activated
echo.

echo [2/5] 📚 Installing dependencies...
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r requirements.txt
echo ✅ Dependencies installed
echo.

echo [3/5] 🔐 Configuring email password...
set EMAIL_PASS=yvpqatrafnzwxoie
echo ✅ Email password set
echo.

echo [4/5] 🌐 Starting ngrok tunnel...
if exist "ngrok.exe" (
    echo ✅ Ngrok executable found
    start /B ngrok.exe http 5000
    timeout /t 3 /nobreak >nul
    echo ✅ Ngrok tunnel started
) else (
    echo ⚠️  Ngrok executable not found
    echo 💡 System will work in localhost mode
)
echo.

echo [5/5] 🚀 Starting system...
echo.
echo ================================================================================
echo   🎯 SYSTEM STARTING...
echo ================================================================================
echo.
echo 📧 Email alerts: praga.jv@gmail.com
echo 🌐 Local dashboard: http://localhost:5000/dashboard
echo 🔍 All monitoring features: ACTIVE
echo.
echo ⚠️  Press Ctrl+C to stop the system
echo.

REM Start the system
python master_launcher.py

echo.
echo ================================================================================
echo   👋 SYSTEM STOPPED
echo ================================================================================
pause
