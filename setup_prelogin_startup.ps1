# Pre-Login Security Monitor Auto-Startup Script
# This script sets up automatic monitoring at Windows startup
# Requires Administrator privileges

param(
    [Parameter(Mandatory=$false)]
    [switch]$Install,
    
    [Parameter(Mandatory=$false)]
    [switch]$Uninstall,
    
    [Parameter(Mandatory=$false)]
    [switch]$Status,
    
    [Parameter(Mandatory=$false)]
    [switch]$Test
)

$TaskName = "PreLoginSecurityMonitor"
$ScriptPath = $PSScriptRoot
$PythonScript = Join-Path $ScriptPath "prelogin_monitor.py"
$LogPath = Join-Path $ScriptPath "logs\prelogin_startup.log"

# Ensure logs directory exists
$LogDir = Split-Path $LogPath -Parent
if (!(Test-Path $LogDir)) {
    New-Item -ItemType Directory -Path $LogDir -Force | Out-Null
}

function Write-LogMessage {
    param([string]$Message)
    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $LogMessage = "[$Timestamp] $Message"
    Write-Host $LogMessage
    Add-Content -Path $LogPath -Value $LogMessage
}

function Test-AdminPrivileges {
    $currentUser = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($currentUser)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

function Find-PythonExecutable {
    # Try to find Python executable
    $pythonPaths = @(
        "python",
        "python3",
        "C:\Python*\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python*\python.exe",
        "$env:PROGRAMFILES\Python*\python.exe"
    )
    
    foreach ($path in $pythonPaths) {
        try {
            if ($path -like "*\*") {
                $resolved = Get-ChildItem $path -ErrorAction SilentlyContinue | Select-Object -First 1
                if ($resolved) {
                    $testResult = & $resolved.FullName --version 2>$null
                    if ($?) {
                        return $resolved.FullName
                    }
                }
            } else {
                $testResult = & $path --version 2>$null
                if ($?) {
                    return $path
                }
            }
        } catch {
            continue
        }
    }
    
    return $null
}

function Install-PreLoginMonitoring {
    Write-LogMessage "Installing Pre-Login Security Monitor..."
    
    if (!(Test-AdminPrivileges)) {
        Write-LogMessage "ERROR: Administrator privileges required for installation"
        Write-Host "Please run PowerShell as Administrator and try again" -ForegroundColor Red
        return $false
    }
    
    # Find Python executable
    $PythonExe = Find-PythonExecutable
    if (!$PythonExe) {
        Write-LogMessage "ERROR: Python executable not found"
        Write-Host "Please ensure Python is installed and accessible from PATH" -ForegroundColor Red
        return $false
    }
    
    Write-LogMessage "Found Python: $PythonExe"
    
    # Verify the monitoring script exists
    if (!(Test-Path $PythonScript)) {
        Write-LogMessage "ERROR: Monitoring script not found: $PythonScript"
        return $false
    }
    
    # Create the scheduled task
    try {
        # Remove existing task if it exists
        $existingTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        if ($existingTask) {
            Write-LogMessage "Removing existing task..."
            Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
        }
        
        # Create task action
        $Action = New-ScheduledTaskAction -Execute $PythonExe -Argument "`"$PythonScript`"" -WorkingDirectory $ScriptPath
        
        # Create task trigger (at startup and at logon)
        $StartupTrigger = New-ScheduledTaskTrigger -AtStartup
        $LogonTrigger = New-ScheduledTaskTrigger -AtLogOn
        
        # Create task principal (run as SYSTEM with highest privileges)
        $Principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest
        
        # Create task settings
        $Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -DontStopOnIdleEnd -MultipleInstances IgnoreNew
        
        # Register the task
        Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger @($StartupTrigger, $LogonTrigger) -Principal $Principal -Settings $Settings -Description "Pre-Login Security Monitor - Real-time failed login detection with webcam capture"
        
        Write-LogMessage "✅ Pre-Login Security Monitor installed successfully"
        Write-LogMessage "Task will run at system startup and user logon"
        
        # Start the task immediately for testing
        Write-LogMessage "Starting monitoring task..."
        Start-ScheduledTask -TaskName $TaskName
        
        Write-Host "`n✅ Installation completed successfully!" -ForegroundColor Green
        Write-Host "The Pre-Login Security Monitor will now start automatically:" -ForegroundColor Cyan
        Write-Host "  • At Windows startup" -ForegroundColor Cyan
        Write-Host "  • When any user logs in" -ForegroundColor Cyan
        Write-Host "  • Running with SYSTEM privileges for full Event Log access" -ForegroundColor Cyan
        Write-Host "`n📋 To check status: .\setup_prelogin_startup.ps1 -Status" -ForegroundColor Yellow
        Write-Host "🗑️  To uninstall: .\setup_prelogin_startup.ps1 -Uninstall" -ForegroundColor Yellow
        
        return $true
        
    } catch {
        Write-LogMessage "ERROR: Failed to create scheduled task: $_"
        Write-Host "Failed to install scheduled task: $_" -ForegroundColor Red
        return $false
    }
}

function Uninstall-PreLoginMonitoring {
    Write-LogMessage "Uninstalling Pre-Login Security Monitor..."
    
    if (!(Test-AdminPrivileges)) {
        Write-LogMessage "ERROR: Administrator privileges required for uninstallation"
        Write-Host "Please run PowerShell as Administrator and try again" -ForegroundColor Red
        return $false
    }
    
    try {
        # Stop the task if it's running
        $runningTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        if ($runningTask -and $runningTask.State -eq "Running") {
            Write-LogMessage "Stopping running task..."
            Stop-ScheduledTask -TaskName $TaskName
            Start-Sleep -Seconds 3
        }
        
        # Remove the scheduled task
        $existingTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        if ($existingTask) {
            Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
            Write-LogMessage "✅ Pre-Login Security Monitor uninstalled successfully"
            Write-Host "✅ Pre-Login Security Monitor has been removed" -ForegroundColor Green
        } else {
            Write-LogMessage "No scheduled task found to remove"
            Write-Host "No scheduled task found to remove" -ForegroundColor Yellow
        }
        
        return $true
        
    } catch {
        Write-LogMessage "ERROR: Failed to uninstall: $_"
        Write-Host "Failed to uninstall: $_" -ForegroundColor Red
        return $false
    }
}

function Get-MonitoringStatus {
    Write-LogMessage "Checking Pre-Login Security Monitor status..."
    
    try {
        $task = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        
        if ($task) {
            $taskInfo = Get-ScheduledTaskInfo -TaskName $TaskName
            
            Write-Host "`n📊 Pre-Login Security Monitor Status" -ForegroundColor Cyan
            Write-Host "=" * 50 -ForegroundColor Cyan
            Write-Host "Task Name: $($task.TaskName)" -ForegroundColor White
            Write-Host "State: $($task.State)" -ForegroundColor $(if ($task.State -eq "Ready") { "Green" } elseif ($task.State -eq "Running") { "Yellow" } else { "Red" })
            Write-Host "Last Run Time: $($taskInfo.LastRunTime)" -ForegroundColor White
            Write-Host "Last Result: $($taskInfo.LastTaskResult)" -ForegroundColor $(if ($taskInfo.LastTaskResult -eq 0) { "Green" } else { "Red" })
            Write-Host "Next Run Time: $($taskInfo.NextRunTime)" -ForegroundColor White
            Write-Host "Number of Missed Runs: $($taskInfo.NumberOfMissedRuns)" -ForegroundColor White
            
            # Check if the process is actually running
            $pythonProcesses = Get-Process python* -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like "*prelogin_monitor.py*" }
            if ($pythonProcesses) {
                Write-Host "Active Monitoring Process: YES (PID: $($pythonProcesses[0].Id))" -ForegroundColor Green
            } else {
                Write-Host "Active Monitoring Process: NO" -ForegroundColor Yellow
            }
            
            # Show triggers
            Write-Host "`nTriggers:" -ForegroundColor Cyan
            foreach ($trigger in $task.Triggers) {
                Write-Host "  • $($trigger.CimClass.CimClassName): $($trigger.Enabled)" -ForegroundColor White
            }
            
            # Show recent log entries
            if (Test-Path $LogPath) {
                $recentLogs = Get-Content $LogPath -Tail 10 -ErrorAction SilentlyContinue
                if ($recentLogs) {
                    Write-Host "`nRecent Log Entries:" -ForegroundColor Cyan
                    $recentLogs | ForEach-Object { Write-Host "  $_" -ForegroundColor Gray }
                }
            }
            
        } else {
            Write-Host "❌ Pre-Login Security Monitor is not installed" -ForegroundColor Red
            Write-Host "Run with -Install parameter to set it up" -ForegroundColor Yellow
        }
        
    } catch {
        Write-LogMessage "ERROR: Failed to get status: $_"
        Write-Host "Failed to get status: $_" -ForegroundColor Red
    }
}

