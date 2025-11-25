@echo off
REM ============================================================================
REM Run PowerShell script as Administrator
REM ============================================================================

echo.
echo ================================================================================
echo   🛡️  RUNNING WINDOWS DEFENDER FIX AS ADMINISTRATOR
echo ================================================================================
echo.
echo This will open a new window with administrator privileges...
echo.

PowerShell -Command "Start-Process PowerShell -ArgumentList '-ExecutionPolicy Bypass -File ""%~dp0fix_defender.ps1""' -Verb RunAs"

echo.
echo ✅ Admin window opened
echo.
echo 📋 Follow the instructions in the admin window
echo.
pause
