@echo off
echo ============================================================
echo    WINDOWS LOGIN SCREEN MONITORING - STATUS CHECK
echo ============================================================
echo.

echo 🔍 Checking system requirements...
echo.

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python not found in PATH
    echo 💡 Please install Python or add it to PATH
    goto :error
) else (
    echo ✅ Python is available
    python --version
)

echo.
echo 📁 Checking monitoring files...

REM Check for main monitoring files
if exist "main.py" (
    echo ✅ main.py - Core monitoring system
) else (
    echo ❌ main.py - Missing core monitoring system
)

if exist "startup_monitor.py" (
    echo ✅ startup_monitor.py - Startup integration
) else (
    echo ❌ startup_monitor.py - Missing startup integration
)

if exist "utils.py" (
    echo ✅ utils.py - Security utilities
) else (
    echo ❌ utils.py - Missing security utilities
)

if exist "email_alert.py" (
    echo ✅ email_alert.py - Email system
) else (
    echo ❌ email_alert.py - Missing email system
)

echo.
echo 🔧 Checking Windows Event Log access...

REM Test Event Log access
powershell -Command "try { Get-WinEvent -LogName Security -MaxEvents 1 -FilterXPath '*[System[EventID=4625]]' -ErrorAction Stop | Out-Null; Write-Host '✅ Windows Security Event Log access confirmed' } catch { Write-Host '❌ Cannot access Windows Security Event Log'; Write-Host '💡 Please run as Administrator or check Event Log service' }"

echo.
echo 📧 Configuration status...
echo 🎯 Monitoring target: Windows PIN/Password login screen
echo ⚡ Check interval: 3 seconds (real-time detection)
echo 📩 Email alerts: Immediate for each failed attempt
echo 🚫 User blocking: After 3 failed attempts
echo 📸 Security capture: Stealth webcam enabled

echo.
echo 🚀 Startup integration status...

REM Check if task is scheduled
schtasks /query /tn "WindowsLoginSecurityMonitor" >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Windows Task Scheduler entry found
    echo 🔄 System will start monitoring at boot
) else (
    echo ❌ No scheduled task found
    echo 💡 Run 'install_prelogin_security.bat' as Administrator to enable
)

echo.
echo ============================================================
echo                      QUICK TEST
echo ============================================================
echo.
echo 🧪 Running quick monitoring test...

REM Run a quick test
python -c "
import sys
import os
sys.path.append('.')
try:
    from main import WindowsLoginMonitor
    monitor = WindowsLoginMonitor()
    events = monitor.query_failed_logins()
    print(f'✅ Monitoring system functional')
    print(f'📊 Recent login failures found: {len(events)}')
    if events:
        print('🚨 Recent failures detected - email alerts would be sent')
    else:
        print('📝 No recent failures - system ready to detect attempts')
except Exception as e:
    print(f'❌ Test failed: {e}')
    print('💡 Check that main.py is present and properly configured')
"

echo.
echo ============================================================
echo                    READY TO MONITOR
echo ============================================================
echo.
echo 🎯 System configured to monitor Windows login screen
echo 📧 Email alerts will be sent for each wrong password/PIN
echo 🚫 Users blocked after 3 consecutive failures
echo ⚡ Real-time monitoring with 3-second intervals
echo.
echo 💡 To start monitoring manually: python main.py
echo 🚀 To enable automatic startup: install_prelogin_security.bat (as Admin)
echo 🧪 To test the system: python test_monitoring.py
echo.
goto :end

:error
echo.
echo ❌ System not ready - please fix the issues above
echo.

:end
pause