function Test-Monitoring {
    Write-LogMessage "Testing Pre-Login Security Monitor setup..."
    
    # Test 1: Check Python
    $PythonExe = Find-PythonExecutable
    if ($PythonExe) {
        Write-Host "✅ Python found: $PythonExe" -ForegroundColor Green
    } else {
        Write-Host "❌ Python not found" -ForegroundColor Red
        return
    }
    
    # Test 2: Check script exists
    if (Test-Path $PythonScript) {
        Write-Host "✅ Monitoring script exists: $PythonScript" -ForegroundColor Green
    } else {
        Write-Host "❌ Monitoring script not found: $PythonScript" -ForegroundColor Red
        return
    }
    
    # Test 3: Check Event Log access
    try {
        $testEvent = Get-WinEvent -LogName Security -MaxEvents 1 -ErrorAction Stop
        Write-Host "✅ Event Log access: OK" -ForegroundColor Green
    } catch {
        Write-Host "❌ Event Log access: DENIED (Administrator privileges may be required)" -ForegroundColor Red
    }
    
    # Test 4: Check webcam access
    try {
        Add-Type -AssemblyName System.Drawing
        $devices = Get-CimInstance -ClassName Win32_PnPEntity | Where-Object { $_.Name -like "*camera*" -or $_.Name -like "*webcam*" }
        if ($devices) {
            Write-Host "✅ Webcam detected: $($devices.Count) device(s)" -ForegroundColor Green
        } else {
            Write-Host "⚠️ No webcam detected" -ForegroundColor Yellow
        }
    } catch {
        Write-Host "⚠️ Could not check webcam status" -ForegroundColor Yellow
    }
    
    # Test 5: Test configuration
    $configPath = Join-Path $ScriptPath "config\prelogin_config.json"
    if (Test-Path $configPath) {
        Write-Host "✅ Configuration file exists" -ForegroundColor Green
        try {
            $config = Get-Content $configPath | ConvertFrom-Json
            if ($config.email.sender_password -eq "your_app_password_here") {
                Write-Host "⚠️ Email password not configured" -ForegroundColor Yellow
            } else {
                Write-Host "✅ Email configuration appears complete" -ForegroundColor Green
            }
        } catch {
            Write-Host "⚠️ Configuration file may have issues" -ForegroundColor Yellow
        }
    } else {
        Write-Host "⚠️ Configuration file will be created on first run" -ForegroundColor Yellow
    }
    
    # Test 6: Check scheduled task
    $task = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
    if ($task) {
        Write-Host "✅ Scheduled task exists and is $($task.State)" -ForegroundColor Green
    } else {
        Write-Host "⚠️ Scheduled task not installed" -ForegroundColor Yellow
    }
    
    Write-Host "`n🧪 Test completed!" -ForegroundColor Cyan
}

# Main execution
Write-Host "🛡️ Pre-Login Security Monitor Setup" -ForegroundColor Cyan
Write-Host "Real-time Windows login failure detection with silent webcam capture" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan

if ($Install) {
    Install-PreLoginMonitoring
} elseif ($Uninstall) {
    Uninstall-PreLoginMonitoring
} elseif ($Status) {
    Get-MonitoringStatus
} elseif ($Test) {
    Test-Monitoring
} else {
    Write-Host "`nUsage:" -ForegroundColor Yellow
    Write-Host "  .\setup_prelogin_startup.ps1 -Install     # Install auto-startup monitoring" -ForegroundColor White
    Write-Host "  .\setup_prelogin_startup.ps1 -Uninstall  # Remove auto-startup monitoring" -ForegroundColor White
    Write-Host "  .\setup_prelogin_startup.ps1 -Status     # Check current status" -ForegroundColor White
    Write-Host "  .\setup_prelogin_startup.ps1 -Test       # Test system compatibility" -ForegroundColor White
    Write-Host "`nNote: Installation requires Administrator privileges" -ForegroundColor Cyan
    Write-Host "      This is needed for Event Log access and system startup tasks" -ForegroundColor Cyan
}
