@echo off
REM Ngrok Configuration Batch Script
REM This adds ngrok authtoken without triggering antivirus

echo ================================================================================
echo NGROK AUTHTOKEN CONFIGURATION
echo ================================================================================
echo.
echo This will configure ngrok for remote access to your dashboard.
echo.
echo Your authtoken: 2qIJf3t2xYgAZjfRDnSDnFnvqg5_5gnL4zSzmBCdRroPcA4yg
echo.

REM Create ngrok config directory if it doesn't exist
if not exist "%USERPROFILE%\.ngrok2" mkdir "%USERPROFILE%\.ngrok2"

REM Create or update ngrok config file
echo version: "2"> "%USERPROFILE%\.ngrok2\ngrok.yml"
echo authtoken: 2qIJf3t2xYgAZjfRDnSDnFnvqg5_5gnL4zSzmBCdRroPcA4yg>> "%USERPROFILE%\.ngrok2\ngrok.yml"
echo web_addr: 127.0.0.1:4040>> "%USERPROFILE%\.ngrok2\ngrok.yml"

echo.
echo ================================================================================
echo CONFIGURATION COMPLETE!
echo ================================================================================
echo.
echo Ngrok authtoken has been saved to: %USERPROFILE%\.ngrok2\ngrok.yml
echo.
echo You can now start your system and ngrok will work automatically!
echo.
echo Next step: Run the system
echo   python master_launcher.py
echo.
pause
