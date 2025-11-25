@echo off
echo 🔍 Checking Anomaly Detection System status...

tasklist /fi "imagename eq python.exe" /fo table | findstr main.py
if %errorLevel% == 0 (
    echo ✅ Anomaly Detection System is running
) else (
    echo ❌ Anomaly Detection System is not running
    echo 💡 Try running: "D:\Anomoly_Detection\startup_monitor.bat"
)

pause
