# Run Pre-Login Monitor with Administrator Privileges
# This script ensures the pre-login monitor has proper Event Log access

param(
    [switch]$Test
)

# Check if running as Administrator
function Test-IsAdmin {
    try {
        $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
        $principal = New-Object Security.Principal.WindowsPrincipal($identity)
        return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    } catch {
        return $false
    }
}

# Get the script directory
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PythonScript = if ($Test) { "test_prelogin_monitor.py" } else { "prelogin_monitor.py" }
$PythonScriptPath = Join-Path $ScriptDir $PythonScript

Write-Host "🛡️ Pre-Login Security Monitor - Administrator Launcher" -ForegroundColor Cyan
Write-Host "=" * 60 -ForegroundColor Cyan

# Check if we're running as Administrator
if (-not (Test-IsAdmin)) {
    Write-Host "⚠️ Not running as Administrator" -ForegroundColor Yellow
    Write-Host "🔄 Relaunching with Administrator privileges..." -ForegroundColor Cyan
    
    try {
        $arguments = "-NoProfile -ExecutionPolicy Bypass -File `"$($MyInvocation.MyCommand.Path)`""
        if ($Test) {
            $arguments += " -Test"
        }
        
        Start-Process PowerShell -ArgumentList $arguments -Verb RunAs -Wait
        exit
    } catch {
        Write-Host "❌ Failed to launch as Administrator: $_" -ForegroundColor Red
        Write-Host "Please manually run this script as Administrator" -ForegroundColor Yellow
        pause
        exit 1
    }
}

Write-Host "✅ Running with Administrator privileges" -ForegroundColor Green

# Change to script directory
Set-Location $ScriptDir
Write-Host "📁 Working directory: $ScriptDir" -ForegroundColor White

# Test Event Log access
Write-Host "`n🔍 Testing Event Log access with Administrator privileges..." -ForegroundColor Cyan
try {
    $testEvent = Get-WinEvent -LogName Security -MaxEvents 1 -ErrorAction Stop
    Write-Host "✅ Event Log access: SUCCESS" -ForegroundColor Green
} catch {
    Write-Host "❌ Event Log access: FAILED - $_" -ForegroundColor Red
    Write-Host "💡 You may need to enable audit policies" -ForegroundColor Yellow
}

# Find Python executable
Write-Host "`n🐍 Locating Python executable..." -ForegroundColor Cyan
$pythonPaths = @("python", "python3", "py")
$pythonExe = $null

foreach ($path in $pythonPaths) {
    try {
        $version = & $path --version 2>$null
        if ($LASTEXITCODE -eq 0) {
            $pythonExe = $path
            Write-Host "✅ Found Python: $path ($version)" -ForegroundColor Green
            break
        }
    } catch {
        continue
    }
}

if (-not $pythonExe) {
    Write-Host "❌ Python not found in PATH" -ForegroundColor Red
    Write-Host "Please ensure Python is installed and accessible" -ForegroundColor Yellow
    pause
    exit 1
}

# Check if the Python script exists
if (-not (Test-Path $PythonScriptPath)) {
    Write-Host "❌ Python script not found: $PythonScriptPath" -ForegroundColor Red
    pause
    exit 1
}

Write-Host "✅ Python script found: $PythonScript" -ForegroundColor Green

# Run the Python script
Write-Host "`n🚀 Starting Pre-Login Security Monitor..." -ForegroundColor Cyan
Write-Host "=" * 60 -ForegroundColor Cyan

try {
    if ($Test) {
        Write-Host "🧪 Running in TEST mode" -ForegroundColor Yellow
        & $pythonExe $PythonScriptPath
    } else {
        Write-Host "🔍 Starting REAL-TIME monitoring" -ForegroundColor Green
        Write-Host "📸 Silent webcam capture enabled" -ForegroundColor Green
        Write-Host "📧 Immediate email alerts enabled" -ForegroundColor Green
        Write-Host "🗃️ MongoDB Atlas logging enabled" -ForegroundColor Green
        Write-Host "`n⏹️ Press Ctrl+C to stop monitoring" -ForegroundColor Yellow
        Write-Host ("=" * 60) -ForegroundColor Cyan
        
        & $pythonExe $PythonScriptPath
    }
} catch {
    Write-Host "`n❌ Error running Python script: $_" -ForegroundColor Red
    Write-Host "💡 Check the logs for more details" -ForegroundColor Yellow
} finally {
    if (-not $Test) {
        Write-Host "`n👋 Pre-Login Security Monitor stopped" -ForegroundColor Cyan
        pause
    }
}
