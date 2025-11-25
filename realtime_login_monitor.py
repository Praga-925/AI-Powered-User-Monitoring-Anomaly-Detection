#!/usr/bin/env python3
"""
Enhanced Windows Login Failure Monitor
Real-time detection of failed login attempts with immediate email alerts
"""

import os
import sys
import time
import subprocess
import json
import smtplib
import socket
from datetime import datetime, timedelta
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Dict, List, Optional
import threading

class RealTimeLoginMonitor:
    """Real-time Windows login failure monitor with immediate alerts"""
    
    def __init__(self):
        self.config_file = "config/login_monitor_config.json"
        self.load_config()
        
        self.failed_attempts = {}  # Track by username
        self.recent_events = []    # Track recent events
        self.last_event_id = None  # Track last processed event
        
        # Monitoring settings
        self.max_attempts = 3
        self.time_window = 300  # 5 minutes
        self.check_interval = 5  # Check every 5 seconds
        
        print("[LOGIN-MONITOR] 🔍 Real-time login monitor initialized")
        print(f"[LOGIN-MONITOR] 📧 Email alerts: {'✅ Enabled' if self.config.get('email', {}).get('enable_alerts', True) else '❌ Disabled'}")
    
    def load_config(self):
        """Load configuration"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    self.config = json.load(f)
            else:
                self.config = self.create_default_config()
                self.save_config()
        except Exception as e:
            print(f"[LOGIN-MONITOR] ⚠️ Config error: {e}")
            self.config = self.create_default_config()
    
    def create_default_config(self):
        """Create default configuration"""
        return {
            "email": {
                "sender_email": "praga.jv@gmail.com",
                "sender_password": "rpdqvzkcyswqzvym",
                "recipient_email": "praga.jv@gmail.com",
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "enable_alerts": True
            },
            "monitoring": {
                "max_attempts": 3,
                "time_window_minutes": 5,
                "check_interval_seconds": 5,
                "immediate_alerts": True
            },
            "security": {
                "block_unknown_users": True,
                "capture_webcam": True,
                "log_all_attempts": True
            }
        }
    
    def save_config(self):
        """Save configuration"""
        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=4)
        except Exception as e:
            print(f"[LOGIN-MONITOR] ⚠️ Save config error: {e}")
    
    def query_recent_login_failures(self) -> List[Dict]:
        """Query Windows Event Log for recent login failures using multiple methods"""
        events = []
        
        # Method 1: PowerShell with detailed event parsing
        try:
            print("[LOGIN-MONITOR] 🔍 Querying Windows Security Event Log...")
            
            # PowerShell command to get recent logon failures
            ps_command = '''
            Get-WinEvent -FilterHashtable @{LogName='Security'; ID=4625; StartTime=(Get-Date).AddMinutes(-10)} -MaxEvents 50 -ErrorAction SilentlyContinue | 
            Select-Object TimeCreated, Id, @{Name='TargetUserName'; Expression={$_.Properties[5].Value}}, 
            @{Name='WorkstationName'; Expression={$_.Properties[13].Value}}, 
            @{Name='IpAddress'; Expression={$_.Properties[19].Value}}, 
            @{Name='LogonType'; Expression={$_.Properties[10].Value}} | 
            ConvertTo-Json
            '''
            
            result = subprocess.run([
                'powershell', '-Command', ps_command
            ], capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0 and result.stdout.strip():
                try:
                    # Handle both single object and array responses
                    data = json.loads(result.stdout)
                    if isinstance(data, dict):
                        data = [data]  # Convert single object to array
                    
                    for event in data:
                        if event and isinstance(event, dict):
                            events.append({
                                'TimeCreated': event.get('TimeCreated', ''),
                                'TargetUserName': event.get('TargetUserName', 'Unknown'),
                                'WorkstationName': event.get('WorkstationName', 'Unknown'),
                                'IpAddress': event.get('IpAddress', 'Unknown'),
                                'LogonType': event.get('LogonType', 'Unknown'),
                                'EventId': event.get('Id', 4625)
                            })
                    
                    print(f"[LOGIN-MONITOR] ✅ Found {len(events)} recent login failures")
                    
                except json.JSONDecodeError as e:
                    print(f"[LOGIN-MONITOR] ⚠️ JSON parsing error: {e}")
                    
        except subprocess.TimeoutExpired:
            print("[LOGIN-MONITOR] ⚠️ PowerShell query timed out")
        except Exception as e:
            print(f"[LOGIN-MONITOR] ⚠️ PowerShell query error: {e}")
        
        # Method 2: Alternative wevtutil command if PowerShell fails
        if not events:
            try:
                print("[LOGIN-MONITOR] 🔄 Trying alternative event log query...")
                result = subprocess.run([
                    'wevtutil', 'qe', 'Security', '/q:*[System[(EventID=4625)]]',
                    '/f:text', '/c:10', '/rd:true'
                ], capture_output=True, text=True, timeout=20)
                
                if result.returncode == 0 and result.stdout:
                    # Parse text output for basic info
                    lines = result.stdout.split('\n')
                    current_event = {}
                    
                    for line in lines:
                        line = line.strip()
                        if 'Date:' in line:
                            current_event['TimeCreated'] = line.split('Date:')[1].strip()
                        elif 'Account Name:' in line and 'TargetUserName' not in current_event:
                            current_event['TargetUserName'] = line.split('Account Name:')[1].strip()
                        elif line.startswith('Event[') and current_event:
                            events.append(current_event)
                            current_event = {}
                    
                    if current_event:
                        events.append(current_event)
                
            except Exception as e:
                print(f"[LOGIN-MONITOR] ⚠️ Alternative query error: {e}")
        
        return events
    
    def send_immediate_login_alert(self, event_details: Dict):
        """Send immediate email alert for failed login attempt"""
        try:
            if not self.config.get('email', {}).get('enable_alerts', True):
                print("[LOGIN-MONITOR] 📧 Email alerts disabled")
                return
            
            email_config = self.config['email']
            
            # Create email content
            username = event_details.get('TargetUserName', 'Unknown')
            timestamp = event_details.get('TimeCreated', datetime.now().isoformat())
            workstation = event_details.get('WorkstationName', 'Unknown')
            ip_address = event_details.get('IpAddress', 'Unknown')
            
            subject = f"🚨 IMMEDIATE LOGIN ALERT: Failed Login Attempt - {username}"
            
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; line-height: 1.6; background-color: #f8f9fa; margin: 0; padding: 20px; }}
                    .container {{ max-width: 600px; margin: 0 auto; background-color: white; border-radius: 10px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
                    .header {{ background: linear-gradient(135deg, #dc3545, #c82333); color: white; padding: 30px; text-align: center; }}
                    .content {{ padding: 30px; }}
                    .alert-box {{ background-color: #f8d7da; border: 1px solid #f5c6cb; border-radius: 5px; padding: 20px; margin: 20px 0; }}
                    .info-table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
                    .info-table th, .info-table td {{ padding: 12px; text-align: left; border-bottom: 1px solid #dee2e6; }}
                    .info-table th {{ background-color: #f8f9fa; font-weight: bold; }}
                    .warning {{ background-color: #fff3cd; border: 1px solid #ffeaa7; border-radius: 5px; padding: 15px; margin: 20px 0; }}
                    .footer {{ text-align: center; color: #6c757d; font-size: 12px; padding: 20px; background-color: #f8f9fa; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>🚨 LOGIN FAILURE DETECTED</h1>
                        <p>Immediate Security Alert - Failed Login Attempt</p>
                    </div>
                    
                    <div class="content">
                        <div class="alert-box">
                            <h3 style="color: #721c24; margin-top: 0;">⚠️ SECURITY BREACH ATTEMPT</h3>
                            <p><strong>A failed login attempt has been detected on your system.</strong></p>
                            <p>This could indicate an unauthorized access attempt or a security threat.</p>
                        </div>
                        
                        <h3>📊 Login Attempt Details:</h3>
                        <table class="info-table">
                            <tr>
                                <th>Timestamp</th>
                                <td>{timestamp}</td>
                            </tr>
                            <tr>
                                <th>Target Username</th>
                                <td><strong style="color: #dc3545;">{username}</strong></td>
                            </tr>
                            <tr>
                                <th>Workstation</th>
                                <td>{workstation}</td>
                            </tr>
                            <tr>
                                <th>IP Address</th>
                                <td>{ip_address}</td>
                            </tr>
                            <tr>
                                <th>Computer Name</th>
                                <td>{socket.gethostname()}</td>
                            </tr>
                            <tr>
                                <th>Alert Type</th>
                                <td>Real-time Login Failure Detection</td>
                            </tr>
                        </table>
                        
                        <div class="warning">
                            <h4 style="margin-top: 0; color: #856404;">🛡️ Security Recommendations:</h4>
                            <ul>
                                <li><strong>Monitor your system:</strong> Check for any suspicious activity</li>
                                <li><strong>Verify legitimate access:</strong> Ensure this wasn't a legitimate user</li>
                                <li><strong>Check physical access:</strong> Verify who has access to your device</li>
                                <li><strong>Update passwords:</strong> Consider changing passwords if suspicious</li>
                                <li><strong>Review security:</strong> Check your security settings and access controls</li>
                            </ul>
                        </div>
                        
                        <h3>🔍 What's Being Monitored:</h3>
                        <ul>
                            <li>✅ Windows Security Event Log (Event ID 4625)</li>
                            <li>✅ Failed login attempts in real-time</li>
                            <li>✅ Username and timestamp tracking</li>
                            <li>✅ IP address and workstation identification</li>
                            <li>✅ Immediate email notifications</li>
                        </ul>
                    </div>
                    
                    <div class="footer">
                        <p><strong>Enhanced Login Security Monitor</strong></p>
                        <p>This alert was generated automatically by your security monitoring system</p>
                        <p>Alert ID: LOGIN-{datetime.now().strftime('%Y%m%d-%H%M%S')}</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Create and send email
            msg = MIMEMultipart('alternative')
            msg['From'] = email_config['sender_email']
            msg['To'] = email_config['recipient_email']
            msg['Subject'] = subject
            
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            # Send email
            server = smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port'])
            server.starttls()
            server.login(email_config['sender_email'], email_config['sender_password'])
            server.send_message(msg)
            server.quit()
            
            print(f"[LOGIN-MONITOR] ✅ Immediate login alert sent for user: {username}")
            
        except Exception as e:
            print(f"[LOGIN-MONITOR] ❌ Failed to send login alert: {e}")
    
    def process_login_failure(self, event: Dict):
        """Process a single login failure event"""
        username = event.get('TargetUserName', 'Unknown').lower()
        timestamp = event.get('TimeCreated', '')
        
        # Skip system accounts
        system_accounts = ['system', 'dwm-1', 'umfd-0', 'umfd-1', 'anonymous logon', '']
        if username in system_accounts or not username or username == 'unknown':
            return
        
        current_time = datetime.now()
        
        # Initialize tracking for new users
        if username not in self.failed_attempts:
            self.failed_attempts[username] = []
        
        # Add current attempt
        self.failed_attempts[username].append(current_time)
        
        # Clean old attempts (outside time window)
        cutoff_time = current_time - timedelta(seconds=self.time_window)
        self.failed_attempts[username] = [
            attempt for attempt in self.failed_attempts[username] 
            if attempt > cutoff_time
        ]
        
        attempt_count = len(self.failed_attempts[username])
        
        print(f"[LOGIN-MONITOR] 🚨 Failed login detected!")
        print(f"[LOGIN-MONITOR] User: {username}")
        print(f"[LOGIN-MONITOR] Attempts in last {self.time_window//60} minutes: {attempt_count}")
        print(f"[LOGIN-MONITOR] Timestamp: {timestamp}")
        
        # Send immediate alert for any failed login
        self.send_immediate_login_alert(event)
        
        # Check if user should be blocked
        if attempt_count >= self.max_attempts:
            self.block_user(username)
            
        return True
    
    def block_user(self, username: str):
        """Block user after multiple failed attempts"""
        try:
            print(f"[LOGIN-MONITOR] 🚫 Blocking user '{username}' after {self.max_attempts} failed attempts")
            
            # Try to block using user security manager
            try:
                from user_security_manager import UserSecurityManager
                security_manager = UserSecurityManager()
                security_manager.record_failed_attempt(username)
            except Exception as e:
                print(f"[LOGIN-MONITOR] ⚠️ Could not use security manager: {e}")
                
            # Alternative blocking method
            try:
                result = subprocess.run([
                    'net', 'user', username, '/active:no'
                ], capture_output=True, text=True)
                
                if result.returncode == 0:
                    print(f"[LOGIN-MONITOR] ✅ User '{username}' blocked successfully")
                else:
                    print(f"[LOGIN-MONITOR] ⚠️ Could not block user: {result.stderr}")
                    
            except Exception as e:
                print(f"[LOGIN-MONITOR] ❌ Error blocking user: {e}")
                
        except Exception as e:
            print(f"[LOGIN-MONITOR] ❌ Error in block_user: {e}")
    
    def start_monitoring(self):
        """Start the real-time monitoring loop"""
        print("[LOGIN-MONITOR] 🚀 Starting real-time login failure monitoring...")
        print(f"[LOGIN-MONITOR] ⚡ Check interval: {self.check_interval} seconds")
        print(f"[LOGIN-MONITOR] 🚨 Max attempts: {self.max_attempts}")
        print(f"[LOGIN-MONITOR] ⏰ Time window: {self.time_window//60} minutes")
        
        last_check_time = datetime.now() - timedelta(minutes=1)
        
        while True:
            try:
                # Query recent events
                events = self.query_recent_login_failures()
                
                if events:
                    print(f"[LOGIN-MONITOR] 📊 Processing {len(events)} recent events...")
                    
                    for event in events:
                        # Check if this is a new event
                        event_time_str = event.get('TimeCreated', '')
                        
                        try:
                            # Try different timestamp formats
                            for fmt in ['%Y-%m-%dT%H:%M:%S.%fZ', '%Y-%m-%d %H:%M:%S', '%m/%d/%Y %I:%M:%S %p']:
                                try:
                                    event_time = datetime.strptime(event_time_str.split('.')[0] if '.' in event_time_str else event_time_str, fmt)
                                    break
                                except ValueError:
                                    continue
                            else:
                                event_time = datetime.now()  # Fallback
                                
                            # Only process events newer than our last check
                            if event_time > last_check_time:
                                self.process_login_failure(event)
                                
                        except Exception as e:
                            print(f"[LOGIN-MONITOR] ⚠️ Error processing event: {e}")
                            # Process anyway with current time
                            self.process_login_failure(event)
                
                last_check_time = datetime.now()
                time.sleep(self.check_interval)
                
            except KeyboardInterrupt:
                print("[LOGIN-MONITOR] 🛑 Monitoring stopped by user")
                break
            except Exception as e:
                print(f"[LOGIN-MONITOR] ❌ Monitoring error: {e}")
                time.sleep(self.check_interval)

def test_login_monitor():
    """Test the login monitor"""
    print("🧪 TESTING REAL-TIME LOGIN MONITOR")
    print("=" * 50)
    
    monitor = RealTimeLoginMonitor()
    
    # Test configuration
    print("📋 Configuration:")
    print(f"  Email alerts: {'✅ Enabled' if monitor.config.get('email', {}).get('enable_alerts') else '❌ Disabled'}")
    print(f"  Max attempts: {monitor.max_attempts}")
    print(f"  Time window: {monitor.time_window//60} minutes")
    print(f"  Check interval: {monitor.check_interval} seconds")
    
    # Test event log query
    print("\n🔍 Testing event log query...")
    events = monitor.query_recent_login_failures()
    print(f"Found {len(events)} recent login failure events")
    
    if events:
        print("\nRecent events:")
        for i, event in enumerate(events[:3], 1):
            print(f"  {i}. User: {event.get('TargetUserName', 'Unknown')}")
            print(f"     Time: {event.get('TimeCreated', 'Unknown')}")
            print(f"     Workstation: {event.get('WorkstationName', 'Unknown')}")
    
    print("\n✅ Login monitor test complete!")
    print("\n💡 To start monitoring, run:")
    print("   monitor.start_monitoring()")
    
    return monitor

def main():
    """Main function"""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == '--test':
        test_login_monitor()
    else:
        monitor = RealTimeLoginMonitor()
        monitor.start_monitoring()

if __name__ == "__main__":
    main()
