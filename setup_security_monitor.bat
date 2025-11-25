@echo off
echo =========================================
echo Windows Event ID 4625 Monitor Setup
echo =========================================

REM Check if running as administrator
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ERROR: This script must be run as Administrator
    echo Right-click on this file and select "Run as administrator"
    pause
    exit /b 1
)

echo ✅ Running with Administrator privileges

REM Create Task Scheduler entry for Event ID 4625
echo 📅 Creating Task Scheduler entry...

schtasks /create /tn "SecurityMonitor_FailedLogin" /tr "python.exe \"d:\Anomoly_Detection\windows_login_monitor.py\"" /sc onevent /ec Security /mo "*[System[Provider[@Name='Microsoft-Windows-Security-Auditing'] and EventID=4625]]" /ru SYSTEM /f

if %errorLevel% equ 0 (
    echo ✅ Task Scheduler entry created successfully
) else (
    echo ❌ Failed to create Task Scheduler entry
    echo Make sure Windows Event Log service is running
)

REM Enable Security Auditing for Failed Logons
echo 🔐 Enabling Security Auditing for Failed Logons...

auditpol /set /subcategory:"Logon" /success:enable /failure:enable

if %errorLevel% equ 0 (
    echo ✅ Security auditing enabled for logon events
) else (
    echo ❌ Failed to enable security auditing
)

REM Verify the task was created
echo 📋 Verifying task creation...
schtasks /query /tn "SecurityMonitor_FailedLogin"

if %errorLevel% equ 0 (
    echo ✅ Task verification successful
    echo.
    echo 🎯 SETUP COMPLETE!
    echo.
    echo The system will now automatically:
    echo - Monitor for Event ID 4625 (failed login attempts)
    echo - Capture webcam images when triggered
    echo - Send email alerts with captured images
    echo - Store incident data in MongoDB
    echo - Execute configured security responses
    echo.
    echo ⚠️  IMPORTANT: Update config/security_config.json with your:
    echo    - Email credentials (Gmail App Password)
    echo    - MongoDB connection details
    echo    - Security action preferences
    echo.
    echo 🧪 To test the system, run: python windows_login_monitor.py
    echo.
) else (
    echo ❌ Task verification failed
    echo Please check Windows Event Log service and try again
)

echo 📊 Dashboard available at: http://localhost:5000/dashboard
echo 📝 Configuration file: config/security_config.json
echo 📁 Security captures will be stored in: security_captures/
echo 📋 Incident logs will be stored in: logs/

pause
