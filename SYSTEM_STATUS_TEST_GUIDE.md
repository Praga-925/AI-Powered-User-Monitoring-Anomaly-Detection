# 🧪 System Status Page - Quick Test Guide

## 🚀 How to Test the Fix

### Step 1: Start the System
```bash
python master_launcher.py
```

### Step 2: Open Dashboard
Navigate to: **http://localhost:5000/dashboard**

### Step 3: Go to System Status Page
Click **"System Status"** in the left sidebar

---

## ✅ What You Should See

### 1️⃣ **Top Row - System Health Gauges**
- 🔵 **CPU Performance Gauge** (blue doughnut chart)
  - Shows current CPU usage percentage
  - Updates every 5 seconds
  
- 🟡 **Memory Usage Gauge** (yellow doughnut chart)
  - Shows current RAM usage percentage
  - Updates every 5 seconds
  
- 🔵 **Disk Usage Gauge** (cyan doughnut chart)
  - Shows current disk space usage
  - Updates every 5 seconds

**Each gauge should show**:
- Large doughnut chart
- Percentage value below
- Status indicator (✅ Normal / 📊 Moderate / ⚠️ High)

---

### 2️⃣ **Second Row - AI Engine & Security**

**Left Card - AI Detection Engine Status**:
- Detection Status: ✅ Active / ❌ Inactive (with colored dot)
- Learning Phase: ✅ Complete / ⏳ In Progress
- Baseline Applications: X apps monitored
- Last Updated: Current timestamp
- AI Engine Performance note

**Right Card - Security Overview**:
- 🔴 High Risk: X threats
- 🟡 Medium Risk: X threats
- 🔵 Low Risk: X threats
- 🔵 Total Threats: X threats
- Alert box (green if secure, red/yellow if threats)

---

### 3️⃣ **Third Row - Active Processes**

**Left Table - Top CPU Consumers**:
| Process | CPU % | PID |
|---------|-------|-----|
| Chrome.exe | 🔴 67.5% | 1234 |
| python.exe | 🟡 34.2% | 5678 |
| Code.exe | 🟢 15.1% | 9012 |

**Right Table - Top Memory Consumers**:
| Process | Memory % | PID |
|---------|----------|-----|
| Chrome.exe | 🔴 45.8% | 1234 |
| python.exe | 🟡 28.3% | 5678 |
| Code.exe | 🟢 18.7% | 9012 |

**Color Coding**:
- 🟢 Green badge: < 25% usage
- 🟡 Yellow badge: 25-50% usage
- 🔴 Red badge: > 50% usage

---

### 4️⃣ **Bottom Row - Configuration & Database**

**Left Card - System Configuration**:
- 🖥️ Operating System: Windows (Win32)
- 💻 Python Backend: ✅ Flask Server Active
- 🛡️ Security Mode: Real-time Monitoring
- 🌐 Network: Port 5000 (Localhost)
- ⏱️ Uptime: 0h 15m (example)

**Right Card - Database Status**:
- Connection Status: ✅ Connected (with green dot)
- Total Records: X threat logs
- 💾 MongoDB Atlas Cloud Database
- 🕐 Last sync: Current timestamp

---

## 🔄 Test Auto-Refresh

### What to Check:
1. **Open System Status page**
2. **Wait 5 seconds**
3. **Observe**:
   - ✅ Gauge charts update with new data
   - ✅ Process tables refresh with current data
   - ✅ Timestamps update to current time
   - ✅ CPU/Memory values change (slight variations)

### Browser Console:
Open DevTools (F12) and check Console tab:
- Should see: `📊 Loading System Status page...`
- Should see: `✅ System metrics loaded: {...}`
- Should see updates every 5 seconds
- Should NOT see any errors

---

## ❌ Troubleshooting

### Issue: Gauges Not Showing
**Solution**: 
- Check browser console for Chart.js errors
- Verify Chart.js library loaded (check Network tab)
- Hard refresh: Ctrl + F5

### Issue: Data Shows "Loading..."
**Solution**:
- Check Flask server is running
- Verify `/api/system/status` endpoint works
- Open: http://localhost:5000/api/system/status
- Should return JSON with system metrics

### Issue: Process Tables Empty
**Solution**:
- Verify `/api/running-processes` endpoint works
- Open: http://localhost:5000/api/running-processes
- Should return JSON with process list

### Issue: Updates Not Happening
**Solution**:
- Open browser console
- Check for interval errors
- Verify 5-second interval is running
- Check Network tab for API calls

---

## 🎯 Expected Behavior

### ✅ CORRECT Behavior:
- All sections populate with data within 1 second
- Gauges show colorful doughnut charts
- Process tables show top 5 CPU/Memory consumers
- Data refreshes automatically every 5 seconds
- No console errors
- Smooth transitions between updates

### ❌ INCORRECT Behavior:
- Empty sections with no data
- "Loading..." messages that never resolve
- Console errors about undefined functions
- Charts not rendering
- Data not updating automatically

---

## 📸 Visual Checklist

Before considering test successful, verify:
- [ ] 3 gauge charts visible (CPU, Memory, Disk)
- [ ] Each gauge shows percentage and status
- [ ] AI Engine Status card populated
- [ ] Security Overview shows threat counts
- [ ] Top CPU Consumers table has 5 rows
- [ ] Top Memory Consumers table has 5 rows
- [ ] System Configuration card shows OS info
- [ ] Database Status shows "Connected"
- [ ] Timestamps show current time
- [ ] Data updates every 5 seconds
- [ ] No console errors in browser

---

## 📊 API Testing (Optional)

### Test API Endpoints Directly:

1. **System Status API**:
   ```
   http://localhost:5000/api/system/status
   ```
   Should return:
   ```json
   {
     "monitoring_active": true,
     "baseline_apps_count": 50,
     "learning_complete": true,
     "system_health": {
       "cpu": 35.2,
       "memory": 67.8,
       "disk": 45.1
     },
     "active_processes": 150
   }
   ```

2. **Running Processes API**:
   ```
   http://localhost:5000/api/running-processes
   ```
   Should return:
   ```json
   {
     "processes": [
       {
         "pid": 1234,
         "name": "Chrome.exe",
         "cpu_percent": 45.2,
         "memory_percent": 38.7
       },
       ...
     ]
   }
   ```

3. **Threats API**:
   ```
   http://localhost:5000/api/threats
   ```
   Should return array of threat objects

---

## ✅ Test Completion

Once all checks pass, the System Status page is:
- ✅ Fully functional
- ✅ Displaying real-time data
- ✅ Auto-refreshing correctly
- ✅ Production ready

---

**Test Duration**: ~2 minutes
**Difficulty**: Easy
**Success Rate**: Should be 100% if Flask server running
