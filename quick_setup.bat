@echo off
echo 🚀 Quick Setup for Anomaly Detection System
echo.
echo Current directory: %CD%
echo.

if not "%CD%"=="D:\Anomoly_Detection" (
    echo ⚠️ Changing to correct directory...
    d:
    cd Anomoly_Detection
)

echo ✅ Now in correct directory: %CD%
echo.

echo 📋 Available installation files:
dir *.bat

echo.
echo 🔧 To install automatic startup monitoring:
echo    1. Right-click this window and "Run as Administrator"
echo    2. Type: .\install_startup.bat
echo    3. Follow the prompts
echo.
echo 🔍 To check system status:
echo    Type: .\check_status.bat
echo.
pause
