@echo off
echo 🔍 TESTING PRE-LOGIN SECURITY MONITOR
echo ====================================
echo This will test the startup monitor to ensure it works correctly
echo before you install it for automatic startup.
echo ====================================
echo.

REM Find Python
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
        echo ❌ Python not found
        pause
        exit /b 1
    )
)

echo 📁 Directory: %SCRIPT_DIR%
echo 🐍 Python: %PYTHON_PATH%
echo.

echo 🧪 Starting test run of startup monitor...
echo Press Ctrl+C to stop the test
echo.

REM Run the startup monitor in test mode
"%PYTHON_PATH%" "%SCRIPT_DIR%startup_monitor.py"

echo.
echo 🏁 Test completed
pause
