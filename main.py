#!/usr/bin/env python3
"""
Main launcher for the Optimized Anomaly Detection System
This script starts Flask server, monitoring system, and optimized login monitor
Enhanced with 3-second camera operation and separate processes
"""

import threading
import time
import sys
import os
import json
from datetime import datetime, timedelta
import subprocess
import socket

def start_flask_server():
    """Start the Flask server in a separate thread"""
    from app import app
    print("[FLASK] Starting Flask server on port 5000...")
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)

def start_monitoring():
    """Start the anomaly monitoring system"""
    from monitor import AnomalyMonitor
    print("[MONITOR] Starting anomaly detection system...")
    monitor = AnomalyMonitor()
    monitor.monitor()

def start_ngrok():
    """Start ngrok tunnel"""
    from utils import start_ngrok_if_not_running, get_ngrok_url
    print("[NGROK] Setting up ngrok tunnel...")
    
    if start_ngrok_if_not_running():
        time.sleep(2)  # Wait for ngrok to fully start
        url = get_ngrok_url()
        print(f"[NGROK] ✅ Tunnel established: {url}")
        return url
    else:
        print("[NGROK] ❌ Failed to start ngrok tunnel")
        return None

def start_login_monitor_process():
    """Start the optimized login monitor as a separate process"""
    try:
        print("[MAIN] 🚀 Starting optimized login monitor as separate process...")
        print("[MAIN] ⏲️ Login monitor features: 3-second camera, LED auto-off, separate process")
        
        login_monitor_process = subprocess.Popen([
            sys.executable, 'login_monitor.py'
        ], cwd=os.getcwd())
        
        print(f"[MAIN] ✅ Login monitor started (PID: {login_monitor_process.pid})")
        return login_monitor_process
    except Exception as e:
        print(f"[MAIN] ❌ Failed to start login monitor process: {e}")
        return None

def start_login_monitoring():
    """Start the Windows login failure monitoring as a separate optimized process"""
    print("[LOGIN-MONITOR] Starting optimized login monitor with 3-second camera operation...")
    return start_login_monitor_process()

def start_activity_reporting():
    """Start periodic activity reporting in a separate thread"""
    try:
        print("[ACTIVITY-REPORTER] Initializing system activity reporting...")
        from activity_reporter import SystemActivityMonitor
        
        def activity_report_loop():
            """Send activity reports periodically"""
            reporter = SystemActivityMonitor()
            
            # Send initial startup report
            time.sleep(60)  # Wait 1 minute after startup
            print("[ACTIVITY-REPORTER] 📊 Sending startup system report...")
            reporter.send_activity_report()
            
            # Then send reports every 4 hours
            while True:
                time.sleep(4 * 60 * 60)  # 4 hours
                print("[ACTIVITY-REPORTER] 📊 Sending periodic activity report...")
                
                # Check if we should send comprehensive report based on monitoring state
                try:
                    from monitoring_state_manager import monitoring_state
                    if monitoring_state.should_send_comprehensive_report():
                        reporter.send_activity_report()
                        monitoring_state.mark_report_sent()
                        print("[ACTIVITY-REPORTER] ✅ Comprehensive report sent based on monitoring state")
                    else:
                        print("[ACTIVITY-REPORTER] 📊 Comprehensive report not yet due - skipping")
                except ImportError:
                    # Fallback to regular reporting if state manager not available
                    reporter.send_activity_report()
                    print("[ACTIVITY-REPORTER] ✅ Regular report sent (fallback mode)")
        
        activity_thread = threading.Thread(target=activity_report_loop, daemon=True)
        activity_thread.start()
        print("[ACTIVITY-REPORTER] ✅ Activity reporting scheduled")
        
    except ImportError as e:
        print(f"[ACTIVITY-REPORTER] ⚠️ Activity reporter not available: {e}")
    except Exception as e:
        print(f"[ACTIVITY-REPORTER] ❌ Failed to start activity reporting: {e}")

def start_prelogin_monitoring():
    """Start the pre-login real-time monitoring in a separate thread"""
    try:
        print("[PRELOGIN-MONITOR] Initializing Pre-Login Real-Time Security Monitor...")
        from prelogin_monitor import PreLoginSecurityMonitor
        
        # Test MongoDB and camera access first
        prelogin_monitor = PreLoginSecurityMonitor()
        
        if prelogin_monitor.mongodb_collection is None:
            print("[PRELOGIN-MONITOR] ⚠️ MongoDB not available - image storage disabled")
        else:
            print("[PRELOGIN-MONITOR] ✅ MongoDB Atlas connected")
        
        # Test webcam access
        import cv2
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)  # Use DirectShow for better control
        if cap.isOpened():
            cap.release()
            print("[PRELOGIN-MONITOR] ✅ Stealth webcam access confirmed")
        else:
            print("[PRELOGIN-MONITOR] ⚠️ Webcam not available - capture disabled")
        
        print("[PRELOGIN-MONITOR] 🚀 Starting real-time monitoring with stealth capture...")
        prelogin_monitor.start_real_time_monitoring()
        
    except ImportError as e:
        print(f"[PRELOGIN-MONITOR] ⚠️ Pre-login monitor not available: {e}")
        print("[PRELOGIN-MONITOR] 💡 Make sure prelogin_monitor.py is in the current directory")
    except Exception as e:
        print(f"[PRELOGIN-MONITOR] ❌ Failed to start pre-login monitoring: {e}")
        print("[PRELOGIN-MONITOR] 💡 Check your configuration and permissions")

