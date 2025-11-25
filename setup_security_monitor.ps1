# Windows Security Monitor Setup Script
# Run as Administrator

Write-Host "==========================================" -ForegroundColor Green
Write-Host "Windows Event ID 4625 Monitor Setup" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Green

# Check if running as administrator
$currentPrincipal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $currentPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host "ERROR: This script must be run as Administrator" -ForegroundColor Red
    Write-Host "Right-click on PowerShell and select 'Run as administrator'" -ForegroundColor Yellow
    exit 1
}

Write-Host "✅ Running with Administrator privileges" -ForegroundColor Green

# Create Task Scheduler entry for Event ID 4625
Write-Host "📅 Creating Task Scheduler entry..." -ForegroundColor Yellow

$taskName = "SecurityMonitor_FailedLogin"
$pythonPath = "python.exe"
$scriptPath = "d:\Anomoly_Detection\windows_login_monitor.py"

# XML for the task
$taskXml = @"
<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.4" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Date>2025-07-24T14:30:00</Date>
    <Author>Security Monitor</Author>
    <Description>Automatically responds to Windows Event ID 4625 (failed login attempts)</Description>
  </RegistrationInfo>
  <Triggers>
    <EventTrigger>
      <Enabled>true</Enabled>
      <Subscription>&lt;QueryList&gt;&lt;Query Id="0" Path="Security"&gt;&lt;Select Path="Security"&gt;*[System[Provider[@Name='Microsoft-Windows-Security-Auditing'] and EventID=4625]]&lt;/Select&gt;&lt;/Query&gt;&lt;/QueryList&gt;</Subscription>
    </EventTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author">
      <UserId>S-1-5-18</UserId>
      <RunLevel>HighestAvailable</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>Queue</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowHardTerminate>true</AllowHardTerminate>
    <StartWhenAvailable>false</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <IdleSettings>
      <StopOnIdleEnd>true</StopOnIdleEnd>
      <RestartOnIdle>false</RestartOnIdle>
    </IdleSettings>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <RunOnlyIfIdle>false</RunOnlyIfIdle>
    <DisallowStartOnRemoteAppSession>false</DisallowStartOnRemoteAppSession>
    <UseUnifiedSchedulingEngine>true</UseUnifiedSchedulingEngine>
    <WakeToRun>false</WakeToRun>
    <ExecutionTimeLimit>PT5M</ExecutionTimeLimit>
    <Priority>7</Priority>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>$pythonPath</Command>
      <Arguments>"$scriptPath"</Arguments>
      <WorkingDirectory>d:\Anomoly_Detection</WorkingDirectory>
    </Exec>
  </Actions>
</Task>
"@

try {
    # Register the task
    Register-ScheduledTask -TaskName $taskName -Xml $taskXml -Force
    Write-Host "✅ Task Scheduler entry created successfully" -ForegroundColor Green
}
catch {
    Write-Host "❌ Failed to create Task Scheduler entry: $_" -ForegroundColor Red
}

# Enable Security Auditing for Failed Logons
Write-Host "🔐 Enabling Security Auditing for Failed Logons..." -ForegroundColor Yellow

try {
    auditpol /set /subcategory:"Logon" /success:enable /failure:enable
    Write-Host "✅ Security auditing enabled for logon events" -ForegroundColor Green
}
catch {
    Write-Host "❌ Failed to enable security auditing: $_" -ForegroundColor Red
}

# Verify the task was created
Write-Host "📋 Verifying task creation..." -ForegroundColor Yellow
try {
    $task = Get-ScheduledTask -TaskName $taskName -ErrorAction Stop
    Write-Host "✅ Task verification successful" -ForegroundColor Green
    Write-Host ""
    Write-Host "🎯 SETUP COMPLETE!" -ForegroundColor Green
    Write-Host ""
    Write-Host "The system will now automatically:" -ForegroundColor White
    Write-Host "- Monitor for Event ID 4625 (failed login attempts)" -ForegroundColor White
    Write-Host "- Capture webcam images when triggered" -ForegroundColor White
    Write-Host "- Send email alerts with captured images" -ForegroundColor White
    Write-Host "- Store incident data in MongoDB Atlas" -ForegroundColor White
    Write-Host "- Execute configured security responses" -ForegroundColor White
    Write-Host ""
    Write-Host "⚠️  IMPORTANT: Update config/security_config.json with your:" -ForegroundColor Yellow
    Write-Host "   - Email credentials (Gmail App Password)" -ForegroundColor Yellow
    Write-Host "   - Security action preferences" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "🧪 To test the system, run: python windows_login_monitor.py" -ForegroundColor Cyan
    Write-Host ""
}
catch {
    Write-Host "❌ Task verification failed: $_" -ForegroundColor Red
    Write-Host "Please check Windows Task Scheduler manually" -ForegroundColor Yellow
}

Write-Host "📊 Dashboard available at: http://localhost:5000/dashboard" -ForegroundColor Cyan
Write-Host "📝 Configuration file: config/security_config.json" -ForegroundColor Cyan
Write-Host "📁 Security captures stored in: security_captures/" -ForegroundColor Cyan
Write-Host "📋 Incident logs stored in: logs/" -ForegroundColor Cyan

Write-Host ""
Write-Host "Press any key to continue..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
