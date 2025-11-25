# ⚠️ WINDOWS DEFENDER BLOCKING NGROK - FIX GUIDE

## Problem
Windows Defender is blocking ngrok as a "potentially unwanted application" (false positive).

---

## 🔧 SOLUTION 1: Add Windows Defender Exclusion (Recommended)

### Steps:
1. **Open Windows Security**
   - Press `Win + I` to open Settings
   - Go to "Update & Security" → "Windows Security"
   - Click "Virus & threat protection"

2. **Add Exclusion**
   - Scroll down and click "Manage settings" under "Virus & threat protection settings"
   - Scroll down to "Exclusions"
   - Click "Add or remove exclusions"
   - Click "Add an exclusion" → "Folder"
   - Add these folders:
     ```
     D:\Mini Project\Anomoly_Detection\venv
     C:\Users\praga\AppData\Local\Programs\Python\Python310\Lib\site-packages\pyngrok
     ```

3. **Restart Your Terminal**
   - Close PowerShell
   - Open a new PowerShell window
   - Try again: `python setup_ngrok.py test`

---

## 🔧 SOLUTION 2: Use Ngrok Without Pyngrok

If Windows Defender still blocks, download ngrok separately:

### Steps:
1. **Download Ngrok**
   - Go to: https://ngrok.com/download
   - Download Windows version (ZIP file)
   - Extract to: `D:\Mini Project\Anomoly_Detection\ngrok`

2. **Configure Ngrok**
   - Open PowerShell in the ngrok folder
   - Run: `.\ngrok.exe config add-authtoken 2qIJf3t2xYgAZjfRDnSDnFnvqg5_5gnL4zSzmBCdRroPcA4yg`

3. **Start Ngrok Manually**
   ```powershell
   # In one terminal:
   cd "D:\Mini Project\Anomoly_Detection\ngrok"
   .\ngrok.exe http 5000
   
   # In another terminal:
   cd "D:\Mini Project\Anomoly_Detection"
   & "D:/Mini Project/Anomoly_Detection/venv/Scripts/Activate.ps1"
   $env:EMAIL_PASS = "yvpqatrafnzwxoie"
   python master_launcher.py
   ```

---

## 🔧 SOLUTION 3: Disable Ngrok (Use Localhost Only)

If you don't need remote access, the system works perfectly without ngrok:

### Your system will work with:
- ✅ Local dashboard: http://localhost:5000/dashboard
- ✅ Email alerts (without remote buttons)
- ✅ All monitoring features
- ✅ MongoDB cloud storage

### Just run:
```powershell
& "D:/Mini Project/Anomoly_Detection/venv/Scripts/Activate.ps1"
$env:EMAIL_PASS = "yvpqatrafnzwxoie"
python master_launcher.py
```

The system will automatically fall back to localhost URLs in emails.

---

## 🧪 TESTING

After applying Solution 1 or 2, test with:
```powershell
python setup_ngrok.py test
```

You should see:
```
✅ Ngrok is working!
🌍 Test URL: https://abc123.ngrok.io
```

---

## 🎯 RECOMMENDED APPROACH

For your project demonstration:

**For Local Testing:**
- Use Solution 3 (localhost only) - simplest and fastest

**For Remote Access:**
- Use Solution 2 (manual ngrok) - most reliable with Windows Defender

**For Production:**
- Use Solution 1 (add exclusions) - cleanest integration

---

## ✅ YOUR SYSTEM IS ALREADY WORKING!

You don't need ngrok to use your system. It's fully functional without it:
- ✅ Email alerts are working
- ✅ Dashboard is accessible locally
- ✅ MongoDB is storing data
- ✅ All monitoring is active

**Ngrok is optional** - it only adds remote access capability.
