@echo off
echo 📊 LOGIN SECURITY MONITOR - STATUS CHECK
echo ========================================
echo Checking if the pre-login security monitor is running...
echo ========================================
echo.

REM Check if the scheduled task exists and is running
echo 🔍 Checking Windows Task Scheduler...
schtasks /query /tn "LoginSecurityMonitor" >nul 2>&1
if %errorlevel% == 0 (
    echo ✅ Task "LoginSecurityMonitor" is installed
    
    REM Get task status
    for /f "tokens=2 delims=:" %%i in ('schtasks /query /tn "LoginSecurityMonitor" /fo list ^| find "Status:"') do (
        set TASK_STATUS=%%i
    )
    echo    Status: %TASK_STATUS%
) else (
    echo ❌ Task "LoginSecurityMonitor" not found
    echo    Run install_prelogin_security.bat to install
)

echo.
echo 🔍 Checking registry entry...
reg query "HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\Run" /v "LoginSecurityMonitor" >nul 2>&1
if %errorlevel% == 0 (
    echo ✅ Registry backup entry exists
) else (
    echo ⚠️ Registry backup entry not found
)

echo.
echo 🔍 Checking for running processes...
tasklist /fi "imagename eq python.exe" | find "python.exe" >nul
if %errorlevel% == 0 (
    echo ✅ Python processes are running
    tasklist /fi "imagename eq python.exe"
) else (
    echo ⚠️ No Python processes detected
)

echo.
echo 🔍 Checking log files...
if exist "logs\startup_monitor_*.log" (
    echo ✅ Startup monitor log files found:
    dir /b logs\startup_monitor_*.log
    echo.
    echo 📖 Latest log entries:
    for /f %%i in ('dir /b /o-d logs\startup_monitor_*.log') do (
        echo --- %%i ---
        type "logs\%%i" | more
        goto :log_shown
    )
    :log_shown
) else (
    echo ⚠️ No startup monitor log files found
)

echo.
echo 🔍 Checking alert files...
if exist "alerts\*.json" (
    echo ✅ Alert files found:
    dir /b alerts\*.json
) else (
    echo ℹ️ No alert files (no security events detected yet)
)

echo.
echo 🔍 Checking configuration files...
if exist "config\startup_config.json" (
    echo ✅ Startup configuration exists
) else (
    echo ⚠️ Startup configuration not found
)

echo.
echo ========================================
echo 📊 STATUS SUMMARY
echo ========================================
echo ✅ = Working correctly
echo ⚠️ = Warning (may still work)
echo ❌ = Problem detected
echo ℹ️ = Information only
echo.
echo 💡 If you see issues:
echo    1. Run install_prelogin_security.bat as Administrator
echo    2. Restart your computer
echo    3. Run test_startup_monitor.bat to test manually
echo.
pause
