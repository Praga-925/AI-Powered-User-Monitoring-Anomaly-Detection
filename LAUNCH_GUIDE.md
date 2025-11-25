# 🛡️ Anomaly Detection System - Complete Setup Guide

## 🚀 ONE-COMMAND LAUNCH (Recommended)

### Windows Users:
```cmd
# Double-click or run:
run_system.bat
```

### PowerShell Users:
```powershell
# Right-click → Run with PowerShell:
.\run_system.ps1
```

### Manual Python Launch:
```cmd
# Activate environment first:
.\venv\Scripts\activate

# Then run master launcher:
python master_launcher.py
```

---

## 🎯 What Happens When You Run the System

### ✅ Instant Features Activated:
1. **📧 Enhanced Email Alerts** - Rich HTML emails with interactive buttons
2. **🌐 Remote Dashboard** - Accessible from anywhere via ngrok tunnel
3. **🤖 AI Threat Detection** - Machine learning-powered anomaly detection
4. **🔐 Login Monitoring** - Failed login attempt tracking
5. **📊 Real-time Monitoring** - Live system metrics and threats
6. **⏰ Periodic Reports** - Automated emails every 30 minutes
7. **🎯 Demo Alerts** - Sample threat detection (every 2-8 minutes)

### 📱 Email Features:
- **✅ Continue Monitoring Button** - Mark alerts as false alarms
- **🚨 Emergency Shutdown Button** - Remote system shutdown
- **📊 Dashboard Access Button** - Direct link to live dashboard
- **🎨 Professional HTML Design** - Mobile-responsive interface
- **📋 Detailed Threat Tables** - Categorized security information

---

## 🔧 System Requirements

### Prerequisites:
- Python 3.8+
- Virtual environment (venv)
- Gmail account with App Password
- Windows 10/11

### Auto-Installed Dependencies:
- Flask (web dashboard)
- scikit-learn (AI detection)
- psutil (system monitoring)
- pymongo (database)
- pyngrok (remote access)
- schedule (task scheduling)

---

## 📧 Email Configuration

