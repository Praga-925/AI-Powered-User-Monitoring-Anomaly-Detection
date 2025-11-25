@echo off
REM ============================================================================
REM   Quick Test: Ngrok + Email + Dashboard
REM ============================================================================

echo.
echo ================================================================================
echo   🧪 COMPLETE SYSTEM TEST
echo ================================================================================
echo.

REM Test 1: Ngrok
echo [TEST 1/3] 🌐 Testing Ngrok...
if exist "ngrok.exe" (
    echo ✅ Ngrok executable found
    
    REM Check if already running
    curl -s http://127.0.0.1:4040/api/tunnels >nul 2>&1
    if %ERRORLEVEL% EQU 0 (
        echo ✅ Ngrok is already running
    ) else (
        echo 🚀 Starting ngrok...
        start /B ngrok.exe http 5000
        timeout /t 5 /nobreak >nul
        echo ✅ Ngrok started
    )
) else (
    echo ❌ Ngrok executable not found!
    echo 💡 Run: .\LAUNCH_SYSTEM.bat to download automatically
)
echo.

REM Test 2: Get Public URL
echo [TEST 2/3] 🔗 Getting Public URL...
call venv\Scripts\activate.bat
python test_ngrok.py
echo.

REM Test 3: Email
echo [TEST 3/3] 📧 Testing Email...
set EMAIL_PASS=yvpqatrafnzwxoie
python test_gmail_auth.py
echo.

echo ================================================================================
echo   ✅ TEST COMPLETE
echo ================================================================================
echo.
echo 💡 If all tests passed, you're ready to launch:
echo    .\LAUNCH_SYSTEM.bat
echo.
pause