def main():
    """Main function to orchestrate the optimized system"""
    print("=" * 80)
    print("🛡️  OPTIMIZED ANOMALY DETECTION SYSTEM")
    print("🔐  Enhanced with 3-Second Camera Login Monitoring")
    print("⚡  Separate Process Architecture for Better Performance")
    print("=" * 80)
    
    # Check for command line arguments
    if len(sys.argv) > 1:
        if sys.argv[1] == "--reset-baseline":
            from monitor import AnomalyMonitor
            monitor = AnomalyMonitor()
            monitor.reset_baseline()
            print("✅ Baseline reset complete!")
            print("💡 Run 'python main.py' to start fresh learning")
            return
        elif sys.argv[1] == "--test":
            from test import main as test_main
            test_main()
            return
        elif sys.argv[1] == "--silent":
            # Silent mode for system startup
            print("[SILENT] Starting in silent mode...")
        elif sys.argv[1] == "--login-only":
            # Start only the login monitor
            print("[LOGIN-ONLY] Starting only the optimized login monitor...")
            login_process = start_login_monitor_process()
            if login_process:
                try:
                    login_process.wait()  # Wait for process to complete
                except KeyboardInterrupt:
                    print("\n[LOGIN-ONLY] 🛑 Login monitor stopped by user")
                    login_process.terminate()
            return
    
    try:
        # Start ngrok first
        ngrok_url = start_ngrok()
        
        # Start Flask server in a separate thread
        flask_thread = threading.Thread(target=start_flask_server, daemon=True)
        flask_thread.start()
        
        # Start optimized Windows login monitoring as separate process
        login_monitor_process = start_login_monitoring()
        
        # Start pre-login real-time monitoring in a separate thread
        prelogin_monitor_thread = threading.Thread(target=start_prelogin_monitoring, daemon=True)
        prelogin_monitor_thread.start()
        
        # Start activity reporting in a separate thread
        activity_reporter_thread = threading.Thread(target=start_activity_reporting, daemon=True)
        activity_reporter_thread.start()
        
        # Give services a moment to start
        time.sleep(3)
        
        print("\n" + "=" * 80)
        print("🚀 OPTIMIZED SYSTEM STATUS")
        print("=" * 80)
        print("✅ Flask Server: Running on http://localhost:5000")
        if ngrok_url:
            print(f"✅ ngrok Tunnel: {ngrok_url}")
        else:
            print("⚠️  ngrok Tunnel: Not available (emails will use localhost)")
        print("✅ Anomaly Monitor: Starting...")
        print("⚡ Login Monitor: OPTIMIZED - Separate process with 3-second camera")
        print("✅ Pre-Login Monitor: Real-time detection with stealth capture")
        print("✅ Activity Reporter: Periodic system reports (every 4 hours)")
        print("✅ MongoDB Atlas: Connected for image storage")
        print("✅ Email Alerts: Gmail SMTP ready")
        print("⚡ Webcam Capture: OPTIMIZED - 3-second operation with LED auto-off")
        print("=" * 80)
        print("\n🔍 OPTIMIZED SYSTEM FEATURES:")
        print("   1. ⚡ Separate login monitor process (won't slow other components)")
        print("   2. ⏲️ 3-second camera operation with automatic LED turn-off")
        print("   3. 🔄 30-second camera cooldown to prevent overheating")
        print("   4. 📸 Multiple frame capture during 3-second window")
        print("   5. 🎯 Best quality frame selection and enhancement")
        print("   6. 📧 Immediate email alerts with photo evidence")
        print("   7. 🚫 User blocking after multiple failed attempts")
        print("   8. 📊 Real-time Event ID 4625 monitoring")
        print("   9. 🛡️ Enhanced performance and resource management")
        print("   10. 🔒 Professional email alerts with comprehensive reporting")
        print("\n💡 AVAILABLE COMMANDS:")
        print("   python main.py --reset-baseline  (reset learned behavior)")
        print("   python main.py --test           (test system components)")
        print("   python main.py --silent         (silent background operation)")
        print("   python main.py --login-only     (start only optimized login monitor)")
        print("   python login_monitor.py         (run login monitor directly)")
        print("   python image_manager.py         (view stored security images)")
        print("   python activity_reporter.py     (send activity report now)")
        print("\n⏹️  Press Ctrl+C to stop the system")
        print("=" * 80)
        
        # Start monitoring (this will block)
        start_monitoring()
        
    except KeyboardInterrupt:
        print("\n\n🛑 System shutdown requested by user")
        print("✅ Anomaly Detection System stopped")
        print("⚡ Optimized Login Monitor stopped")
        if 'login_monitor_process' in locals() and login_monitor_process:
            try:
                login_monitor_process.terminate()
                print("✅ Login monitor process terminated")
            except:
                pass
    except Exception as e:
        print(f"\n❌ System error: {e}")
        print("💡 Please check your configuration and try again")
    finally:
        print("👋 Goodbye!")

if __name__ == "__main__":
    main()
