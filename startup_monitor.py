#!/usr/bin/env python3
"""
STARTUP MONITOR - PRE-LOGIN SECURITY
Runs automatically at Windows startup BEFORE user login
Monitors login screen and detects failed attempts immediately
"""

import os
import sys
import time
import threading
import subprocess
from datetime import datetime
import json

def setup_logging():
    """Setup logging for startup monitor"""
    try:
        os.makedirs("logs", exist_ok=True)
        log_file = f"logs/startup_monitor_{datetime.now().strftime('%Y%m%d')}.log"
        
        def log(message):
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            log_entry = f"[{timestamp}] {message}\n"
            
            # Write to file
            try:
                with open(log_file, 'a') as f:
                    f.write(log_entry)
            except:
                pass
            
            # Also print to console
            print(f"[STARTUP] {message}")
        
        return log
    except Exception as e:
        def log(message):
            print(f"[STARTUP] {message}")
        return log

def create_startup_config():
    """Create configuration for startup monitoring"""
    config = {
        "startup_mode": True,
        "pre_login_monitoring": True,
        "immediate_alerts": True,
        "stealth_webcam": True,
        "user_blocking": True,
        "email": {
            "sender_email": "praga.jv@gmail.com",
            "sender_password": "rpdqvzkcyswqzvym",
            "recipient_email": "praga.jv@gmail.com",
            "smtp_server": "smtp.gmail.com",
            "smtp_port": 587,
            "enable_alerts": True
        },
        "monitoring": {
            "check_interval_seconds": 3,
            "max_failed_attempts": 3,
            "block_duration_minutes": 30,
            "event_log_monitoring": True,
            "real_time_detection": True
        }
    }
    
    try:
        os.makedirs("config", exist_ok=True)
        with open("config/startup_config.json", 'w') as f:
            json.dump(config, f, indent=4)
        return config
    except Exception as e:
        return config

