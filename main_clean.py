#!/usr/bin/env python3
"""
🛡️ CLEAN ANOMALY DETECTION SYSTEM (NO CAMERA)
Enhanced Security Monitoring with Email Alerts & MongoDB Logging
"""

import os
import sys
import time
import threading
import schedule
from datetime import datetime, timedelta
import json
import csv
import io
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import smtplib

# Import your existing modules
from monitor import AnomalyMonitor
from app import DashboardData
from utils import get_ngrok_url, start_ngrok_if_not_running
from email_alert_clean import send_threat_alert, send_test_email

# MongoDB integration
try:
    from mongodb_manager import get_mongodb_manager
    MONGODB_AVAILABLE = True
except ImportError:
    print("⚠️ Warning: MongoDB manager not available")
    MONGODB_AVAILABLE = False

class CleanAnomalyDetectionSystem:
    def __init__(self):
        self.running = False
        self.dashboard_data = DashboardData()
        self.mongodb_manager = None
        self.anomaly_monitor = AnomalyMonitor()
        
        # Email configuration
        self.email_user = os.getenv('EMAIL_USER', "praga.jv@gmail.com")
        self.email_receiver = os.getenv('EMAIL_RECEIVER', "praga.jv@gmail.com")
        self.email_password = os.getenv('EMAIL_PASS', "yvpqatrafnzwxoie")
        
        # Initialize MongoDB
        if MONGODB_AVAILABLE:
            try:
                self.mongodb_manager = get_mongodb_manager()
                if self.mongodb_manager.is_connected():
                    print("[SYSTEM] ✅ MongoDB connected for data storage")
                else:
                    print("[SYSTEM] ❌ MongoDB connection failed")
            except Exception as e:
                print(f"[SYSTEM] ❌ MongoDB error: {e}")
        
        print("=" * 80)
        print("🛡️  CLEAN ANOMALY DETECTION SYSTEM")
        print("🔐  Enhanced Security Monitoring (NO CAMERA)")
        print("📧  Email Alerts & MongoDB Logging")
        print("=" * 80)
        
    def setup_email_environment(self):
        """Setup email configuration with environment variables"""
        print("\n📧 EMAIL CONFIGURATION:")
        print(f"   📤 From: {self.email_user}")
        print(f"   📥 To: {self.email_receiver}")
        print(f"   🔑 Password: {'✅ Configured' if self.email_password else '❌ Missing'}")
        print("\n⚠️  IMPORTANT: Use Google App Password (16-digit)")
        print("   1. Go to Google Account → Security → App Passwords")
        print("   2. Generate new app password for 'Mail'")
        print("   3. Set environment variable: EMAIL_PASS=your_16_digit_password")
        print()
        
        # Test email configuration
        return self.test_email_connection()
    
    def test_email_connection(self):
        """Test Gmail SMTP connection"""
        try:
            print("[EMAIL-TEST] Testing Gmail SMTP connection...")
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                server.login(self.email_user, self.email_password)
                print("[EMAIL-TEST] ✅ Gmail SMTP connection successful!")
                return True
        except Exception as e:
            print(f"[EMAIL-TEST] ❌ Gmail SMTP failed: {e}")
            print("[EMAIL-TEST] 🔧 Fix: Update your Google App Password")
            return False
    
    def send_security_log_email(self, log_data, subject_prefix="[SECURITY LOG REPORT]"):
        """Send security logs as email with CSV attachment"""
        try:
            # Create email message
            msg = MIMEMultipart()
            msg["Subject"] = f"{subject_prefix} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            msg["From"] = self.email_user
            msg["To"] = self.email_receiver
            
            # Email body
            body = f"""
🛡️ SECURITY LOG REPORT

📅 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
📊 Total Events: {len(log_data)}
🔗 Dashboard: {get_ngrok_url()}

This email contains the complete security log as a CSV attachment.

Best regards,
Anomaly Detection System
            """
            
            msg.attach(MIMEText(body, "plain"))
            
            # Create CSV attachment
            if log_data:
                csv_data = io.StringIO()
                if log_data:
                    fieldnames = log_data[0].keys()
                    writer = csv.DictWriter(csv_data, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(log_data)
                
                # Attach CSV
                attachment = MIMEBase('application', 'octet-stream')
                attachment.set_payload(csv_data.getvalue().encode())
                encoders.encode_base64(attachment)
                attachment.add_header(
                    'Content-Disposition',
                    f'attachment; filename=security_log_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
                )
                msg.attach(attachment)
            
            # Send email
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                server.login(self.email_user, self.email_password)
                server.sendmail(self.email_user, self.email_receiver, msg.as_string())
                print(f"[EMAIL] ✅ Security log sent to {self.email_receiver}")
                return True
                
        except Exception as e:
            print(f"[EMAIL] ❌ Failed to send security log: {e}")
            return False
    
    def send_threat_alert_email(self, threat_data):
        """Send immediate threat alert email"""
        try:
            # Create email message
            msg = MIMEMultipart()
            msg["Subject"] = f"[THREAT ALERT] - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            msg["From"] = self.email_user
            msg["To"] = self.email_receiver
            
            # Email body
            threat_details = ""
            if isinstance(threat_data, dict):
                for category, threats in threat_data.items():
                    if threats:
                        threat_details += f"\n{category.upper()}:\n"
                        for threat in threats:
                            if isinstance(threat, dict):
                                threat_details += f"  - {threat.get('name', 'Unknown')}: {threat.get('reason', 'No reason')}\n"
            
            body = f"""
🚨 SECURITY THREAT DETECTED

📅 Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
📍 Location: System Location
🔗 Dashboard: {get_ngrok_url()}

THREAT DETAILS:
{threat_details}

Take immediate action if necessary.

Best regards,
Anomaly Detection System
            """
            
            msg.attach(MIMEText(body, "plain"))
            
            # Send email
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                server.login(self.email_user, self.email_password)
                server.sendmail(self.email_user, self.email_receiver, msg.as_string())
                print(f"[THREAT-EMAIL] ✅ Alert sent to {self.email_receiver}")
                return True
                
        except Exception as e:
            print(f"[THREAT-EMAIL] ❌ Failed to send alert: {e}")
            return False
    
    def get_security_logs_from_mongodb(self, hours=24):
        """Retrieve security logs from MongoDB"""
        if not self.mongodb_manager:
            return []
        
        try:
            # Get threat logs from last 24 hours
            threat_logs = self.mongodb_manager.get_data('threat_logs', hours)
            
            # Convert to standard format
            logs = []
            for log in threat_logs:
                logs.append({
                    'timestamp': log.get('timestamp', ''),
                    'threat_type': log.get('threat_type', 'Unknown'),
                    'app_name': log.get('app_name', 'Unknown'),
                    'risk_level': log.get('risk_level', 'Unknown'),
                    'description': log.get('description', ''),
                    'details': log.get('details', '')
                })
            
            return logs
        except Exception as e:
            print(f"[MONGODB] ❌ Error retrieving logs: {e}")
            return []
    
    def send_daily_security_report(self):
        """Send daily security log report"""
        print("[DAILY-REPORT] 📊 Generating daily security report...")
        
        # Get logs from last 24 hours
        logs = self.get_security_logs_from_mongodb(24)
        
        if not logs:
            print("[DAILY-REPORT] ℹ️ No security events in last 24 hours")
            # Send empty report
            self.send_security_log_email([], "[DAILY SECURITY REPORT] - No Events")
        else:
            print(f"[DAILY-REPORT] 📊 Found {len(logs)} security events")
            self.send_security_log_email(logs, "[DAILY SECURITY REPORT]")
    
    def start_anomaly_monitoring(self):
        """Start the main anomaly detection loop (NO CAMERA)"""
        print("[ANOMALY-MONITOR] 🚀 Starting clean anomaly detection...")
        
        def monitoring_loop():
            while self.running:
                try:
                    # Run anomaly detection (your existing monitor.py logic)
                    # This should return detected threats
                    threats = self.run_anomaly_detection()
                    
                    if threats:
                        print(f"[THREATS] ⚠️ Detected {len(threats)} threats")
                        
                        # Send immediate threat alert
                        self.send_threat_alert_email(threats)
                        
                        # Store in MongoDB
                        if self.mongodb_manager:
                            for threat in threats:
                                try:
                                    self.mongodb_manager.store_threat_log(threat)
                                    print(f"[MONGODB] 💾 Stored threat: {threat.get('app_name', 'Unknown')}")
                                except Exception as e:
                                    print(f"[MONGODB] ❌ Error storing threat: {e}")
                    
                    # Wait before next check
                    time.sleep(60)  # Check every minute
                    
                except Exception as e:
                    print(f"[ANOMALY-MONITOR] ❌ Error in monitoring loop: {e}")
                    time.sleep(10)  # Short wait on error
        
        # Start monitoring in separate thread
        monitoring_thread = threading.Thread(target=monitoring_loop, daemon=True)
        monitoring_thread.start()
        print("[ANOMALY-MONITOR] ✅ Clean monitoring started (no camera)")
    
    def run_anomaly_detection(self):
        """Run your existing anomaly detection logic"""
        try:
            # Use the existing anomaly monitor
            threats = self.anomaly_monitor.detect_anomalies()
            return threats if threats else []
        except Exception as e:
            print(f"[ANOMALY-DETECTION] ❌ Error: {e}")
            return []
    
    def setup_scheduled_tasks(self):
        """Setup scheduled email reports"""
        # Schedule daily report at 9 AM
        schedule.every().day.at("09:00").do(self.send_daily_security_report)
        
        # Schedule weekly summary on Mondays at 9 AM
        schedule.every().monday.at("09:00").do(self.send_weekly_summary)
        
        print("[SCHEDULER] ⏰ Scheduled tasks:")
        print("   📅 Daily report: 9:00 AM")
        print("   📅 Weekly summary: Monday 9:00 AM")
    
    def send_weekly_summary(self):
        """Send weekly security summary"""
        print("[WEEKLY-REPORT] 📊 Generating weekly security summary...")
        logs = self.get_security_logs_from_mongodb(168)  # 7 days
        self.send_security_log_email(logs, "[WEEKLY SECURITY SUMMARY]")
    
    def start_flask_dashboard(self):
        """Start Flask dashboard in separate thread"""
        def run_flask():
            try:
                from app import app
                app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
            except Exception as e:
                print(f"[FLASK] ❌ Error starting dashboard: {e}")
        
        flask_thread = threading.Thread(target=run_flask, daemon=True)
        flask_thread.start()
        print("[FLASK] 🌐 Dashboard started on http://localhost:5000")
    
    def start_scheduler(self):
        """Start the scheduler for periodic tasks"""
        def scheduler_loop():
            while self.running:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        
        scheduler_thread = threading.Thread(target=scheduler_loop, daemon=True)
        scheduler_thread.start()
        print("[SCHEDULER] ⏰ Scheduled tasks started")
    
    def start_system(self):
        """Start the complete system"""
        print("\n🚀 STARTING CLEAN ANOMALY DETECTION SYSTEM...")
        
        # Setup email configuration
        email_ok = self.setup_email_environment()
        if not email_ok:
            print("⚠️ Email configuration issues detected. Continuing anyway...")
        
        # Setup ngrok tunnel
        start_ngrok_if_not_running()
        ngrok_url = get_ngrok_url()
        print(f"[NGROK] 🌐 Tunnel: {ngrok_url}")
        
        # Start Flask dashboard
        self.start_flask_dashboard()
        
        # Setup scheduled tasks
        self.setup_scheduled_tasks()
        self.start_scheduler()
        
        # Start anomaly monitoring
        self.running = True
        self.start_anomaly_monitoring()
        
        print("\n" + "=" * 80)
        print("✅ SYSTEM STATUS:")
        print(f"   🌐 Dashboard: http://localhost:5000")
        print(f"   🔗 Remote: {ngrok_url}")
        print(f"   📧 Email: {self.email_user} → {self.email_receiver}")
        print(f"   📊 MongoDB: {'✅ Connected' if self.mongodb_manager else '❌ Unavailable'}")
        print(f"   📷 Camera: ❌ DISABLED (Clean system)")
        print("=" * 80)
        print("⏹️  Press Ctrl+C to stop the system")
        print("💡 Commands:")
        print("   python main_clean.py --test-email   (test email sending)")
        print("   python main_clean.py --send-report  (send report now)")
        print("=" * 80)
        
        return True
    
    def stop_system(self):
        """Stop the system gracefully"""
        print("\n[SYSTEM] ⏹️ Stopping clean anomaly detection system...")
        self.running = False
        print("[SYSTEM] ✅ System stopped")

def main():
    """Main entry point"""
    system = CleanAnomalyDetectionSystem()
    
    # Handle command line arguments
    if len(sys.argv) > 1:
        if sys.argv[1] == "--test-email":
            print("🧪 Testing email configuration...")
            system.setup_email_environment()
            return
        elif sys.argv[1] == "--send-report":
            print("📊 Sending security report now...")
            system.send_daily_security_report()
            return
        elif sys.argv[1] == "--help":
            print("📖 USAGE:")
            print("   python main_clean.py              # Start full system")
            print("   python main_clean.py --test-email # Test email config")
            print("   python main_clean.py --send-report # Send report now")
            return
    
    try:
        # Start the system
        system.start_system()
        
        # Keep running until Ctrl+C
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        system.stop_system()
    except Exception as e:
        print(f"[SYSTEM] ❌ Unexpected error: {e}")
        system.stop_system()

def start_monitoring_loop():
    """Function to start monitoring loop for use by master launcher"""
    system = CleanAnomalyDetectionSystem()
    
    # Test email first
    if not system.setup_email_environment():
        print("[ERROR] ❌ Email setup failed. Please configure properly.")
        return False
    
    # Start the monitoring system
    system.start_system()
    
    # Keep monitoring running
    try:
        while True:
            time.sleep(10)  # Check every 10 seconds
    except Exception as e:
        print(f"[MONITOR] ❌ Monitoring error: {e}")
        system.stop_system()
        return False

if __name__ == "__main__":
    main()
