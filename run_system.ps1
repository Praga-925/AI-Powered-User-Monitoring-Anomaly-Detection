#!/usr/bin/env powershell

# PowerShell script to launch the complete anomaly detection system

Write-Host "===============================================================================" -ForegroundColor Green
Write-Host "🛡️  ANOMALY DETECTION SYSTEM - ONE-CLICK LAUNCHER" -ForegroundColor Cyan
Write-Host "🚀 Starting Complete AI-Powered Security Platform" -ForegroundColor Yellow
Write-Host "===============================================================================" -ForegroundColor Green

# Change to script directory
Set-Location $PSScriptRoot

# Activate virtual environment
Write-Host "[INIT] Activating virtual environment..." -ForegroundColor Blue
try {
    & ".\venv\Scripts\Activate.ps1"
    Write-Host "[INIT] ✅ Virtual environment activated" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] ❌ Failed to activate virtual environment!" -ForegroundColor Red
    Write-Host "[FIX] Please run: python -m venv venv" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Check/install dependencies
Write-Host "[DEPS] Checking dependencies..." -ForegroundColor Blue
pip install -q -r requirements.txt

# Run the master launcher
Write-Host "[LAUNCH] 🚀 Starting master system..." -ForegroundColor Blue
python master_launcher.py

# Pause on exit
Write-Host ""
Write-Host "System stopped. Press any key to exit..." -ForegroundColor Yellow
Read-Host
