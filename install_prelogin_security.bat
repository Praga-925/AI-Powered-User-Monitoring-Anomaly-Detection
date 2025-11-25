@echo off
echo 🛡️ PRE-LOGIN SECURITY MONITOR INSTALLER
echo ==========================================
echo This installs monitoring that starts BEFORE anyone logs in
echo and detects wrong password attempts at the login screen.
echo ==========================================

REM Check administrator privileges
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ ERROR: Must run as Administrator
    echo Right-click and select "Run as administrator"
    pause
    exit /b 1
)

echo ✅ Administrator privileges confirmed
echo.

REM Get current directory and find Python
set "SCRIPT_DIR=%~dp0"
set "PYTHON_PATH=%SCRIPT_DIR%venv\Scripts\python.exe"

if exist "%PYTHON_PATH%" (
    echo ✅ Found Python in virtual environment
) else (
    where python >nul 2>&1
    if %errorlevel% == 0 (
        set "PYTHON_PATH=python"
        echo ✅ Using system Python
    ) else (
        echo ❌ Python not found - please install Python first
        pause
        exit /b 1
    )
)

echo 📁 Directory: %SCRIPT_DIR%
echo 🐍 Python: %PYTHON_PATH%
echo.

echo 🔧 Installing startup task...

REM Remove any existing tasks
schtasks /delete /tn "LoginSecurityMonitor" /f >nul 2>&1
schtasks /delete /tn "AnomalyDetection" /f >nul 2>&1

REM Create the main startup task (runs before login)
schtasks /create /tn "LoginSecurityMonitor" /tr "\"%PYTHON_PATH%\" \"%SCRIPT_DIR%startup_monitor.py\"" /sc onstart /ru SYSTEM /rl highest /f /delay 0000:30

if %errorlevel% == 0 (
    echo ✅ Main startup task created
) else (
    echo ❌ Failed to create main task
    goto :error
)

REM Create backup registry entry
echo 🔧 Adding registry backup entry...
reg add "HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\Run" /v "LoginSecurityMonitor" /t REG_SZ /d "\"%PYTHON_PATH%\" \"%SCRIPT_DIR%startup_monitor.py\"" /f >nul 2>&1

if %errorlevel% == 0 (
    echo ✅ Registry backup entry added
) else (
    echo ⚠️ Registry entry failed (task scheduler will still work)
)

echo.
echo ✅ INSTALLATION COMPLETE!
echo ==========================================
echo 🛡️ Your system is now protected with:
echo.
echo   ✅ Pre-login monitoring (starts before user login)
echo   ✅ Real-time wrong password detection
echo   ✅ Immediate email alerts
echo   ✅ Stealth webcam capture
echo   ✅ Automatic user blocking after 3 attempts
echo   ✅ Windows Event ID 4625 monitoring
echo.
echo 📧 Email alerts sent to: praga.jv@gmail.com
echo.
echo 🚀 NEXT STEPS:
echo   1. RESTART your computer to activate protection
echo   2. Test by entering wrong passwords at login screen
echo   3. Check your email for alerts
echo.
echo ⚠️ IMPORTANT: Keep this folder in its current location
echo    Moving it will break the automatic startup.
echo.
pause
exit /b 0

:error
echo.
echo ❌ INSTALLATION FAILED
echo Please check that you're running as Administrator
echo and try again.
pause
exit /b 1
