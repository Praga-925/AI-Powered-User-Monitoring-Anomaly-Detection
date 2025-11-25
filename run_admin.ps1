# Run Pre-Login Monitor with Administrator Privileges
param([switch]$Test)

function Test-IsAdmin {
    try {
        $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
        $principal = New-Object Security.Principal.WindowsPrincipal($identity)
        return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    } catch {
        return $false
    }
}

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PythonScript = if ($Test) { "test_prelogin_monitor.py" } else { "prelogin_monitor.py" }
$PythonScriptPath = Join-Path $ScriptDir $PythonScript

Write-Host "Pre-Login Security Monitor - Administrator Launcher" -ForegroundColor Cyan

if (-not (Test-IsAdmin)) {
    Write-Host "Not running as Administrator - Relaunching..." -ForegroundColor Yellow
    try {
        $arguments = "-NoProfile -ExecutionPolicy Bypass -File `"$($MyInvocation.MyCommand.Path)`""
        if ($Test) { $arguments += " -Test" }
        Start-Process PowerShell -ArgumentList $arguments -Verb RunAs -Wait
        exit
    } catch {
        Write-Host "Failed to launch as Administrator: $_" -ForegroundColor Red
        pause
        exit 1
    }
}

Write-Host "Running with Administrator privileges" -ForegroundColor Green
Set-Location $ScriptDir

# Test Event Log access
Write-Host "Testing Event Log access..." -ForegroundColor Cyan
try {
    $testEvent = Get-WinEvent -LogName Security -MaxEvents 1 -ErrorAction Stop
    Write-Host "Event Log access: SUCCESS" -ForegroundColor Green
} catch {
    Write-Host "Event Log access: FAILED - $_" -ForegroundColor Red
}

# Find Python
$pythonPaths = @("python", "python3", "py")
$pythonExe = $null
foreach ($path in $pythonPaths) {
    try {
        $version = & $path --version 2>$null
        if ($LASTEXITCODE -eq 0) {
            $pythonExe = $path
            Write-Host "Found Python: $path" -ForegroundColor Green
            break
        }
    } catch { continue }
}

if (-not $pythonExe) {
    Write-Host "Python not found" -ForegroundColor Red
    pause
    exit 1
}

if (-not (Test-Path $PythonScriptPath)) {
    Write-Host "Python script not found: $PythonScript" -ForegroundColor Red
    pause
    exit 1
}

Write-Host "Starting Pre-Login Security Monitor..." -ForegroundColor Cyan
try {
    & $pythonExe $PythonScriptPath
} catch {
    Write-Host "Error: $_" -ForegroundColor Red
} finally {
    if (-not $Test) { pause }
}
