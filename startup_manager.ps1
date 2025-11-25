# Enhanced Windows Startup Setup for Anomaly Detection System
# This script sets up automatic startup monitoring after shutdown/restart

param(
    [switch]$Install,
    [switch]$Uninstall,
    [switch]$Status,
    [switch]$Test
)

# Configuration
$ScriptPath = "d:\Anomoly_Detection"
$TaskName = "AnomalyDetectionMonitor"
$PythonScript = "main.py"
$BatchFile = "start_monitoring.bat"

function Write-Header {
    param([string]$Title)
    Write-Host ""
    Write-Host "=" * 60 -ForegroundColor Cyan
    Write-Host "🛡️ $Title" -ForegroundColor Yellow
    Write-Host "=" * 60 -ForegroundColor Cyan
}

function Test-Prerequisites {
    Write-Host "🔍 Checking prerequisites..." -ForegroundColor Blue
    
    # Check if running as administrator
    $currentUser = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($currentUser)
    $isAdmin = $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    
    if (-not $isAdmin) {
        Write-Host "❌ This script must be run as Administrator!" -ForegroundColor Red
        Write-Host "💡 Right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
        return $false
    }
    
    # Check if script directory exists
    if (-not (Test-Path $ScriptPath)) {
        Write-Host "❌ Script directory not found: $ScriptPath" -ForegroundColor Red
        return $false
    }
    
    # Check if main.py exists
    if (-not (Test-Path "$ScriptPath\$PythonScript")) {
        Write-Host "❌ main.py not found in: $ScriptPath" -ForegroundColor Red
        return $false
    }
    
    # Check if Python is available
    try {
        $pythonVersion = python --version 2>$null
        Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
    } catch {
        Write-Host "❌ Python not found! Please install Python first." -ForegroundColor Red
        return $false
    }
    
    # Test MongoDB connectivity
    try {
        Write-Host "🔧 Testing MongoDB connectivity..." -ForegroundColor Blue
        $testResult = python -c "from prelogin_monitor import PreLoginSecurityMonitor; m=PreLoginSecurityMonitor(); print('✅ MongoDB connected' if m.mongodb_collection else '⚠️ MongoDB not connected')" 2>$null
        Write-Host $testResult
    } catch {
        Write-Host "⚠️ Could not test MongoDB connection" -ForegroundColor Yellow
    }
    
    Write-Host "✅ Prerequisites check completed" -ForegroundColor Green
    return $true
}

function Install-StartupTask {
    Write-Header "INSTALLING STARTUP AUTOMATION"
    
    if (-not (Test-Prerequisites)) {
        return
    }
    
    # Create batch file for startup
    $batchContent = @"
@echo off
REM Auto-generated startup batch for Anomaly Detection
cd /d "$ScriptPath"
echo Starting Anomaly Detection System...
python main.py --silent
"@
    
    $batchPath = "$ScriptPath\$BatchFile"
    $batchContent | Out-File -FilePath $batchPath -Encoding ASCII
    Write-Host "✅ Created startup batch file: $BatchFile" -ForegroundColor Green
    
    # Remove existing task if it exists
    $existingTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
    if ($existingTask) {
        Write-Host "🔄 Removing existing scheduled task..." -ForegroundColor Yellow
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    }
    
    # Create scheduled task action
    $action = New-ScheduledTaskAction -Execute "$ScriptPath\$BatchFile"
    
    # Create trigger for startup
    $trigger = New-ScheduledTaskTrigger -AtStartup
    
    # Create principal (run as SYSTEM for Event Log access)
    $principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest
    
    # Create settings
    $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -DontStopOnIdleEnd
    
    # Create the scheduled task
    try {
        Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Description "Anomaly Detection System - Auto-start monitoring after reboot"
        Write-Host "✅ Scheduled task created successfully!" -ForegroundColor Green
        
        # Enable the task
        Enable-ScheduledTask -TaskName $TaskName
        Write-Host "✅ Scheduled task enabled for automatic startup" -ForegroundColor Green
        
        # Test the task
        Write-Host "🧪 Testing scheduled task..." -ForegroundColor Blue
        Start-ScheduledTask -TaskName $TaskName
        Start-Sleep -Seconds 3
        
        $taskInfo = Get-ScheduledTask -TaskName $TaskName
        $taskState = $taskInfo.State
        Write-Host "📊 Task State: $taskState" -ForegroundColor Cyan
        
        if ($taskState -eq "Running") {
            Write-Host "✅ Task started successfully!" -ForegroundColor Green
            Write-Host "🛑 Stopping test task..." -ForegroundColor Yellow
            Stop-ScheduledTask -TaskName $TaskName
        }
        
    } catch {
        Write-Host "❌ Failed to create scheduled task: $($_.Exception.Message)" -ForegroundColor Red
        return
    }
    
    Write-Host ""
    Write-Host "🎉 STARTUP AUTOMATION INSTALLED SUCCESSFULLY!" -ForegroundColor Green
    Write-Host ""
    Write-Host "📋 What happens now:" -ForegroundColor Yellow
    Write-Host "   ✅ System will auto-start monitoring after shutdown/restart" -ForegroundColor White
    Write-Host "   ✅ Runs with SYSTEM privileges for Event Log access" -ForegroundColor White
    Write-Host "   ✅ Monitors failed login attempts automatically" -ForegroundColor White
    Write-Host "   ✅ Sends email alerts with webcam captures" -ForegroundColor White
    Write-Host "   ✅ Stores images in MongoDB Atlas" -ForegroundColor White
    Write-Host ""
    Write-Host "🔧 Management commands:" -ForegroundColor Yellow
    Write-Host "   .\startup_manager.ps1 -Status    (Check task status)" -ForegroundColor Cyan
    Write-Host "   .\startup_manager.ps1 -Uninstall (Remove auto-startup)" -ForegroundColor Cyan
    Write-Host "   .\startup_manager.ps1 -Test      (Test the system)" -ForegroundColor Cyan
}

