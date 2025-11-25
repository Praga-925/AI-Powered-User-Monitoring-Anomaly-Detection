# 🛡️ Complete Setup Guide for Enhanced Anomaly Detection System

## 📋 **Quick Setup for Automatic Startup Monitoring**

### **Step 1: Install Automatic Startup** 
```bash
# Run as Administrator in PowerShell
Right-click PowerShell → "Run as Administrator"
cd "d:\Anomoly_Detection"
.\install_startup.bat
```

### **Step 2: Verify Installation**
```bash
# Check if system is running
.\check_status.bat

# Test the system manually
python main.py --test
```

### **Step 3: Restart Your Computer**
The system will automatically start monitoring at boot and detect wrong password attempts immediately!

---

## 🚀 **What Happens After Setup:**

### **✅ Automatic Startup:**
- System starts automatically when Windows boots
- Runs with SYSTEM privileges for full Event Log access
- Operates silently in the background
- No user interaction required

### **🔍 Real-Time Monitoring:**
- **Wrong password detection**: Instant alerts (< 30 seconds)
- **Silent webcam capture**: NO LED light activation
- **Unknown user blocking**: Automatic account disabling after 3 attempts
- **Stealth operation**: Completely invisible to users

### **📧 Email Alerts:**
1. **Immediate Security Alerts**: Wrong password attempts with photos
2. **Activity Reports**: Every 4 hours with system usage details
3. **User Blocking Notifications**: When unknown users are blocked

### **📸 Image Storage:**
- **Local storage**: `d:\Anomoly_Detection\prelogin_captures\`
- **Cloud storage**: MongoDB Atlas (base64 encoded)
- **Stealth capture**: Using DirectShow API to minimize LED
- **View images**: Run `python image_manager.py`

---

## 🔧 **Configuration Details:**

### **Images are stored in:**
```
📁 Local Directory: d:\Anomoly_Detection\prelogin_captures\
   ├── security_capture_20250726_120000.jpg
   ├── security_capture_20250726_120100.jpg
   └── ...

☁️ MongoDB Atlas Database: 
   ├── Collection: prelogin_security.failed_attempts
   ├── Images: Base64 encoded in 'captured_image_data' field
   └── Metadata: File size, timestamp, capture details
```

### **Stealth Webcam Settings:**
```python
# Uses DirectShow backend for better LED control
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)    # Small resolution
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
cap.set(cv2.CAP_PROP_FPS, 5)              # Very low FPS
cap.set(cv2.CAP_PROP_EXPOSURE, -7)        # Fast capture
time.sleep(0.1)                           # Minimal warm-up
```

### **User Blocking System:**
```
🚫 Unknown User Protection:
   ├── Max attempts: 3 failed logins
   ├── Block duration: 30 minutes
   ├── Action: Account disabled + firewall rules
   └── Notification: Email alert sent immediately

✅ Legitimate User Protection:
   ├── Current user: Never blocked
   ├── Admin users: Never blocked
   ├── System accounts: Ignored
   └── Domain users: Protected
```

---

## 📊 **Email Alert Types:**

### **1. Security Alerts (Immediate)**
- Triggered by: Wrong password attempts
- Includes: Webcam photo, system info, attack details
- Frequency: Real-time (< 30 seconds)

### **2. Activity Reports (Periodic)**  
- Triggered by: Every 4 hours + system startup
- Includes: Running apps, performance, network, recent files
- Format: Comprehensive HTML report

### **3. User Blocking Alerts (Security Action)**
- Triggered by: Unknown user blocked after 3 attempts
- Includes: Block details, security measures taken
- Action: Account disabled, firewall rules added

---

## 🛠️ **Management Commands:**

### **System Control:**
```bash
# Start monitoring manually
python main.py

# Start in silent mode (for testing)
python main.py --silent

# Reset learned behavior
python main.py --reset-baseline

# Test all components
python main.py --test
```

### **Image Management:**
```bash
# View all captured security images
python image_manager.py

# Get storage statistics
python image_manager.py stats

# Test image storage system
python test_image_storage.py
```

### **Activity Reporting:**
```bash
# Send activity report immediately
python activity_reporter.py

# Test integration
python test_integration.py
```

### **Startup Management:**
```bash
# Check if system is running
check_status.bat

# View startup logs
type startup.log

# Reinstall startup service
install_startup.bat
```

---

## 🔐 **Security Features:**

### **Multi-Layer Protection:**
1. **Real-time Event Monitoring**: Windows Event ID 4625 detection
2. **Silent Surveillance**: Stealth webcam capture without indicators  
3. **Cloud Evidence Storage**: MongoDB Atlas backup of all captures
4. **Immediate Notifications**: Email alerts within 30 seconds
5. **Automatic Blocking**: Unknown users disabled after 3 attempts
6. **Firewall Integration**: IP-based blocking for additional security

### **Attack Detection:**
- **Single Attempt**: Basic alert with photo
- **Repeated Attempts**: Enhanced alert with user tracking
- **Burst Attack**: Multiple rapid attempts detection
- **Persistent Attack**: Escalated threat level (5+ attempts)

### **Privacy Protection:**
- Only unknown/unauthorized users trigger captures
- Legitimate users are never photographed or blocked
- All data encrypted in transit to MongoDB
- Local storage with secure file permissions

---

## 🎯 **Troubleshooting:**

### **If webcam LED still turns on:**
1. Update camera drivers to latest version
2. Try different camera index: Change `camera_index: 1` in config
3. Use external USB camera with better stealth support
4. Check `prelogin_config.json` for webcam settings

### **If images aren't storing:**
1. Check MongoDB Atlas connection
2. Verify `prelogin_captures` folder exists
3. Run `python test_image_storage.py`
4. Check permissions on storage directory

### **If startup doesn't work:**
1. Verify Task Scheduler entry exists
2. Check `startup.log` for errors
3. Run `install_startup.bat` as Administrator again
4. Test manually with `python main.py --silent`

### **If user blocking doesn't work:**
1. Must run as Administrator for account management
2. Check if user exists with `net user`
3. Verify firewall rules with `netsh advfirewall firewall show rule name=all`

---

## ✅ **Final Verification:**

After setup, verify everything works:

1. **✅ Restart computer** → System starts automatically
2. **✅ Try wrong password** → Get email with photo within 30 seconds  
3. **✅ Check image storage** → `python image_manager.py`
4. **✅ Wait for activity report** → Receive detailed system report in 1 hour
5. **✅ Test user blocking** → 3 wrong attempts = account disabled

**Your system is now a complete enterprise-grade security solution!** 🛡️📸💾

**Need help?** Check the logs:
- `startup.log` - Startup diagnostics
- Console output - Real-time monitoring status
- Email alerts - Security events and system reports
