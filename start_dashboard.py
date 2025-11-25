#!/usr/bin/env python3
"""
Dashboard Launcher
Quick launcher for the Anomaly Detection Web Dashboard
"""

import subprocess
import sys
import os
import time
import threading

def start_dashboard():
    """Start the dashboard server"""
    print("🌐 Starting Anomaly Detection Web Dashboard...")
    print("📊 Dashboard will be available at: http://localhost:5000/dashboard")
    print("🔒 Real-time monitoring and threat analysis")
    print("-" * 60)
    
    try:
        # Start the Flask app
        subprocess.run([sys.executable, "app.py"], cwd=os.getcwd())
    except KeyboardInterrupt:
        print("\n🛑 Dashboard stopped by user")
    except Exception as e:
        print(f"❌ Error starting dashboard: {e}")

def check_monitoring_status():
    """Check if monitoring system is running"""
    baseline_file = "data/baseline_behavior.json"
    if os.path.exists(baseline_file):
        print("✅ Monitoring system baseline found")
        return True
    else:
        print("⚠️  No monitoring baseline found")
        print("💡 Start monitoring with: python monitor.py")
        return False

def open_browser():
    """Open browser to dashboard after delay"""
    import webbrowser
    import time
    
    time.sleep(3)  # Wait for server to start
    try:
        webbrowser.open('http://localhost:5000/dashboard')
        print("🌍 Opening dashboard in browser...")
    except:
        print("💡 Manually open: http://localhost:5000/dashboard")

if __name__ == "__main__":
    print("=" * 60)
    print("🛡️  ANOMALY DETECTION DASHBOARD LAUNCHER")
    print("=" * 60)
    
    # Check system status
    check_monitoring_status()
    
    # Start browser opener in background
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    # Start dashboard
    start_dashboard()
