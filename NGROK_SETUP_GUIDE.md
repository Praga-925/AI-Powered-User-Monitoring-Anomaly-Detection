# 🚀 NGROK REMOTE ACCESS SETUP GUIDE

## What is Ngrok?
Ngrok creates a secure tunnel to your local dashboard, allowing you to:
- 📱 Access your security dashboard from anywhere
- 🔔 Click interactive buttons in email alerts
- 🌍 Monitor your system remotely

---

## 🔧 SETUP INSTRUCTIONS

### Step 1: Get Your Ngrok Authtoken (FREE)

1. Go to: https://ngrok.com
2. Sign up for a free account (takes 30 seconds)
3. After login, go to: https://dashboard.ngrok.com/get-started/your-authtoken
4. Copy your authtoken (looks like: `2abc123def456ghi789jkl0mno1pqrs_2tuv`)

### Step 2: Configure Ngrok

**Option A: Interactive Setup (Recommended)**
```powershell
python setup_ngrok.py setup
```
Then paste your authtoken when prompted.

**Option B: Command Line Setup**
```powershell
ngrok config add-authtoken YOUR_AUTHTOKEN_HERE
```

**Option C: Manual Configuration**
Edit `utils.py` and add your authtoken at line ~695:
```python
conf.get_default().auth_token = "YOUR_AUTHTOKEN_HERE"
```

### Step 3: Test Ngrok
```powershell
python setup_ngrok.py test
```

---

## 🎯 HOW IT WORKS

### Without Ngrok (Current):
```
Email Alert → Button → http://localhost:5000 ❌ (Only works on your PC)
```

### With Ngrok (After Setup):
```
Email Alert → Button → https://abc123.ngrok.io ✅ (Works from anywhere!)
```

---

## 🚀 LAUNCHING YOUR SYSTEM

After ngrok is configured, start your system:

```powershell
# Activate virtual environment
& "D:/Mini Project/Anomoly_Detection/venv/Scripts/Activate.ps1"

# Set email password
$env:EMAIL_PASS = "yvpqatrafnzwxoie"

# Launch system
python master_launcher.py
```

You'll see:
```
[NGROK] ✅ Tunnel established: https://abc123.ngrok.io
🌍 Remote Dashboard: https://abc123.ngrok.io/dashboard
```

---

## 📧 EMAIL ALERTS WITH NGROK

Your email alerts will now include buttons that work from anywhere:
- **Continue Monitoring** - Acknowledge the alert
- **Emergency Shutdown** - Stop threats remotely
- **View Dashboard** - Open your dashboard (works remotely!)

---

## 🔍 CHECKING NGROK STATUS

```powershell
# See active tunnels
python setup_ngrok.py status

# Test connection
python setup_ngrok.py test
```

---

## ⚠️ IMPORTANT NOTES

### Free Tier Limitations:
- ✅ 1 tunnel at a time
- ✅ Random URL (changes on restart)
- ✅ HTTPS support
- ⏱️ 2-hour session timeout

### Paid Tier Benefits:
- 🎯 Custom subdomain (e.g., `mysecurity.ngrok.io`)
- 🔄 Multiple tunnels
- ⏰ No session timeout
- 🔒 IP whitelisting

### Security Tips:
1. ✅ Keep your authtoken private
2. ✅ Use strong passwords for email alerts
3. ✅ Monitor access logs in ngrok dashboard
4. ✅ Disable ngrok when not needed

---

## 🐛 TROUBLESHOOTING

### Error: "authtoken not found"
```powershell
python setup_ngrok.py setup
# Enter your authtoken
```

### Error: "tunnel already exists"
- Close other ngrok instances
- Or use: `ngrok kill` to stop all tunnels

### Can't access remote URL
- Check if firewall is blocking port 5000
- Verify system is running: `python master_launcher.py`
- Check ngrok status: `python setup_ngrok.py status`

---

## 🎉 YOU'RE READY!

Once configured, your system will automatically:
1. ✅ Start ngrok tunnel on launch
2. ✅ Include public URL in emails
3. ✅ Enable remote dashboard access
4. ✅ Allow remote security actions

**Start monitoring now:**
```powershell
python master_launcher.py
```

---

## 📚 Additional Resources

- Ngrok Dashboard: https://dashboard.ngrok.com
- Ngrok Documentation: https://ngrok.com/docs
- Your Project Dashboard: http://localhost:5000/dashboard
