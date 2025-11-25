@echo off
echo ========================================
echo MASTER LAUNCHER - QUICK START
echo ========================================
echo.
echo This will start the complete system with:
echo   ✅ Location tracking in emails
echo   ✅ Working ngrok buttons
echo   ✅ No webcam (disabled)
echo.
echo Press any key to start...
pause > nul

echo.
echo [1/2] Activating virtual environment...
call .\venv\Scripts\activate.bat

echo.
echo [2/2] Starting master launcher...
echo.
python master_launcher.py

pause
