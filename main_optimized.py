#!/usr/bin/env python3
"""
Main launcher for the Anomaly Detection System
This script starts both the Flask server and the monitoring system
Optimized with separate login monitor process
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
    """Start the login monitor as a separate process"""
    try:
        print("[MAIN] 🚀 Starting optimized login monitor as separate process...")
        login_monitor_process = subprocess.Popen([
            sys.executable, 'login_monitor.py'
        ], cwd=os.getcwd())
        print(f"[MAIN] ✅ Login monitor started (PID: {login_monitor_process.pid})")
        return login_monitor_process
    except Exception as e:
        print(f"[MAIN] ❌ Failed to start login monitor process: {e}")
        return None

def start_login_monitoring():
    """Start the Windows login failure monitoring as a separate process"""
    print("[LOGIN-MONITOR] Starting optimized login monitor as separate process...")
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
        
        def prelogin_monitor_loop():
            """Run pre-login monitoring loop"""
            try:
                prelogin_monitor.start_monitoring()
            except Exception as e:
                print(f"[PRELOGIN-MONITOR] ❌ Monitoring error: {e}")
        
        prelogin_thread = threading.Thread(target=prelogin_monitor_loop, daemon=True)
        prelogin_thread.start()
        print("[PRELOGIN-MONITOR] ✅ Pre-login monitoring started")
        
    except ImportError as e:
        print(f"[PRELOGIN-MONITOR] ⚠️ Pre-login monitor not available: {e}")
    except Exception as e:
        print(f"[PRELOGIN-MONITOR] ❌ Failed to start pre-login monitoring: {e}")

def main():
    """Main function"""
    print("🔒 OPTIMIZED ANOMALY DETECTION SYSTEM")
    print("=" * 60)
    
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
        elif sys.argv[1] == "--login-monitor-only":
            # Run only the login monitor for testing
            print("[TEST] Starting login monitor only...")
            start_login_monitoring()
            return
    
    try:
        # Start ngrok first
        ngrok_url = start_ngrok()
        
        # Start Flask server in a separate thread
        flask_thread = threading.Thread(target=start_flask_server, daemon=True)
        flask_thread.start()
        
        # Start optimized login monitoring as separate process
        login_monitor_process = start_login_monitoring()
        
        # Start pre-login real-time monitoring in a separate thread
        prelogin_monitor_thread = threading.Thread(target=start_prelogin_monitoring, daemon=True)
        prelogin_monitor_thread.start()
        
        # Start activity reporting in a separate thread
        activity_reporter_thread = threading.Thread(target=start_activity_reporting, daemon=True)
        activity_reporter_thread.start()
        
        # Give services a moment to start
        time.sleep(3)
        
        print("\n" + "=" * 60)
        print("🚀 OPTIMIZED SYSTEM STATUS")
        print("=" * 60)
        print("✅ Flask Server: Running on http://localhost:5000")
        if ngrok_url:
            print(f"✅ ngrok Tunnel: {ngrok_url}")
        else:
            print("⚠️  ngrok Tunnel: Not available (emails will use localhost)")
        print("✅ Anomaly Monitor: Starting...")
        print("✅ Login Monitor: FAST real-time monitoring (<1 second detection!)")
        print("✅ Pre-Login Monitor: Real-time detection with stealth capture")
        print("✅ Activity Reporter: Periodic system reports (every 4 hours)")
        print("✅ Email Alerts: Gmail SMTP ready")
        print("✅ Webcam Capture: Optimized 3-second operation with auto LED-off")
        print("=" * 60)
        print("\n🔍 The optimized system will:")
        print("   1. Check for existing learned behavior")
        print("   2. Learn your behavior (2 min) if needed OR use saved baseline")
        print("   3. Monitor for anomalies continuously")
        print("   4. Monitor Windows login failures with FAST 1-second polling (<1s detection!)")
        print("   5. Capture webcam images for exactly 3 seconds then turn off camera and LED")
        print("   6. Monitor pre-login failed attempts in real-time")
        print("   7. Send immediate email alerts when threats are detected")
        print("   8. Send periodic activity reports (every 4 hours)")
        print("   9. Block unknown users after multiple failed attempts")
        print("   10. Automatic startup monitoring at system boot")
        print("\n💡 Optimization Features:")
        print("   🚀 Login monitor runs as separate process (won't slow down main system)")
        print("   ⚡ FAST 1-second polling for near instant detection (no admin required!)")
        print("   🎯 <1 second detection delay for failed login attempts at login screen")
        print("   📸 Camera operates for exactly 3 seconds then automatically turns off")
        print("   💡 LED suppression and automatic LED turn-off after capture")
        print("   ⏱️ 30-second cooldown between camera activations")
        print("   🔄 Multiple frame capture during 3-second window for best quality")
        print("   📡 Fast event polling optimized for immediate threat detection")
        print("   🛡️ Focuses on interactive login attempts (types 2, 10, 11)")
        print("   ⚡ Optimized resource usage and performance")
        print("\n💡 Commands:")
        print("   python main.py --reset-baseline     (to reset learned behavior)")
        print("   python main.py --test              (to test system components)")
        print("   python main.py --silent            (for silent background operation)")
        print("   python main.py --login-monitor-only (to test login monitor)")
        print("   python login_monitor.py            (to run login monitor separately)")
        print("   python image_manager.py            (to view stored security images)")
        print("   python activity_reporter.py        (to send activity report now)")
        print("   install_startup.bat                (to setup automatic startup)")
        print("\n⏹️  Press Ctrl+C to stop the system")
        print("=" * 60)
        
        # Start monitoring (this will block)
        start_monitoring()
        
    except KeyboardInterrupt:
        print("\n\n🛑 System shutdown requested by user")
        print("✅ Anomaly Detection System stopped")
        print("✅ Login Monitoring stopped")
        print("✅ Optimized monitoring processes terminated")
    except Exception as e:
        print(f"\n❌ System error: {e}")
        print("💡 Please check your configuration and try again")
    finally:
        print("👋 Goodbye!")

if __name__ == "__main__":
    main()