def send_startup_notification(log):
    """Send email notification that monitoring has started"""
    try:
        import smtplib
        from email.mime.multipart import MIMEMultipart
        from email.mime.text import MIMEText
        import socket
        
        # Email configuration
        SMTP_SERVER = "smtp.gmail.com"
        SMTP_PORT = 587
        EMAIL_ADDRESS = "praga.jv@gmail.com"
        EMAIL_PASSWORD = "rpdqvzkcyswqzvym"
        TO_EMAIL = "praga.jv@gmail.com"
        
        hostname = socket.gethostname()
        
        subject = f"🛡️ LOGIN SECURITY MONITOR ACTIVATED - {hostname}"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; background-color: #f8f9fa; margin: 0; padding: 20px; }}
                .container {{ max-width: 600px; margin: 0 auto; background-color: white; border-radius: 10px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
                .header {{ background: linear-gradient(135deg, #28a745, #20c997); color: white; padding: 30px; text-align: center; }}
                .content {{ padding: 30px; }}
                .info-box {{ background-color: #d4edda; border: 1px solid #c3e6cb; border-radius: 5px; padding: 15px; margin: 20px 0; }}
                .footer {{ text-align: center; color: #6c757d; font-size: 12px; padding: 20px; background-color: #f8f9fa; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🛡️ SECURITY SYSTEM ACTIVATED</h1>
                    <p>Login Screen Protection Now Active</p>
                </div>
                
                <div class="content">
                    <div class="info-box">
                        <h3 style="color: #155724; margin-top: 0;">✅ SYSTEM STATUS: PROTECTED</h3>
                        <p><strong>Your login screen security monitor is now active and protecting your device.</strong></p>
                    </div>
                    
                    <h3>📊 Active Protection Features:</h3>
                    <ul>
                        <li>✅ <strong>Real-time login monitoring</strong> - Detects wrong password attempts instantly</li>
                        <li>✅ <strong>Immediate email alerts</strong> - Get notified of any security events</li>
                        <li>✅ <strong>Stealth webcam capture</strong> - Silent photos during failed login attempts</li>
                        <li>✅ <strong>User account blocking</strong> - Automatic blocking after 3 failed attempts</li>
                        <li>✅ <strong>Windows Event Log monitoring</strong> - Monitors Event ID 4625 in real-time</li>
                        <li>✅ <strong>Firewall protection</strong> - Enhanced IP-based blocking</li>
                    </ul>
                    
                    <h3>🖥️ System Information:</h3>
                    <ul>
                        <li><strong>Computer:</strong> {hostname}</li>
                        <li><strong>Startup Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</li>
                        <li><strong>Monitoring Mode:</strong> Pre-Login Security (System Level)</li>
                        <li><strong>Protection Level:</strong> Maximum</li>
                    </ul>
                    
                    <div class="info-box">
                        <h4 style="color: #155724; margin-top: 0;">🔒 What This Means:</h4>
                        <p>Your system is now monitoring the Windows login screen 24/7. Any wrong password attempts will be:</p>
                        <ul>
                            <li>Detected instantly in real-time</li>
                            <li>Reported via immediate email alerts</li>
                            <li>Captured with stealth webcam photos</li>
                            <li>Blocked after multiple failed attempts</li>
                        </ul>
                    </div>
                    
                    <h3>📧 You Will Receive Alerts For:</h3>
                    <ul>
                        <li>🚨 Any failed login attempts (immediate alerts)</li>
                        <li>🔥 Multiple rapid login failures (burst attacks)</li>
                        <li>🚫 User account blocking events</li>
                        <li>📊 Periodic security status reports</li>
                    </ul>
                </div>
                
                <div class="footer">
                    <p><strong>Login Security Monitor</strong> - Automatic Startup Protection</p>
                    <p>System activated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                    <p>Your device is now protected 24/7</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        msg = MIMEMultipart('alternative')
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = TO_EMAIL
        msg['Subject'] = subject
        
        html_part = MIMEText(html_content, 'html')
        msg.attach(html_part)
        
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        log("✅ Startup notification email sent successfully")
        
    except Exception as e:
        log(f"⚠️ Could not send startup notification: {e}")

def main():
    """Main startup monitor function"""
    log = setup_logging()
    
    log("🛡️ LOGIN SECURITY MONITOR - STARTUP MODE")
    log("=" * 50)
    log(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    log("🔒 Pre-login monitoring mode ACTIVE")
    log("📱 Monitoring Windows login screen...")
    
    # Create startup configuration
    config = create_startup_config()
    log("⚙️ Startup configuration created")
    
    # Send startup notification
    send_startup_notification(log)
    
    # Wait a bit for system to stabilize
    time.sleep(10)
    
    try:
        # Import and start the main monitoring system
        log("🚀 Initializing main monitoring system...")
        
        # Change to the script directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        os.chdir(script_dir)
        log(f"📁 Working directory: {script_dir}")
        
        # Import monitoring components
        try:
            from main import WindowsLoginMonitor
            
            log("✅ Login monitor imported successfully")
            
            # Create and start login monitor
            login_monitor = WindowsLoginMonitor()
            log("✅ Login monitor instance created")
            
            # Start monitoring in a separate thread
            def start_login_monitoring():
                try:
                    log("🔍 Starting Windows login failure monitoring...")
                    login_monitor.monitor_failed_logins()
                except Exception as e:
                    log(f"❌ Login monitoring error: {e}")
            
            monitor_thread = threading.Thread(target=start_login_monitoring, daemon=True)
            monitor_thread.start()
            log("✅ Login monitoring thread started")
            
        except ImportError as e:
            log(f"⚠️ Could not import main monitoring: {e}")
            log("🔄 Falling back to basic monitoring...")
            
            # Fallback to basic monitoring
            from realtime_login_monitor import RealTimeLoginMonitor
            
            basic_monitor = RealTimeLoginMonitor()
            log("✅ Real-time monitor created as fallback")
            
            def start_basic_monitoring():
                try:
                    log("🔍 Starting real-time login monitoring...")
                    basic_monitor.start_monitoring()
                except Exception as e:
                    log(f"❌ Basic monitoring error: {e}")
            
            basic_thread = threading.Thread(target=start_basic_monitoring, daemon=True)
            basic_thread.start()
            log("✅ Basic monitoring thread started")
        
        # Keep the startup monitor running
        log("🛡️ Startup monitor active - keeping system protected...")
        log("💡 Login screen is now being monitored 24/7")
        
        # Main monitoring loop
        while True:
            try:
                time.sleep(60)  # Check every minute
                log("⚡ Monitoring active - login screen protected")
                
            except KeyboardInterrupt:
                log("🛑 Startup monitor stopped by user")
                break
            except Exception as e:
                log(f"❌ Monitoring error: {e}")
                time.sleep(30)  # Wait and continue
                
    except Exception as e:
        log(f"❌ Failed to start monitoring system: {e}")
        log("🔄 System will retry in 60 seconds...")
        time.sleep(60)

if __name__ == "__main__":
    # Ensure this runs with minimal dependencies
    try:
        main()
    except Exception as e:
        print(f"[STARTUP] ❌ Critical error: {e}")
        time.sleep(30)  # Keep window open for debugging
