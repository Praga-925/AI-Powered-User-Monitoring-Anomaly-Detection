# 🛡️ CLEAN ANOMALY DETECTION SYSTEM
## Complete Camera-Free Security Monitoring

### 🔧 QUICK START GUIDE

#### Step 1: Install Dependencies
```powershell
# Install clean requirements (no camera dependencies)
pip install -r requirements_clean.txt
```

#### Step 2: Configure Email
```powershell
# Copy environment template
copy .env.example .env

# Edit .env file with your credentials:
# EMAIL_USER=your.email@gmail.com
# EMAIL_PASS=your_google_app_password
# EMAIL_RECEIVER=alerts@yourdomain.com
```

#### Step 3: Test Email Configuration
```powershell
# Test email setup
python email_alert_clean.py
```

#### Step 4: Run the Clean System
```powershell
# Start the complete system
python main_clean.py

# Or test specific components:
python main_clean.py --test-email    # Test email only
python main_clean.py --send-report   # Send test report
```

### 📧 EMAIL SETUP (IMPORTANT!)

1. **Enable 2-Factor Authentication** on your Gmail account
2. **Generate App Password**:
   - Go to Google Account → Security → App Passwords
   - Select "Mail" → Generate
   - Use the 16-digit password in EMAIL_PASS

3. **Set Environment Variables**:
   ```powershell
   $env:EMAIL_PASS="your_16_digit_app_password"
   $env:EMAIL_USER="your.email@gmail.com"
   $env:EMAIL_RECEIVER="alerts@yourdomain.com"
   ```

### 🛡️ FEATURES (NO CAMERA)

✅ **Included Features:**
- Process anomaly detection
- System resource monitoring
- Network activity analysis
- MongoDB threat logging
- Email security alerts
- Real-time dashboard
- Scheduled reports
- ngrok remote access

❌ **Removed Features:**
- Camera/webcam capture
- Image processing
- OpenCV dependencies
- Video recording
- Face detection

### 🖥️ SYSTEM MONITORING

The clean system monitors:
- **CPU Usage**: High resource consumption detection
- **Memory Usage**: Memory leak identification
- **Network Activity**: Suspicious connections
- **Process Behavior**: Unusual process patterns
- **System Performance**: Overall health metrics

### 📊 DASHBOARD ACCESS

- **Local**: http://localhost:5000
- **Remote**: Check terminal for ngrok URL
- **Features**: 
  - Real-time threat monitoring
  - System metrics visualization
  - Historical data analysis
  - Alert management

### 📧 EMAIL ALERTS

The system sends:
- **Immediate Threat Alerts**: When threats are detected
- **Daily Security Reports**: Summary of daily activities
- **Weekly Summaries**: Comprehensive security overview
- **System Status Updates**: Health and performance reports

### 🗄️ DATABASE STORAGE

- **MongoDB Atlas**: Cloud database for threat logs
- **Collections**:
  - `threat_logs`: Security threat records
  - `system_status`: Performance metrics
  - `user_activities`: Application usage data

### 🛠️ TROUBLESHOOTING

#### Email Issues:
```powershell
# Test email configuration
python email_alert_clean.py

# Common solutions:
# 1. Check Google App Password (16-digit)
# 2. Verify 2FA is enabled
# 3. Update EMAIL_PASS environment variable
```

#### System Issues:
```powershell
# Check MongoDB connection
python mongodb_manager.py

# Test individual components
python -c "from main_clean import CleanAnomalyDetectionSystem; CleanAnomalyDetectionSystem().test_email_connection()"
```

#### Dashboard Access:
```powershell
# Check ngrok tunnel
python -c "from utils import get_ngrok_url; print(get_ngrok_url())"

# Manual tunnel start
python -c "from utils import start_ngrok_if_not_running; start_ngrok_if_not_running()"
```

### 📋 SCHEDULED TASKS

- **Daily Reports**: 9:00 AM every day
- **Weekly Summaries**: Monday 9:00 AM
- **System Health Checks**: Every hour
- **Threat Monitoring**: Continuous

### 🔒 SECURITY FEATURES

1. **Environment Variables**: Secure credential storage
2. **Encrypted Communications**: SMTP SSL/TLS
3. **Access Control**: Dashboard authentication
4. **Data Encryption**: MongoDB connection security
5. **Audit Trails**: Complete activity logging

### 💡 USAGE TIPS

1. **Monitor Dashboard**: Check regularly for trends
2. **Review Email Alerts**: Respond to high-priority threats
3. **Update Credentials**: Rotate App Passwords periodically
4. **System Maintenance**: Clean old logs monthly
5. **Performance Tuning**: Adjust monitoring intervals

### 🚀 ADVANCED USAGE

#### Custom Threat Detection:
```python
# Add custom detection rules in main_clean.py
def custom_threat_detection(self):
    # Your custom logic here
    pass
```

#### Email Templates:
```python
# Customize email content in email_alert_clean.py
def send_custom_alert(self, alert_data):
    # Your custom email template
    pass
```

#### Dashboard Customization:
```python
# Modify dashboard.html for custom views
# Add new charts in app.py
```

### 📞 SUPPORT

For issues or questions:
1. Check logs in terminal output
2. Review email configuration
3. Test individual components
4. Verify MongoDB connectivity
5. Ensure ngrok tunnel is active

### 🔄 SYSTEM LIFECYCLE

1. **Startup**: Initialize all components
2. **Monitoring**: Continuous threat detection
3. **Alerting**: Real-time email notifications
4. **Reporting**: Scheduled summaries
5. **Cleanup**: Automatic log management
6. **Shutdown**: Graceful system termination

---

**Remember**: This is a CLEAN system with NO camera functionality.
All monitoring is process and performance-based only.
