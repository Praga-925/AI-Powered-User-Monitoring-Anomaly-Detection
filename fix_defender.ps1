# Add Windows Defender Exclusions for Ngrok - Run as Administrator

Write-Host ""
Write-Host "================================================================================"
Write-Host "  WINDOWS DEFENDER EXCLUSION SETUP FOR NGROK"
Write-Host "================================================================================"
Write-Host ""

# Check if running as administrator
$currentPrincipal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
$isAdmin = $currentPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "[ERROR] This script requires Administrator privileges!" -ForegroundColor Red
    Write-Host ""
    Write-Host "HOW TO RUN AS ADMINISTRATOR:"
    Write-Host "   1. Right-click PowerShell"
    Write-Host "   2. Select Run as Administrator"
    Write-Host "   3. Navigate to: D:\Mini Project\Anomoly_Detection"
    Write-Host "   4. Run: .\fix_defender.ps1"
    Write-Host ""
    Write-Host "OR double-click: run_defender_fix.bat"
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit
}

Write-Host "[OK] Running as Administrator" -ForegroundColor Green
Write-Host ""

# Folders to exclude
$projectPath = "D:\Mini Project\Anomoly_Detection"
$venvPath = Join-Path $projectPath "venv"
$pythonPath1 = "$env:LOCALAPPDATA\Programs\Python\Python310\Lib\site-packages\pyngrok"
$pythonPath2 = "D:\Mini Project\Anomoly_Detection\venv\Lib\site-packages\pyngrok"
$userNgrok = "$env:USERPROFILE\.ngrok2"

Write-Host "Adding Windows Defender exclusions..." -ForegroundColor Cyan
Write-Host ""

# Add exclusions
$paths = @($projectPath, $venvPath, $pythonPath1, $pythonPath2, $userNgrok)

foreach ($path in $paths) {
    if (Test-Path $path -ErrorAction SilentlyContinue) {
        Write-Host "   Adding: $path" -ForegroundColor White
        try {
            Add-MpPreference -ExclusionPath $path -ErrorAction Stop
            Write-Host "   [OK] Added successfully" -ForegroundColor Green
        }
        catch {
            Write-Host "   [WARN] Already excluded: $path" -ForegroundColor Yellow
        }
    }
    else {
        Write-Host "   [SKIP] Not found: $path" -ForegroundColor Gray
    }
    Write-Host ""
}

Write-Host "================================================================================"
Write-Host "  EXCLUSIONS ADDED!" -ForegroundColor Green
Write-Host "================================================================================"
Write-Host ""
Write-Host "Next Steps:"
Write-Host "   1. Close this window"
Write-Host "   2. Close your PowerShell"
Write-Host "   3. Open NEW PowerShell"
Write-Host "   4. Test ngrok:"
Write-Host "      cd D:\Mini Project\Anomoly_Detection"
Write-Host "      .\venv\Scripts\Activate.ps1"
Write-Host "      python setup_ngrok.py test"
Write-Host ""
Write-Host "================================================================================"
Write-Host ""
Read-Host "Press Enter to close"
