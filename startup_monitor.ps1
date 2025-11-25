# Enhanced Startup Script for Anomaly Detection System
# Runs with proper error handling and logging

$scriptDir = "D:\Anomoly_Detection"
$logFile = Join-Path $scriptDir "startup.log"

function Write-Log {
    param($Message)
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    "$timestamp - $Message" | Out-File -FilePath $logFile -Append
    Write-Host "$timestamp - $Message"
}

try {
    Write-Log "Starting Anomaly Detection System..."
    Set-Location $scriptDir
ECHO is off.
    # Check if Python is available
    if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
        Write-Log "ERROR: Python not found in PATH"
        exit 1
    }
ECHO is off.
    # Check if main.py exists
    if (-not (Test-Path "main.py")) {
        Write-Log "ERROR: main.py not found in $scriptDir"
        exit 1
    }
ECHO is off.
    Write-Log "Launching monitoring system..."
    Start-Process -FilePath "python" -ArgumentList "main.py", "--silent" -WindowStyle Hidden
    Write-Log "Anomaly Detection System started successfully"
ECHO is off.
} catch {
    Write-Log "ERROR: $_"
    exit 1
}
