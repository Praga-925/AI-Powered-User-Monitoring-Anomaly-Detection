# � Anomaly Detection System

A complete network anomaly detection system with email alerts (camera-free version).

## ✅ SYSTEM STATUS: FULLY OPERATIONAL

Your Gmail authentication is now **WORKING** with the new app password!

## 🚀 Quick Start

1. **Activate Virtual Environment:**
```powershell
cd D:\Anomoly_Detection
.\venv\Scripts\Activate.ps1
```

2. **Run Setup Check:**
```powershell
python setup_environment.py
```

3. **Start Monitoring:**
```powershell
# Simple clean system (recommended)
python simple_clean.py

# Full system with dashboard
python main_clean.py

# Startup monitoring
python startup_monitor.py
```
   ```

2. **Install ngrok** (for remote access):
   - Download from https://ngrok.com/
   - Add to your system PATH

3. **Configure Email Settings**:
   - Edit `email_alert.py` and update:
     - `YOUR_EMAIL`: Your Gmail address
     - `TO_EMAIL`: Email where alerts should be sent
     - `APP_PASSWORD`: Your Gmail App Password (not regular password)

4. **Start the System**:
   ```bash
   # Option 1: Start monitoring only
   python monitor.py
   
   # Option 2: Start web dashboard only
   python start_dashboard.py
   
   # Option 3: Start both (recommended)
   # Terminal 1:
   python monitor.py
   # Terminal 2:
   python start_dashboard.py
   ```

5. **Access the Dashboard**:
   - Open browser to: `http://localhost:5000/dashboard`
   - View real-time system status, threat logs, and analytics

## 🌐 Web Dashboard Features

### Dashboard Overview
- **System Status**: Real-time CPU, memory, and disk usage
- **Threat Summary**: Total threats, risk levels, and recent activity
- **Monitoring Status**: Baseline information and learning progress

### Threat Logs
- **Complete Threat History**: All detected threats with timestamps
- **Risk Classification**: HIGH, MEDIUM, LOW risk categorization
- **Detailed Information**: Application names, PIDs, reasons, and details
- **Advanced Filtering**: Search and sort by any column
- **Export Functionality**: Download threat logs as CSV

### Analytics Charts
- **CPU Usage Over Time**: Real-time CPU monitoring with Chart.js
- **Memory Usage Trends**: Memory consumption patterns
- **Process Thread Spikes**: Thread count monitoring for anomaly detection
- **Customizable Time Ranges**: View data for different time periods

### System Information
- **Live System Metrics**: Current CPU, memory, disk usage
- **Process Monitoring**: Active process count and details
- **Baseline Status**: Monitoring configuration and learning status

## How It Works

### Learning Phase (First 2 minutes)
- The system learns your normal application usage patterns
- Builds a baseline of typical running applications
- No alerts are sent during this period

### Monitoring Phase
- Continuously monitors for anomalies including:
  - Suspicious applications (based on malware keywords)
  - High resource usage processes (CPU > 90%, Memory > 80%)
  - Malicious behaviors (excessive threads, process injection)
- Sends email alerts when real threats are detected
- Logs all threats to dashboard system
- Includes response options via ngrok-tunneled web interface

### Alert Response
- **Continue Monitoring**: Marks the activity as safe
- **Emergency Shutdown**: Immediately shuts down the computer
- **No Response**: System continues monitoring (no automatic action)

## File Structure

```
├── monitor.py                   # Core anomaly detection engine
├── app.py                      # Flask dashboard web server
├── start_dashboard.py          # Dashboard launcher
├── email_alert.py             # Email notification system
├── utils.py                   # Location detection and utilities
├── requirements.txt           # Python dependencies
├── templates/
│   ├── dashboard.html         # Web dashboard interface
│   ├── alert_email.html       # Basic email template
│   └── threat_alert_email.html # Advanced threat email template
├── data/
│   ├── baseline_behavior.json # Learned baseline behavior
│   ├── user_behavior_logs.json # System behavior logs
│   └── threat_logs.json       # Dashboard threat logs
└── location_config.py         # Live location configuration
```

## 📊 Dashboard API Endpoints

- `GET /dashboard` - Main dashboard interface
- `GET /api/threats` - JSON list of all threat logs
- `GET /api/metrics?hours=X` - System metrics for charts
- `GET /api/export/csv` - Export threat logs as CSV
- `GET /api/system/status` - Current system status
- `GET /continue` - Continue monitoring (email response)
- `GET /shutdown` - Emergency shutdown (email response)

## Configuration

### Email Setup
1. Enable 2-Factor Authentication on your Gmail account
2. Generate an App Password:
   - Go to Google Account settings
   - Security → 2-Step Verification → App passwords
   - Generate a password for "Mail"
3. Update `email_alert.py` with your credentials

### Anomaly Detection Tuning
Edit `monitor.py` to adjust:
- `learning_period`: How long to learn baseline behavior (default: 10 minutes)
- `alert_cooldown`: Time between alerts (default: 30 minutes)
- `suspicious_keywords`: Keywords that trigger alerts
- Resource usage thresholds

### ngrok Configuration
- The system automatically starts ngrok on port 5000
- If ngrok fails, email links will point to localhost
- Ensure ngrok is installed and in your PATH

## Security Notes

- **Gmail App Password**: Never use your regular Gmail password
- **ngrok URLs**: Change with each session for security
- **Emergency Shutdown**: Use with caution - will immediately shut down your PC
- **Email Monitoring**: Keep your email secure as it contains system control links

## Troubleshooting

### Common Issues

1. **Email not sending**:
   - Check Gmail credentials and App Password
   - Verify 2FA is enabled on Gmail account
   - Check network connectivity

2. **ngrok not working**:
   - Install ngrok from https://ngrok.com/
   - Add ngrok to system PATH
   - Check if port 5000 is available

3. **Permission errors**:
   - Run as administrator if needed
   - Check file permissions in project directory

4. **False positives**:
   - Adjust detection thresholds in `monitor.py`
   - Add legitimate applications to whitelist
   - Increase learning period

### Logs and Debugging

- Check console output for real-time status
- Behavior logs stored in `data/user_behavior_logs.json`
- Enable debug mode by setting `debug=True` in `app.py`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is for educational and personal security purposes. Use responsibly and in accordance with local laws and regulations.

## Disclaimer

This tool is designed for personal computer security monitoring. Users are responsible for:
- Proper configuration and testing
- Compliance with local privacy laws
- Secure handling of email credentials
- Understanding the emergency shutdown feature

The developers are not responsible for any system damage or data loss resulting from the use of this software.