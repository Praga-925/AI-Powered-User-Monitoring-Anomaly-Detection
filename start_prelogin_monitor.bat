@echo off
REM Pre-Login Security Monitor Startup Script
REM This batch file launches the pre-login monitoring system silently

title Pre-Login Security Monitor

REM Change to the script directory
cd /d "%~dp0"

REM Log startup attempt
echo [%date% %time%] Starting Pre-Login Security Monitor... >> logs\startup.log

REM Try to run with Python (try different Python commands)
python launch_prelogin_monitor.py --silent 2>>logs\startup_errors.log
if %ERRORLEVEL% NEQ 0 (
    python3 launch_prelogin_monitor.py --silent 2>>logs\startup_errors.log
)
if %ERRORLEVEL% NEQ 0 (
    py launch_prelogin_monitor.py --silent 2>>logs\startup_errors.log
)

REM Log completion
echo [%date% %time%] Pre-Login Security Monitor startup completed with exit code %ERRORLEVEL% >> logs\startup.log

REM If we get here and it's not running in silent mode, pause to see any errors
if not "%1"=="--silent" (
    echo.
    echo Pre-Login Security Monitor has stopped.
    echo Check logs\startup.log and logs\startup_errors.log for details.
    pause
)