### Gmail App Password Setup:
1. Go to [Google Account Settings](https://myaccount.google.com)
2. Security → 2-Step Verification → App Passwords
3. Generate new App Password for "Mail"
4. Use the 16-digit password in configuration

### Current Configuration:
- **Email:** praga.jv@gmail.com
- **Password:** `rpdqvzkcyswqzvym` (16-digit app password)
- **Receiver:** praga.jv@gmail.com

---

## 🌐 System Access Points

### Local Access:
- **Dashboard:** http://localhost:5000/dashboard
- **API Endpoints:** http://localhost:5000/api/

### Remote Access (via ngrok):
- **Public Dashboard:** https://xxxxx.ngrok.io/dashboard
- **Remote Control:** Available through email buttons
- **API Access:** https://xxxxx.ngrok.io/api/

---

## 📊 Monitoring Features

### Real-time Detection:
- **Process Anomalies** - Unusual application behavior
- **Resource Spikes** - High CPU/memory usage
- **New Applications** - Previously unseen processes
- **Login Failures** - Failed authentication attempts
- **Network Activity** - Suspicious connections

### Alert Categories:
- 🔴 **CRITICAL** - Immediate action required
- 🟡 **HIGH** - Significant threat detected
- 🟠 **MEDIUM** - Moderate risk identified
- 🟢 **LOW** - Informational alerts

---

## 🎮 Interactive Commands

### Email Button Actions:
1. **Continue Monitoring** - System continues normal operation
2. **Emergency Shutdown** - Immediately stops all monitoring
3. **View Dashboard** - Opens real-time monitoring interface

### Manual Commands:
```cmd
# Test email system only
python email_alert_clean.py

# Run enhanced email test
python test_enhanced_email.py

# Start monitoring only
python main_clean.py

# Start dashboard only
python app.py

# Test individual components
python monitor.py
```

---

## 🛠️ Troubleshooting

### Common Issues:

#### Email Not Working:
```cmd
# Test email configuration
python -c "from email_alert_clean import test_email_configuration; test_email_configuration()"
```

#### Virtual Environment Issues:
```cmd
# Recreate virtual environment
rmdir /s venv
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

#### Dependencies Missing:
```cmd
# Reinstall all dependencies
.\venv\Scripts\activate
pip install --upgrade -r requirements.txt
```

#### ngrok Not Working:
```cmd
# Install ngrok manually
pip install pyngrok
# Or download from: https://ngrok.com/download
```

---

## 🔍 Log Files & Data

### Generated Files:
- **threat_logs.json** - Detected threats and anomalies
- **system_metrics.json** - Performance and resource data
- **email_reports.log** - Email sending status and history
- **ngrok_urls.txt** - Current tunnel URLs

### MongoDB Storage:
- **Security Events** - All threat detections
- **System Metrics** - Performance data
- **Email Logs** - Alert sending history
- **Dashboard Data** - Real-time monitoring data

---

## 🎯 Demo Mode Features

### Automatic Demo Alerts:
The system sends demonstration emails to showcase features:

1. **Startup Alert** (Immediate) - System initialization
2. **CPU Usage Alert** (2 minutes) - High resource usage simulation
3. **New App Alert** (5 minutes) - New application detection
4. **Security Event** (8 minutes) - Critical threat simulation

### Periodic Reports:
- **System Status** - Every 30 minutes
- **Daily Summary** - Once per day
- **Weekly Report** - Complete system analysis

---

## 🔒 Security Features

### Privacy Protection:
- **No Camera Access** - System uses NO camera functionality
- **Local Processing** - All AI detection runs locally
- **Encrypted Communication** - HTTPS tunnels via ngrok
- **Secure Email** - Gmail with App Password authentication

### Data Protection:
- **Local Storage** - All data stored on your system
- **No External APIs** - No third-party data sharing
- **User Control** - Full control over all monitoring
- **Easy Shutdown** - Remote emergency stop capability

---

## 📱 Mobile-Friendly Features

### Email Design:
- **Responsive Layout** - Works on all devices
- **Touch-Friendly Buttons** - Easy mobile interaction
- **Clear Typography** - Readable on small screens
- **Quick Actions** - One-tap responses

### Remote Access:
- **Mobile Dashboard** - Full web interface
- **Push Notifications** - Instant email alerts
- **Remote Control** - System management from anywhere

---

## 🎉 Success Indicators

### System Working Correctly:
- ✅ Virtual environment activated
- ✅ Gmail SMTP connection successful
- ✅ Demonstration email sent
- ✅ Dashboard accessible at localhost:5000
- ✅ ngrok tunnel established
- ✅ AI monitoring active
- ✅ Email alerts with interactive buttons working

### Expected Outputs:
```
[EMAIL] ✅ Gmail SMTP connection working!
[NGROK] ✅ Tunnel ready: https://xxxxx.ngrok.io
[EMAIL] ✅ Demonstration alert sent successfully!
[FLASK] ✅ Dashboard started at http://localhost:5000
[MONITOR] ✅ AI threat detection active
🎉 ALL SYSTEMS OPERATIONAL!
```

---

## 🆘 Support

### Quick Fixes:
1. **Email Issues:** Check Gmail App Password
2. **Access Issues:** Try different ports (5000, 8080)
3. **Performance Issues:** Close unnecessary applications
4. **Network Issues:** Check firewall settings

### Contact Information:
- **Email:** praga.jv@gmail.com
- **Dashboard:** http://localhost:5000/dashboard
- **Emergency:** Use email shutdown button

---

## 🎊 Congratulations!

Your complete AI-powered anomaly detection system is now running with:

- 🤖 **Machine Learning Detection**
- 📧 **Interactive Email Alerts** 
- 🌐 **Remote Web Dashboard**
- 🔐 **Security Monitoring**
- 📱 **Mobile-Friendly Interface**
- 🎯 **Real-time Threat Detection**

**Check your email for the demonstration alert and start monitoring your system security!**