function Uninstall-StartupTask {
    Write-Header "REMOVING STARTUP AUTOMATION"
    
    # Check if task exists
    $existingTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
    if (-not $existingTask) {
        Write-Host "ℹ️ No startup task found to remove" -ForegroundColor Yellow
        return
    }
    
    # Remove the task
    try {
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
        Write-Host "✅ Startup task removed successfully" -ForegroundColor Green
    } catch {
        Write-Host "❌ Failed to remove startup task: $($_.Exception.Message)" -ForegroundColor Red
    }
    
    # Remove batch file
    $batchPath = "$ScriptPath\$BatchFile"
    if (Test-Path $batchPath) {
        Remove-Item $batchPath -Force
        Write-Host "✅ Startup batch file removed" -ForegroundColor Green
    }
    
    Write-Host "🛑 Automatic startup has been disabled" -ForegroundColor Yellow
}

function Get-TaskStatus {
    Write-Header "STARTUP TASK STATUS"
    
    $existingTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
    if (-not $existingTask) {
        Write-Host "❌ Startup task is NOT installed" -ForegroundColor Red
        Write-Host "💡 Run: .\startup_manager.ps1 -Install" -ForegroundColor Yellow
        return
    }
    
    $taskInfo = Get-ScheduledTaskInfo -TaskName $TaskName
    $taskState = $existingTask.State
    
    Write-Host "📊 Task Information:" -ForegroundColor Blue
    Write-Host "   Name: $TaskName" -ForegroundColor White
    Write-Host "   State: $taskState" -ForegroundColor White
    Write-Host "   Last Run: $($taskInfo.LastRunTime)" -ForegroundColor White
    Write-Host "   Last Result: $($taskInfo.LastTaskResult)" -ForegroundColor White
    Write-Host "   Next Run: $($taskInfo.NextRunTime)" -ForegroundColor White
    
    if ($taskState -eq "Ready") {
        Write-Host "✅ Startup automation is ACTIVE and ready" -ForegroundColor Green
    } elseif ($taskState -eq "Running") {
        Write-Host "🟡 Task is currently RUNNING" -ForegroundColor Yellow
    } else {
        Write-Host "⚠️ Task state: $taskState" -ForegroundColor Yellow
    }
    
    # Check if batch file exists
    $batchPath = "$ScriptPath\$BatchFile"
    if (Test-Path $batchPath) {
        Write-Host "✅ Startup batch file exists" -ForegroundColor Green
    } else {
        Write-Host "❌ Startup batch file missing" -ForegroundColor Red
    }
}

function Test-System {
    Write-Header "TESTING SYSTEM COMPONENTS"
    
    if (-not (Test-Prerequisites)) {
        return
    }
    
    Write-Host "🧪 Testing main system..." -ForegroundColor Blue
    try {
        $testOutput = python -c "
import sys
sys.path.append('.')
try:
    from main import WindowsLoginMonitor, start_prelogin_monitoring
    from prelogin_monitor import PreLoginSecurityMonitor
    print('✅ All modules imported successfully')
    
    # Test MongoDB
    monitor = PreLoginSecurityMonitor()
    if monitor.mongodb_collection:
        print('✅ MongoDB Atlas connected')
    else:
        print('⚠️ MongoDB Atlas not connected')
        
    # Test webcam
    import cv2
    cap = cv2.VideoCapture(0)
    if cap.isOpened():
        print('✅ Webcam available')
        cap.release()
    else:
        print('⚠️ Webcam not available')
        
    print('✅ System test completed')
except Exception as e:
    print(f'❌ Test failed: {e}')
" 2>&1
        
        Write-Host $testOutput
        
    } catch {
        Write-Host "❌ System test failed: $($_.Exception.Message)" -ForegroundColor Red
    }
}

# Main script logic
if ($Install) {
    Install-StartupTask
} elseif ($Uninstall) {
    Uninstall-StartupTask
} elseif ($Status) {
    Get-TaskStatus
} elseif ($Test) {
    Test-System
} else {
    Write-Header "ANOMALY DETECTION STARTUP MANAGER"
    Write-Host "This script manages automatic startup of the monitoring system" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Usage:" -ForegroundColor Cyan
    Write-Host "  .\startup_manager.ps1 -Install     Install automatic startup" -ForegroundColor White
    Write-Host "  .\startup_manager.ps1 -Uninstall   Remove automatic startup" -ForegroundColor White
    Write-Host "  .\startup_manager.ps1 -Status      Check startup status" -ForegroundColor White
    Write-Host "  .\startup_manager.ps1 -Test        Test system components" -ForegroundColor White
    Write-Host ""
    Write-Host "💡 Run as Administrator for best results" -ForegroundColor Yellow
}
