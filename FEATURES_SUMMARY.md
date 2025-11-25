## 🛡️ Complete Anomaly Detection System - Feature Summary

When you run `python main.py`, you get a comprehensive security monitoring system with the following features:

### 🚀 **Core Components (All Running Simultaneously):**

#### 1. **Flask Web Dashboard** (Port 5000)
- Real-time monitoring dashboard
- System status and alerts
- Response management interface

#### 2. **ngrok Public Tunnel**
- Makes your dashboard accessible from anywhere
- Provides secure HTTPS endpoint
- Email alerts include clickable links to your dashboard

#### 3. **Anomaly Detection Monitor**
- Learns your normal computer usage patterns
- Detects unusual application behavior
- Monitors system resource anomalies
- Sends email alerts for suspicious activity

#### 4. **Windows Login Failure Monitor**
- Monitors Windows Event ID 4625 (Failed logins)
- Detects unauthorized access attempts
- Sends intrusion alert emails
- Basic login failure tracking

#### 5. **Pre-Login Real-Time Security Monitor** ⭐ **NEW**
- **Real-time Event Log monitoring** (every 5 seconds)
- **Silent webcam capture** during failed login attempts
- **MongoDB Atlas image storage** (base64 encoded)
- **Immediate email alerts** with captured photos
- **Unknown user detection** (filters out legitimate users)
- **Advanced PowerShell integration** for instant detection

### 📸 **Image Capture & Storage Features:**

#### **Silent Webcam Capture:**
- Captures images **without LED indicators**
- Triggered on every failed login attempt
- High-quality JPEG format (640x480, 85% quality)
- Multiple frame capture for best quality

#### **MongoDB Atlas Storage:**
- Images stored as **base64 encoded data**
- Complete metadata (file size, timestamp, format)
- Searchable event records with image data
- Cloud storage for remote access

#### **Email Integration:**
- Images **attached to warning emails**
- Beautiful HTML email templates
- Immediate notifications (< 30 seconds)
- Gmail SMTP with app password authentication

### 🔧 **System Capabilities:**

#### **Real-Time Detection:**
```
📅 Event Polling: Every 5 seconds
🎯 Target Events: Windows Event ID 4625 (Password failures)
⚡ Response Time: < 30 seconds from failed login to email alert
📧 Email Delivery: Immediate via Gmail SMTP
💾 Storage: Instant MongoDB Atlas upload
```

#### **Smart Filtering:**
- Ignores legitimate user login attempts
- Focuses on **unknown/unauthorized users**
- Prevents duplicate alerts (30-second cooldown)
- Tracks failed attempt counts

#### **Comprehensive System Info:**
- Current user and domain information
- Local and public IP addresses
- Active sessions and logged-in users
- Network connections analysis
- System boot time and status

### 📊 **Management Tools:**

#### **Image Manager** (`python image_manager.py`)
- View all stored security images
- Retrieve images from MongoDB
- Storage statistics and analysis
- Batch image download

#### **Integration Test** (`python test_integration.py`)
- Verify all components are working
- Check MongoDB connectivity
- Test webcam access
- Validate email configuration

#### **Storage Test** (`python test_image_storage.py`)
- Test image capture and storage
- Verify MongoDB image encoding/decoding
- Storage space analysis

### 🎯 **Command Line Options:**

```bash
# Start complete monitoring system
python main.py

# Reset learned behavior baseline
python main.py --reset-baseline

# Run system tests
python main.py --test

# Silent background operation
python main.py --silent

# View captured security images
python image_manager.py

# Check storage statistics
python image_manager.py stats

# Test image storage system
python test_image_storage.py

# Run integration tests
python test_integration.py
```

### 🛡️ **Security Response Workflow:**

1. **Unknown user attempts login** with wrong password
2. **Event ID 4625 generated** in Windows Security Log
3. **Real-time detection** (within 5 seconds)
4. **Silent webcam capture** triggered immediately
5. **Image stored** in MongoDB Atlas (base64 encoded)
6. **Email alert sent** with captured image attached
7. **System info collected** and included in alert
8. **Event logged** in database for analysis

### ⚡ **Performance & Efficiency:**

- **Low CPU usage** with optimized polling
- **Silent operation** with no user interruption
- **Graceful error handling** for all components
- **Resource cleanup** on system shutdown
- **Background threading** for all monitors

### 🔒 **Privacy & Security:**

- **Local image storage** + cloud backup
- **Encrypted MongoDB connection** (SSL/TLS)
- **Gmail app password** authentication
- **No sensitive data in logs**
- **Silent operation** (no LED indicators)

---

## 🚀 **Quick Start:**

1. **Run the system**: `python main.py`
2. **Test failed login**: Try logging in with wrong password from another device
3. **Check email**: Look for immediate security alert with captured image
4. **View images**: Use `python image_manager.py` to see stored captures
5. **Monitor dashboard**: Access the web interface on http://localhost:5000

**Your system now provides enterprise-level security monitoring with real-time threat detection, silent surveillance, and cloud-based evidence storage!** 🛡️📸
