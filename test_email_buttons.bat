@echo off
echo ========================================
echo Testing Email Buttons with Ngrok
echo ========================================
echo.

REM Check if Flask is running
echo [1/3] Checking Flask server...
curl -s http://localhost:5000 > nul 2>&1
if %errorlevel% neq 0 (
    echo WARNING: Flask server not running!
    echo Please start the system first: python main.py
    echo.
    pause
    exit /b 1
)
echo ✅ Flask server is running
echo.

REM Check if ngrok is running
echo [2/3] Checking Ngrok tunnel...
curl -s http://127.0.0.1:4040/api/tunnels > nul 2>&1
if %errorlevel% neq 0 (
    echo WARNING: Ngrok not running!
    echo Starting ngrok...
    start /B ngrok http 5000
    timeout /t 5 /nobreak > nul
)
echo ✅ Ngrok is running
echo.

REM Run the test
echo [3/3] Running email button test...
python test_email_buttons.py

echo.
echo ========================================
echo Test Complete
echo ========================================
pause
