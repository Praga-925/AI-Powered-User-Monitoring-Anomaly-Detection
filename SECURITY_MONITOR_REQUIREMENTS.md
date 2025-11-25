# Windows Security Monitor - Event ID 4625 Requirements

## Overview
This security monitoring system automatically responds to failed login attempts (Event ID 4625) on Windows machines by:

### Required Python Packages
```bash
pip install opencv-python pymongo pywin32 wmi psutil requests
```

### Key Dependencies
- **opencv-python**: Webcam image capture
- **pymongo**: MongoDB database storage
- **pywin32**: Windows Event Log access and system integration
- **wmi**: Windows Management Instrumentation for system info
- **psutil**: System and process information
- **requests**: Location services and HTTP requests

### MongoDB Requirements
1. **Download MongoDB Community Server**:
   - Visit: https://www.mongodb.com/try/download/community
   - Download Windows installer
   - Install with default settings

2. **Start MongoDB Service**:
   ```powershell
   net start MongoDB
   ```

3. **Verify MongoDB is running**:
   ```powershell
   mongosh --eval "db.adminCommand('ismaster')"
   ```

### Email Configuration Requirements
1. **Gmail App Password Setup**:
   - Enable 2-Factor Authentication on your Gmail account
   - Go to Google Account settings > Security > App passwords
   - Generate an app password for this application
   - Use the app password (not your regular password) in the config

2. **SMTP Configuration**:
   - Gmail: smtp.gmail.com:587
   - Outlook: smtp-mail.outlook.com:587
   - Yahoo: smtp.mail.yahoo.com:587

### Windows Task Scheduler Setup
The system uses Windows Task Scheduler to automatically trigger on Event ID 4625:

1. **Automatic Setup** (Recommended):
   ```powershell
   # Run as Administrator
   setup_security_monitor.bat
   ```

2. **Manual Setup**:
   ```powershell
   schtasks /create /tn "SecurityMonitor_FailedLogin" /tr "python.exe \"d:\Anomoly_Detection\windows_login_monitor.py\"" /sc onevent /ec Security /mo "*[System[Provider[@Name='Microsoft-Windows-Security-Auditing'] and EventID=4625]]" /ru SYSTEM /f
   ```

### Security Auditing Requirements
Enable Windows Security Auditing for login events:

```powershell
# Run as Administrator
auditpol /set /subcategory:"Logon" /success:enable /failure:enable
```

### Webcam Requirements
- **Hardware**: Any USB webcam or built-in camera
- **Drivers**: Ensure webcam drivers are installed
- **Privacy**: The system captures images silently without LED indicators (hardware dependent)

### File Structure
```
d:\Anomoly_Detection\
├── windows_login_monitor.py      # Main security monitor script
├── config/
│   └── security_config.json      # Configuration file
├── security_captures/             # Webcam images stored here
├── logs/                         # Incident reports and logs
├── test_security_monitor.py      # Test suite
└── setup_security_monitor.bat    # Automated setup script
```

### Configuration File (config/security_config.json)
```json
{
    "email": {
        "smtp_server": "smtp.gmail.com",
        "smtp_port": 587,
        "sender_email": "your_email@gmail.com",
        "sender_password": "your_app_password",
        "recipient_email": "security@yourcompany.com",
        "enable_email_alerts": true
    },
    "mongodb": {
        "connection_string": "mongodb://localhost:27017/",
        "database_name": "security_monitoring",
        "collection_name": "failed_logins",
        "enable_mongodb": true
    },
    "webcam": {
        "camera_index": 0,
        "capture_enabled": true,
        "image_quality": 90,
        "max_retries": 3
    },
    "security_actions": {
        "lock_workstation": false,
        "disable_user_account": false,
        "shutdown_system": false,
        "log_to_event_viewer": true
    }
}
```

### Security Actions Available
1. **Webcam Capture**: Silent image capture without LED notification
2. **Email Alerts**: HTML email with incident details and attached image
3. **MongoDB Storage**: Complete incident logging in database
4. **Workstation Lock**: Automatically lock the computer
5. **User Account Disable**: Disable the target user account (use with caution)
6. **System Shutdown**: Emergency shutdown (use with extreme caution)
7. **Event Logging**: Log custom events to Windows Event Viewer

### Testing the System
1. **Run Test Suite**:
   ```powershell
   python test_security_monitor.py
   ```

2. **Manual Test**:
   ```powershell
   python windows_login_monitor.py
   ```

3. **Generate Test Event**:
   - Attempt login with wrong password
   - Or use: `runas /user:invaliduser cmd.exe`

### Monitoring and Logs
- **Dashboard**: http://localhost:5000/dashboard
- **Incident Logs**: `logs/security_report_*.json`
- **Webcam Images**: `security_captures/security_capture_*.jpg`
- **Windows Event Log**: Custom events with Source "SecurityMonitor"

### Performance Considerations
- **Webcam Warm-up**: 5 frame warm-up for better image quality
- **Retry Logic**: 3 retry attempts for webcam capture
- **Background Processing**: Non-blocking execution via Task Scheduler
- **Memory Management**: Automatic cleanup of camera resources

### Security Considerations
- **Privilege Requirements**: Runs as SYSTEM via Task Scheduler for Event Log access
- **Silent Operation**: No visible indication during webcam capture
- **Audit Trail**: Complete logging of all actions taken
- **Fail-Safe**: Continues operation even if individual components fail

### Troubleshooting
1. **No Email Alerts**: Check Gmail app password and SMTP settings
2. **No Webcam Capture**: Verify camera drivers and permissions
3. **MongoDB Errors**: Ensure MongoDB service is running
4. **Task Scheduler Issues**: Run setup script as Administrator
5. **Event Log Access**: Requires SYSTEM privileges via Task Scheduler

### Integration with Dashboard
The security monitor integrates with the existing Flask dashboard:
- Security incidents appear in the main dashboard
- Real-time alerts and notifications
- Historical incident analysis
- Risk assessment integration

### Compliance and Privacy
- **Data Retention**: Configure retention policies in MongoDB
- **Privacy Notice**: Inform users of monitoring activities
- **Legal Compliance**: Ensure compliance with local privacy laws
- **Access Control**: Limit access to captured images and incident data
