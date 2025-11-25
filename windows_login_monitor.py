#!/usr/bin/env python3
"""
Windows Failed Login Monitor (Event ID 4625)
Automatically triggered by Windows Task Scheduler on security events
Captures webcam images, sends email alerts, and stores data in MongoDB
"""

import cv2
import os
import sys
import json
import smtplib
import subprocess
import time
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import requests
import socket
import getpass
import platform
import psutil

# Windows-specific imports with graceful fallback
try:
    import win32evtlog
    import win32api
    import win32con
    WIN32_AVAILABLE = True
except ImportError:
    print("⚠️ Warning: Windows-specific libraries not available. Some features may be limited.")
    WIN32_AVAILABLE = False

try:
    from pymongo import MongoClient
    MONGODB_AVAILABLE = True
except ImportError:
    print("⚠️ Warning: pymongo not available. MongoDB storage disabled.")
    MONGODB_AVAILABLE = False

try:
    import wmi
    WMI_AVAILABLE = True
except ImportError:
    print("⚠️ Warning: WMI library not available. System info collection limited.")
    WMI_AVAILABLE = False

class WindowsSecurityMonitor:
    def __init__(self):
        self.config_file = "config/security_config.json"
        self.images_dir = "security_captures"
        self.load_config()
        self.setup_directories()
        self.init_mongodb()
        
    def load_config(self):
        """Load configuration from JSON file"""
        try:
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
        except FileNotFoundError:
            print("❌ Configuration file not found. Creating default config...")
            self.create_default_config()
            
    def create_default_config(self):
        """Create default configuration file"""
        os.makedirs("config", exist_ok=True)
        
        default_config = {
            "email": {
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "sender_email": "your_email@gmail.com",
                "sender_password": "your_app_password",
                "recipient_email": "security@company.com",
                "enable_email_alerts": True
            },
            "mongodb": {
                "connection_string": "mongodb://localhost:27017/",
                "database_name": "security_monitoring",
                "collection_name": "failed_logins",
                "enable_mongodb": True
            },
            "webcam": {
                "camera_index": 0,
                "capture_enabled": True,
                "image_quality": 90,
                "max_retries": 3
            },
            "security_actions": {
                "lock_workstation": False,
                "disable_user_account": False,
                "shutdown_system": False,
                "log_to_event_viewer": True
            },
            "location": {
                "enable_gps": True,
                "api_key": "your_location_api_key"
            }
        }
        
        with open(self.config_file, 'w') as f:
            json.dump(default_config, f, indent=4)
        
        self.config = default_config
        print(f"✅ Default configuration created at: {self.config_file}")
        print("🔧 Please update the configuration with your email and MongoDB settings.")
        
    def setup_directories(self):
        """Create necessary directories"""
        os.makedirs(self.images_dir, exist_ok=True)
        os.makedirs("logs", exist_ok=True)
        
    def init_mongodb(self):
        """Initialize MongoDB connection"""
        if not MONGODB_AVAILABLE or not self.config['mongodb']['enable_mongodb']:
            self.mongo_client = None
            return
            
        try:
            from pymongo import MongoClient
            self.mongo_client = MongoClient(self.config['mongodb']['connection_string'])
            self.db = self.mongo_client[self.config['mongodb']['database_name']]
            self.collection = self.db[self.config['mongodb']['collection_name']]
            
            # Test connection
            self.mongo_client.server_info()
            print("✅ MongoDB connection established")
            
        except Exception as e:
            print(f"❌ MongoDB connection failed: {e}")
            self.mongo_client = None
            
    def capture_webcam_image(self):
        """Silently capture image from webcam"""
        if not self.config['webcam']['capture_enabled']:
            return None
            
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        image_path = os.path.join(self.images_dir, f"security_capture_{timestamp}.jpg")
        
        for attempt in range(self.config['webcam']['max_retries']):
            try:
                # Initialize camera
                cap = cv2.VideoCapture(self.config['webcam']['camera_index'])
                
                if not cap.isOpened():
                    raise Exception("Could not open webcam")
                
                # Disable camera LED if possible (hardware dependent)
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                
                # Warm up camera
                for _ in range(5):
                    ret, frame = cap.read()
                    time.sleep(0.1)
                
                # Capture final image
                ret, frame = cap.read()
                
                if ret:
                    # Save image with high quality
                    quality = self.config['webcam']['image_quality']
                    cv2.imwrite(image_path, frame, [cv2.IMWRITE_JPEG_QUALITY, quality])
                    cap.release()
                    
                    print(f"📸 Security image captured: {image_path}")
                    return image_path
                else:
                    raise Exception("Failed to capture frame")
                    
            except Exception as e:
                print(f"❌ Webcam capture attempt {attempt + 1} failed: {e}")
                if attempt < self.config['webcam']['max_retries'] - 1:
                    time.sleep(1)
                    
        return None
        
    def get_location_data(self):
        """Get current location information"""
        if not self.config['location']['enable_gps']:
            return None
            
        try:
            # Get public IP location
            response = requests.get('https://ipapi.co/json/', timeout=5)
            location_data = response.json()
            
            return {
                'ip': location_data.get('ip', 'Unknown'),
                'city': location_data.get('city', 'Unknown'),
                'region': location_data.get('region', 'Unknown'),
                'country': location_data.get('country_name', 'Unknown'),
                'latitude': location_data.get('latitude', 0),
                'longitude': location_data.get('longitude', 0),
                'timezone': location_data.get('timezone', 'Unknown')
            }
        except Exception as e:
            print(f"❌ Location lookup failed: {e}")
            return None
            
    def get_system_info(self):
        """Collect comprehensive system information"""
        try:
            system_info = {
                'hostname': socket.gethostname(),
                'username': getpass.getuser(),
                'os': platform.system(),
                'os_version': platform.version(),
                'platform': platform.platform(),
                'processor': platform.processor(),
                'architecture': platform.architecture()[0],
                'boot_time': datetime.fromtimestamp(psutil.boot_time()).isoformat(),
                'current_time': datetime.now().isoformat()
            }
            
            # Get network interfaces
            network_info = []
            for interface, addrs in psutil.net_if_addrs().items():
                for addr in addrs:
                    if addr.family == socket.AF_INET:
                        network_info.append({
                            'interface': interface,
                            'ip': addr.address,
                            'netmask': addr.netmask
                        })
            
            system_info['network_interfaces'] = network_info
            
            # Get active sessions (if WMI available)
            if WMI_AVAILABLE:
                try:
                    import wmi
                    c = wmi.WMI()
                    sessions = []
                    for session in c.Win32_LogonSession():
                        if session.LogonType in [2, 10, 11]:  # Interactive, RemoteInteractive, CachedInteractive
                            sessions.append({
                                'logon_id': session.LogonId,
                                'logon_type': session.LogonType,
                                'start_time': session.StartTime
                            })
                    system_info['active_sessions'] = sessions
                except:
                    system_info['active_sessions'] = []
            else:
                system_info['active_sessions'] = []
                
            return system_info
            
        except Exception as e:
            print(f"❌ System info collection failed: {e}")
            return {'hostname': socket.gethostname(), 'error': str(e)}
            
    def parse_event_log_entry(self):
        """Parse the latest Event ID 4625 from Security log"""
        if not WIN32_AVAILABLE:
            print("⚠️ Windows Event Log access not available - creating simulated event")
            # Return simulated event data for testing
            return {
                'event_id': 4625,
                'time_generated': datetime.now().isoformat(),
                'computer_name': socket.gethostname(),
                'source_name': 'Microsoft-Windows-Security-Auditing',
                'event_type': 1,
                'target_username': 'test_user',
                'target_domain': 'WORKGROUP',
                'failure_reason': 'Unknown user name or bad password',
                'logon_type': '3',
                'source_workstation': 'TEST-PC',
                'source_ip': '192.168.1.100',
                'raw_data': ['Simulated failed login event']
            }
            
        try:
            import win32evtlog
            hand = win32evtlog.OpenEventLog(None, "Security")
            
            # Read the most recent events
            events = win32evtlog.ReadEventLog(
                hand,
                win32evtlog.EVENTLOG_BACKWARDS_READ | win32evtlog.EVENTLOG_SEQUENTIAL_READ,
                0
            )
            
            for event in events:
                if event.EventID == 4625:  # Failed logon
                    event_data = {
                        'event_id': event.EventID,
                        'time_generated': event.TimeGenerated.isoformat(),
                        'computer_name': event.ComputerName,
                        'source_name': event.SourceName,
                        'event_type': event.EventType,
                        'raw_data': event.StringInserts if event.StringInserts else []
                    }
                    
                    # Parse specific fields from StringInserts
                    if event.StringInserts and len(event.StringInserts) > 5:
                        event_data.update({
                            'target_username': event.StringInserts[5] if len(event.StringInserts) > 5 else 'Unknown',
                            'target_domain': event.StringInserts[6] if len(event.StringInserts) > 6 else 'Unknown',
                            'failure_reason': event.StringInserts[8] if len(event.StringInserts) > 8 else 'Unknown',
                            'logon_type': event.StringInserts[10] if len(event.StringInserts) > 10 else 'Unknown',
                            'source_workstation': event.StringInserts[11] if len(event.StringInserts) > 11 else 'Unknown',
                            'source_ip': event.StringInserts[19] if len(event.StringInserts) > 19 else 'Unknown'
                        })
                    
                    win32evtlog.CloseEventLog(hand)
                    return event_data
                    
            win32evtlog.CloseEventLog(hand)
            return None
            
        except Exception as e:
            print(f"❌ Event log parsing failed: {e}")
            return None
            
    def create_security_report(self, event_data, image_path, location_data, system_info):
        """Create comprehensive security incident report"""
        timestamp = datetime.now()
        
        report = {
            'incident_id': f"SEC_{timestamp.strftime('%Y%m%d_%H%M%S')}",
            'timestamp': timestamp.isoformat(),
            'event_details': event_data,
            'system_info': system_info,
            'location_data': location_data,
            'captured_image': {
                'path': image_path,
                'captured_at': timestamp.isoformat(),
                'file_size': os.path.getsize(image_path) if image_path and os.path.exists(image_path) else 0
            },
            'severity': 'HIGH',
            'status': 'ACTIVE',
            'response_actions': []
        }
        
        return report
        
    def send_email_alert(self, report, image_path):
        """Send email alert with captured image"""
        if not self.config['email']['enable_email_alerts']:
            return False
            
        try:
            msg = MIMEMultipart()
            msg['From'] = self.config['email']['sender_email']
            msg['To'] = self.config['email']['recipient_email']
            msg['Subject'] = f"⚠️ SECURITY ALERT: Unauthorized Login Attempt - {report['incident_id']}"
            
            # Create HTML email body
            html_body = f"""
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 20px; }}
                    .alert {{ background-color: #f8d7da; border: 1px solid #f5c6cb; color: #721c24; padding: 15px; border-radius: 5px; }}
                    .info {{ background-color: #d4edda; border: 1px solid #c3e6cb; color: #155724; padding: 10px; border-radius: 5px; margin: 10px 0; }}
                    .details {{ background-color: #f8f9fa; border: 1px solid #dee2e6; padding: 15px; border-radius: 5px; margin: 10px 0; }}
                    table {{ border-collapse: collapse; width: 100%; }}
                    th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                    th {{ background-color: #f2f2f2; }}
                    .timestamp {{ color: #666; font-size: 12px; }}
                </style>
            </head>
            <body>
                <div class="alert">
                    <h2>🚨 UNAUTHORIZED LOGIN ATTEMPT DETECTED</h2>
                    <p><strong>Incident ID:</strong> {report['incident_id']}</p>
                    <p><strong>Timestamp:</strong> {report['timestamp']}</p>
                    <p><strong>Severity:</strong> HIGH PRIORITY</p>
                </div>
                
                <div class="details">
                    <h3>📋 Event Details</h3>
                    <table>
                        <tr><th>Property</th><th>Value</th></tr>
                        <tr><td>Target Username</td><td>{report['event_details'].get('target_username', 'Unknown')}</td></tr>
                        <tr><td>Target Domain</td><td>{report['event_details'].get('target_domain', 'Unknown')}</td></tr>
                        <tr><td>Source IP</td><td>{report['event_details'].get('source_ip', 'Unknown')}</td></tr>
                        <tr><td>Source Workstation</td><td>{report['event_details'].get('source_workstation', 'Unknown')}</td></tr>
                        <tr><td>Failure Reason</td><td>{report['event_details'].get('failure_reason', 'Unknown')}</td></tr>
                        <tr><td>Logon Type</td><td>{report['event_details'].get('logon_type', 'Unknown')}</td></tr>
                    </table>
                </div>
                
                <div class="details">
                    <h3>💻 System Information</h3>
                    <table>
                        <tr><th>Property</th><th>Value</th></tr>
                        <tr><td>Hostname</td><td>{report['system_info'].get('hostname', 'Unknown')}</td></tr>
                        <tr><td>Current User</td><td>{report['system_info'].get('username', 'Unknown')}</td></tr>
                        <tr><td>Operating System</td><td>{report['system_info'].get('platform', 'Unknown')}</td></tr>
                        <tr><td>Boot Time</td><td>{report['system_info'].get('boot_time', 'Unknown')}</td></tr>
                    </table>
                </div>
                
                {f'''
                <div class="details">
                    <h3>📍 Location Information</h3>
                    <table>
                        <tr><th>Property</th><th>Value</th></tr>
                        <tr><td>IP Address</td><td>{report['location_data']['ip']}</td></tr>
                        <tr><td>City</td><td>{report['location_data']['city']}</td></tr>
                        <tr><td>Region</td><td>{report['location_data']['region']}</td></tr>
                        <tr><td>Country</td><td>{report['location_data']['country']}</td></tr>
                        <tr><td>Coordinates</td><td>{report['location_data']['latitude']}, {report['location_data']['longitude']}</td></tr>
                    </table>
                </div>
                ''' if report['location_data'] else ''}
                
                <div class="info">
                    <h3>📸 Security Capture</h3>
                    <p>A webcam image has been captured at the time of this incident and is attached to this email.</p>
                    <p><strong>Image captured at:</strong> {report['captured_image']['captured_at']}</p>
                </div>
                
                <div class="info">
                    <h3>🔧 Recommended Actions</h3>
                    <ul>
                        <li>Review the captured image for suspicious activity</li>
                        <li>Check if this is a legitimate user with password issues</li>
                        <li>Consider temporarily disabling the target account if multiple attempts</li>
                        <li>Review system logs for additional suspicious activity</li>
                        <li>Update security policies if necessary</li>
                    </ul>
                </div>
                
                <p class="timestamp">This alert was automatically generated by Windows Security Monitor v2.0</p>
                <p class="timestamp">Dashboard: <a href="http://localhost:5000/dashboard">Security Dashboard</a></p>
            </body>
            </html>
            """
            
            msg.attach(MIMEText(html_body, 'html'))
            
            # Attach image if available
            if image_path and os.path.exists(image_path):
                with open(image_path, "rb") as attachment:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(attachment.read())
                    
                encoders.encode_base64(part)
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename= security_capture_{datetime.now().strftime("%Y%m%d_%H%M%S")}.jpg'
                )
                msg.attach(part)
            
            # Send email
            server = smtplib.SMTP(self.config['email']['smtp_server'], self.config['email']['smtp_port'])
            server.starttls()
            server.login(self.config['email']['sender_email'], self.config['email']['sender_password'])
            text = msg.as_string()
            server.sendmail(self.config['email']['sender_email'], self.config['email']['recipient_email'], text)
            server.quit()
            
            print("✅ Email alert sent successfully")
            return True
            
        except Exception as e:
            print(f"❌ Email sending failed: {e}")
            return False
            
    def store_in_mongodb(self, report):
        """Store security incident in MongoDB"""
        if not self.mongo_client:
            return False
            
        try:
            result = self.collection.insert_one(report)
            print(f"✅ Report stored in MongoDB with ID: {result.inserted_id}")
            return True
        except Exception as e:
            print(f"❌ MongoDB storage failed: {e}")
            return False
            
    def execute_security_actions(self, report):
        """Execute configured security response actions"""
        actions_taken = []
        
        try:
            # Lock workstation
            if self.config['security_actions']['lock_workstation']:
                try:
                    subprocess.run(['rundll32.exe', 'user32.dll,LockWorkStation'], check=True)
                    actions_taken.append("Workstation locked")
                    print("🔒 Workstation locked")
                except Exception as e:
                    print(f"❌ Failed to lock workstation: {e}")
            
            # Log to Event Viewer
            if self.config['security_actions']['log_to_event_viewer']:
                try:
                    event_message = f"Security Monitor Alert: {report['incident_id']} - Unauthorized login attempt detected"
                    subprocess.run([
                        'eventcreate', '/T', 'WARNING', '/ID', '1001', 
                        '/SO', 'SecurityMonitor', '/D', event_message
                    ], check=True)
                    actions_taken.append("Event logged to Windows Event Viewer")
                    print("📝 Event logged to Windows Event Viewer")
                except Exception as e:
                    print(f"❌ Failed to log event: {e}")
            
            # Disable user account (DANGEROUS - use with caution)
            if self.config['security_actions']['disable_user_account']:
                target_user = report['event_details'].get('target_username', '')
                if target_user and target_user != 'Unknown':
                    try:
                        subprocess.run([
                            'net', 'user', target_user, '/active:no'
                        ], check=True)
                        actions_taken.append(f"User account '{target_user}' disabled")
                        print(f"⛔ User account '{target_user}' disabled")
                    except Exception as e:
                        print(f"❌ Failed to disable user account: {e}")
            
            # Shutdown system (EXTREME - use with caution)
            if self.config['security_actions']['shutdown_system']:
                try:
                    subprocess.run([
                        'shutdown', '/s', '/t', '60', '/c', 
                        f"Security Alert: {report['incident_id']} - System will shutdown in 60 seconds"
                    ], check=True)
                    actions_taken.append("System shutdown initiated (60 seconds)")
                    print("🔴 System shutdown initiated")
                except Exception as e:
                    print(f"❌ Failed to initiate shutdown: {e}")
                    
        except Exception as e:
            print(f"❌ Security actions execution failed: {e}")
            
        report['response_actions'] = actions_taken
        return actions_taken
        
    def process_security_incident(self):
        """Main method to process a security incident"""
        print("🚨 Processing security incident...")
        print(f"⏰ Timestamp: {datetime.now()}")
        
        # Parse event log
        event_data = self.parse_event_log_entry()
        if not event_data:
            print("❌ No Event ID 4625 found in recent logs")
            return False
        
        print(f"📋 Event data collected: {event_data.get('target_username', 'Unknown user')}")
        
        # Capture webcam image
        image_path = self.capture_webcam_image()
        
        # Get location data
        location_data = self.get_location_data()
        
        # Get system information
        system_info = self.get_system_info()
        
        # Create comprehensive report
        report = self.create_security_report(event_data, image_path, location_data, system_info)
        
        # Execute security actions
        self.execute_security_actions(report)
        
        # Send email alert
        email_sent = self.send_email_alert(report, image_path)
        
        # Store in MongoDB
        mongo_stored = self.store_in_mongodb(report)
        
        # Save local backup
        try:
            backup_file = f"logs/security_report_{report['incident_id']}.json"
            with open(backup_file, 'w') as f:
                json.dump(report, f, indent=4, default=str)
            print(f"💾 Report backed up locally: {backup_file}")
        except Exception as e:
            print(f"❌ Local backup failed: {e}")
        
        print("✅ Security incident processing completed")
        print(f"📧 Email sent: {email_sent}")
        print(f"🗄️ MongoDB stored: {mongo_stored}")
        print(f"🔧 Response actions: {len(report['response_actions'])}")
        
        return True

def main():
    """Main execution function"""
    print("🛡️ Windows Security Monitor - Event ID 4625 Handler")
    print("=" * 60)
    
    try:
        monitor = WindowsSecurityMonitor()
        monitor.process_security_incident()
    except Exception as e:
        print(f"❌ Critical error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
