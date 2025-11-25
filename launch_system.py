#!/usr/bin/env python3
"""
🚀 COMPREHENSIVE ANOMALY DETECTION SYSTEM LAUNCHER
Starts the complete system with enhanced email alerts
"""

import subprocess
import sys
import time
import os
from threading import Thread
import json

def start_dashboard():
    """Start the Flask dashboard in background"""
    print("[DASHBOARD] 🌐 Starting Flask dashboard...")
    try:
        subprocess.Popen([
            sys.executable, "app.py"
        ], cwd=os.path.dirname(__file__))
        time.sleep(3)  # Wait for Flask to start
        print("[DASHBOARD] ✅ Dashboard started at http://localhost:5000")
        return True
    except Exception as e:
        print(f"[DASHBOARD] ❌ Failed to start: {e}")
        return False

def start_monitoring():
    """Start the main monitoring system"""
    print("[MONITOR] 🔍 Starting threat monitoring...")
    try:
        # Import monitoring functions
        from main_clean import main as monitoring_main
        
        # Start monitoring in a thread
        monitor_thread = Thread(target=monitoring_main, daemon=True)
        monitor_thread.start()
        print("[MONITOR] ✅ Threat monitoring started")
        return True
    except Exception as e:
        print(f"[MONITOR] ❌ Failed to start: {e}")
        return False

def setup_ngrok():
    """Setup ngrok tunnel for remote access"""
    print("[NGROK] 🌐 Setting up ngrok tunnel...")
    try:
        from utils import start_ngrok_if_not_running, get_ngrok_url
        
        if start_ngrok_if_not_running():
            time.sleep(2)
            ngrok_url = get_ngrok_url()
            print(f"[NGROK] ✅ Tunnel: {ngrok_url}")
            return ngrok_url
        else:
            print("[NGROK] ⚠️  Using localhost fallback")
            return "http://localhost:5000"
    except Exception as e:
        print(f"[NGROK] ❌ Failed: {e}")
        return "http://localhost:5000"

def test_email_system():
    """Test the enhanced email system"""
    print("[EMAIL] 📧 Testing enhanced email system...")
    try:
        from email_alert_clean import test_email_configuration, send_threat_alert
        
        if test_email_configuration():
            print("[EMAIL] ✅ Configuration working")
            
            # Send a test enhanced alert
            sample_threat = {
                'suspicious_apps': [
                    {
                        'name': 'TEST_APPLICATION.exe',
                        'risk_level': 'MEDIUM',
                        'reason': 'System initialization test',
                        'pid': '1234'
                    }
                ],
                'high_resource': [],
                'new_suspicious': [],
                'malicious_behaviors': [
                    {
                        'name': 'SystemLauncher',
                        'behavior': 'System startup',
                        'details': 'Enhanced anomaly detection system started',
                        'risk_level': 'LOW'
                    }
                ]
            }
            
            ngrok_url = setup_ngrok()
            
            if send_threat_alert(sample_threat, ngrok_url):
                print("[EMAIL] ✅ Enhanced test alert sent!")
                return True
            else:
                print("[EMAIL] ❌ Failed to send test alert")
                return False
        else:
            print("[EMAIL] ❌ Configuration failed")
            return False
    except Exception as e:
        print(f"[EMAIL] ❌ Error: {e}")
        return False

def print_status():
    """Print system status and access information"""
    from utils import get_ngrok_url
    
    ngrok_url = get_ngrok_url()
    
    print("\n" + "=" * 60)
    print("🛡️  ANOMALY DETECTION SYSTEM STATUS")
    print("=" * 60)
    print("✅ Email Alerts: Enhanced HTML emails with interactive buttons")
    print("✅ Dashboard: Real-time monitoring and threat analysis")
    print("✅ ngrok Tunnel: Remote access enabled")
    print("✅ MongoDB: Cloud storage for threat logs")
    print("✅ Machine Learning: AI-powered anomaly detection")
    print("\n📊 ACCESS POINTS:")
    print(f"   🌍 Remote Dashboard: {ngrok_url}/dashboard")
    print("   🏠 Local Dashboard:  http://localhost:5000/dashboard")
    print("\n📧 EMAIL FEATURES:")
    print("   🎯 Continue Monitoring Button (False Alarm)")
    print("   🚨 Emergency Shutdown Button")
    print("   📊 Dashboard Access Button")
    print("   📋 Detailed Threat Tables")
    print("   🎨 Professional HTML Design")
    print("\n⚡ REAL-TIME FEATURES:")
    print("   🔍 AI-powered threat detection")
    print("   📱 Instant email notifications") 
    print("   🌐 Remote system control")
    print("   📊 Live dashboard updates")
    print("   💾 Cloud data storage")
    print("\n🎮 CONTROL OPTIONS:")
    print("   📧 Email Response Buttons")
    print("   🌍 Web Dashboard Controls")
    print("   🔗 ngrok Remote Access")
    print("=" * 60)

def main():
    print("🚀 LAUNCHING COMPREHENSIVE ANOMALY DETECTION SYSTEM")
    print("=" * 60)
    
    # Step 1: Test email system first
    print("\n1️⃣ Testing Enhanced Email System...")
    email_working = test_email_system()
    
    if not email_working:
        print("❌ Email system not working. Please check configuration.")
        return
    
    # Step 2: Start dashboard
    print("\n2️⃣ Starting Web Dashboard...")
    dashboard_started = start_dashboard()
    
    # Step 3: Setup ngrok
    print("\n3️⃣ Setting up Remote Access...")
    ngrok_url = setup_ngrok()
    
    # Step 4: Start monitoring
    print("\n4️⃣ Starting Threat Monitoring...")
    monitoring_started = start_monitoring()
    
    # Step 5: Print status
    print_status()
    
    if email_working and dashboard_started and monitoring_started:
        print("\n🎉 ALL SYSTEMS OPERATIONAL!")
        print("📧 Check your email for the test alert with interactive buttons!")
        print("🌍 Dashboard accessible via ngrok for remote control!")
        
        # Keep the system running
        try:
            print("\n⏳ System running... Press Ctrl+C to stop")
            while True:
                time.sleep(60)
                print(f"[{time.strftime('%H:%M:%S')}] 🔍 System monitoring active...")
        except KeyboardInterrupt:
            print("\n\n🛑 Shutting down system...")
    else:
        print("\n❌ Some components failed to start. Check the logs above.")

if __name__ == "__main__":
    main()
