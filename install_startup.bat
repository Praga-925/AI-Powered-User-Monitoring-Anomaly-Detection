@echo off
REM Enhanced Startup Script for Pre-Login Security Monitoring
REM This script sets up automatic startup monitoring BEFORE user login

echo ============================================================
echo     🛡️ LOGIN SCREEN SECURITY - STARTUP INSTALLER
echo ============================================================
echo This will install the security system to run automatically
echo at Windows startup, BEFORE anyone logs in to monitor the
echo actual Windows login screen for wrong password attempts.
echo ============================================================
echo.

REM Check if running as administrator
net session >nul 2>&1
if %errorLevel% == 0 (
    echo ✅ Running with Administrator privileges
) else (
    echo ❌ ERROR: This script must be run as Administrator
    echo 💡 Right-click and select "Run as administrator"
    pause
    exit /b 1
)

echo.
echo 📁 Setting up installation paths...

REM Get current directory and Python path
set "SCRIPT_DIR=%~dp0"
set "PYTHON_PATH=%SCRIPT_DIR%venv\Scripts\python.exe"

REM Check if virtual environment exists
if exist "%PYTHON_PATH%" (
    echo ✅ Found Python virtual environment
) else (
    REM Try system Python
    where python >nul 2>&1
    if %errorlevel% == 0 (
        set "PYTHON_PATH=python"
        echo ✅ Using system Python
    ) else (
        echo ❌ ERROR: Python not found
        echo Please ensure Python is installed or virtual environment is set up
        pause
        exit /b 1
    )
)

echo 📍 Script directory: %SCRIPT_DIR%
echo 🐍 Python path: %PYTHON_PATH%
echo.

echo.
echo 📋 Setting up Windows startup monitoring...

REM Get current directory
set SCRIPT_DIR=%~dp0
set SCRIPT_DIR=%SCRIPT_DIR:~0,-1%

echo 📁 Install directory: %SCRIPT_DIR%

REM Create startup batch file
echo 📝 Creating startup batch file...
(
echo @echo off
echo REM Auto-generated startup script for Anomaly Detection
echo cd /d "%SCRIPT_DIR%"
echo start /min python main.py --silent
echo exit
) > "%SCRIPT_DIR%\startup_monitor.bat"

echo ✅ Created: startup_monitor.bat

REM Create advanced PowerShell startup script
echo 📝 Creating PowerShell startup script...
(
echo # Enhanced Startup Script for Anomaly Detection System
echo # Runs with proper error handling and logging
echo.
echo $scriptDir = "%SCRIPT_DIR%"
echo $logFile = Join-Path $scriptDir "startup.log"
echo.
echo function Write-Log {
echo     param($Message^)
echo     $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
echo     "$timestamp - $Message" ^| Out-File -FilePath $logFile -Append
echo     Write-Host "$timestamp - $Message"
echo }
echo.
echo try {
echo     Write-Log "Starting Anomaly Detection System..."
echo     Set-Location $scriptDir
echo     
echo     # Check if Python is available
echo     if (-not (Get-Command python -ErrorAction SilentlyContinue^)^) {
echo         Write-Log "ERROR: Python not found in PATH"
echo         exit 1
echo     }
echo     
echo     # Check if main.py exists
echo     if (-not (Test-Path "main.py"^)^) {
echo         Write-Log "ERROR: main.py not found in $scriptDir"
echo         exit 1
echo     }
echo     
echo     Write-Log "Launching monitoring system..."
echo     Start-Process -FilePath "python" -ArgumentList "main.py", "--silent" -WindowStyle Hidden
echo     Write-Log "Anomaly Detection System started successfully"
echo     
echo } catch {
echo     Write-Log "ERROR: $_"
echo     exit 1
echo }
) > "%SCRIPT_DIR%\startup_monitor.ps1"

echo ✅ Created: startup_monitor.ps1

REM Create Windows Service installer
echo 📝 Creating Windows Task Scheduler entry...

REM Delete existing task if it exists
schtasks /delete /tn "AnomalyDetectionStartup" /f >nul 2>&1

REM Create new startup task
schtasks /create /tn "AnomalyDetectionStartup" /tr "\"%SCRIPT_DIR%\startup_monitor.bat\"" /sc onstart /ru SYSTEM /rl HIGHEST /f

if %errorLevel% == 0 (
    echo ✅ Task Scheduler entry created successfully
    echo 📋 Task Name: AnomalyDetectionStartup
    echo 🔧 Trigger: At system startup
    echo 👤 Run As: SYSTEM (for Event Log access)
    echo 🔑 Privilege: Highest
) else (
    echo ❌ Failed to create Task Scheduler entry
)

REM Create registry entry for current user startup (backup method)
echo 📝 Adding registry startup entry...
reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v "AnomalyDetection" /t REG_SZ /d "\"%SCRIPT_DIR%\startup_monitor.bat\"" /f >nul 2>&1

if %errorLevel% == 0 (
    echo ✅ Registry startup entry added
) else (
    echo ⚠️ Failed to add registry startup entry
)

REM Create startup verification script
echo 📝 Creating startup verification...
(
echo @echo off
echo echo 🔍 Checking Anomaly Detection System status...
echo.
echo tasklist /fi "imagename eq python.exe" /fo table ^| findstr main.py
echo if %%errorLevel%% == 0 (
echo     echo ✅ Anomaly Detection System is running
echo ^) else (
echo     echo ❌ Anomaly Detection System is not running
echo     echo 💡 Try running: "%SCRIPT_DIR%\startup_monitor.bat"
echo ^)
echo.
echo pause
) > "%SCRIPT_DIR%\check_status.bat"

echo ✅ Created: check_status.bat

echo.
echo ============================================================
echo     🎯 STARTUP INSTALLATION COMPLETE
echo ============================================================
echo.
echo ✅ The Anomaly Detection System will now start automatically:
echo    • At Windows startup (via Task Scheduler)
echo    • With SYSTEM privileges (for Event Log access)
echo    • In silent background mode
echo.
echo 📋 Files created:
echo    • startup_monitor.bat (Simple startup script)
echo    • startup_monitor.ps1 (Advanced PowerShell script)
echo    • check_status.bat (Status checker)
echo.
echo 🔧 Management commands:
echo    • Run check_status.bat to verify system status
echo    • Use Task Scheduler to manage the startup task
echo    • Check startup.log for startup diagnostics
echo.
echo 🛡️ The system will monitor for:
echo    • Wrong password attempts (real-time)
echo    • Unknown user login attempts
echo    • System anomalies and suspicious activity
echo    • Silent webcam capture during security events
echo.
echo 📧 Email alerts will be sent immediately when threats are detected!
echo.
echo 💡 NEXT STEPS:
echo    1. Restart your computer to test automatic startup
echo    2. Check your email for system reports
echo    3. Run check_status.bat to verify operation
echo.
pause
