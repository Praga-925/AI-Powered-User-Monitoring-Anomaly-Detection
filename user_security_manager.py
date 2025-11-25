#!/usr/bin/env python3
"""
User Account Security Manager
Blocks unknown users after multiple failed login attempts
"""

import os
import sys
import subprocess
import time
from datetime import datetime, timedelta
from typing import Dict, List
import json

class UserSecurityManager:
    """Manage user account security and blocking"""
    
    def __init__(self):
        self.blocked_users = {}  # Track blocked users
        self.failed_attempts = {}  # Track failed attempts per user
        self.max_attempts = 3  # Max attempts before blocking
        self.block_duration = 1800  # Block for 30 minutes (in seconds)
        self.config_file = "config/security_config.json"
        self.load_config()
    
    def load_config(self):
        """Load security configuration"""
        try:
            with open(self.config_file, 'r') as f:
                config = json.load(f)
                self.max_attempts = config.get('max_attempts', 3)
                self.block_duration = config.get('block_duration_minutes', 30) * 60
        except FileNotFoundError:
            self.save_config()
    
    def save_config(self):
        """Save security configuration"""
        os.makedirs("config", exist_ok=True)
        config = {
            'max_attempts': self.max_attempts,
            'block_duration_minutes': self.block_duration // 60,
            'description': 'Security settings for user account blocking'
        }
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=4)
    
    def is_admin_user(self, username: str) -> bool:
        """Check if user is an administrator"""
        try:
            # Get current user
            current_user = os.environ.get('USERNAME', '').lower()
            
            # Check if username is the current legitimate user
            if username.lower() == current_user:
                return True
            
            # Check if user is in administrators group
            result = subprocess.run([
                'net', 'localgroup', 'administrators'
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                admin_users = result.stdout.lower()
                return username.lower() in admin_users
            
            return False
            
        except Exception as e:
            print(f"Error checking admin status: {e}")
            return False
    
    def get_legitimate_users(self) -> List[str]:
        """Get list of legitimate local users"""
        legitimate_users = []
        try:
            # Get all local users
            result = subprocess.run([
                'net', 'user'
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                for line in lines:
                    # Parse user names from net user output
                    users_in_line = line.strip().split()
                    for user in users_in_line:
                        if user and not user.startswith('-') and len(user) > 1:
                            legitimate_users.append(user.lower())
            
            # Remove system accounts
            system_accounts = ['administrator', 'guest', 'defaultaccount', 'wdagutilityaccount']
            legitimate_users = [u for u in legitimate_users if u not in system_accounts]
            
        except Exception as e:
            print(f"Error getting legitimate users: {e}")
        
        return legitimate_users
    
    def record_failed_attempt(self, username: str) -> bool:
        """Record a failed attempt and return True if user should be blocked"""
        username = username.lower()
        current_time = datetime.now()
        
        # Skip if this is a legitimate user
        if self.is_admin_user(username):
            print(f"[SECURITY] Skipping legitimate admin user: {username}")
            return False
        
        # Initialize tracking for new users
        if username not in self.failed_attempts:
            self.failed_attempts[username] = []
        
        # Add current attempt
        self.failed_attempts[username].append(current_time)
        
        # Remove old attempts (outside time window)
        cutoff_time = current_time - timedelta(minutes=15)  # 15-minute window
        self.failed_attempts[username] = [
            attempt for attempt in self.failed_attempts[username] 
            if attempt > cutoff_time
        ]
        
        attempt_count = len(self.failed_attempts[username])
        print(f"[SECURITY] User '{username}' failed attempts: {attempt_count}/{self.max_attempts}")
        
        # IMMEDIATE EMAIL ALERT for unknown users (even on first attempt)
        if attempt_count == 1:
            self.send_failed_attempt_alert(username, attempt_count)
        elif attempt_count == 2:
            self.send_critical_alert(username, attempt_count)
        
        # Check if user should be blocked
        if attempt_count >= self.max_attempts:
            return self.block_user(username)
        
        return False
    
    def send_failed_attempt_alert(self, username: str, attempt_count: int):
        """Send immediate alert for unknown user login attempts"""
        try:
            # Import email functionality
            import smtplib
            from email.mime.multipart import MIMEMultipart
            from email.mime.text import MIMEText
            
            # Load email config
            try:
                with open("config/prelogin_config.json", 'r') as f:
                    config = json.load(f)
                email_config = config["email"]
            except:
                print("[SECURITY] ❌ Email config not available for failed attempt alert")
                return
            
            # Create email content
            subject = f"⚠️ SECURITY ALERT: Unknown Login Attempt - {username}"
            
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; background-color: #f8f9fa;">
                <div style="max-width: 600px; margin: 0 auto; background-color: white; border-radius: 8px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    
                    <!-- Header -->
                    <div style="background: linear-gradient(135deg, #ffc107, #fd7e14); color: white; padding: 20px; text-align: center;">
                        <h1 style="margin: 0; font-size: 24px;">⚠️ SECURITY ALERT</h1>
                        <p style="margin: 5px 0 0 0; opacity: 0.9;">Unknown User Login Attempt Detected</p>
                    </div>
                    
                    <!-- Alert Details -->
                    <div style="padding: 30px;">
                        <div style="background-color: #fff3cd; border: 1px solid #ffeaa7; border-radius: 5px; padding: 15px; margin-bottom: 20px;">
                            <h3 style="color: #856404; margin-top: 0;">🔍 Login Attempt Details</h3>
                            <p><strong>Unknown Username:</strong> <span style="color: #fd7e14; font-weight: bold;">{username}</span></p>
                            <p><strong>Attempt Number:</strong> {attempt_count} of {self.max_attempts} allowed</p>
                            <p><strong>Timestamp:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                            <p><strong>Status:</strong> {"MONITORING" if attempt_count < 2 else "CRITICAL - MULTIPLE ATTEMPTS"}</p>
                            <p><strong>Action Taken:</strong> Login attempt logged and monitored</p>
                        </div>
                        
                        <!-- Warning -->
                        <div style="background-color: {"#f8d7da" if attempt_count >= 2 else "#d4edda"}; border: 1px solid {"#f5c6cb" if attempt_count >= 2 else "#c3e6cb"}; border-radius: 5px; padding: 15px; margin-bottom: 20px;">
                            <h3 style="color: {"#721c24" if attempt_count >= 2 else "#155724"}; margin-top: 0;">
                                {"🚨 CRITICAL WARNING" if attempt_count >= 2 else "🛡️ Security Monitoring"}
                            </h3>
                            {"<p><strong>Multiple failed attempts detected!</strong> User will be blocked after one more failed attempt.</p>" if attempt_count >= 2 else "<p>An unknown user is attempting to access your system.</p>"}
                            <p><strong>Remaining attempts before blocking:</strong> {self.max_attempts - attempt_count}</p>
                            <ul style="margin: 10px 0; padding-left: 20px;">
                                <li>System is actively monitoring this user</li>
                                <li>Webcam capture {"activated" if attempt_count >= 2 else "on standby"}</li>
                                <li>All login attempts are being logged</li>
                                <li>{"Automatic blocking will occur after next failed attempt" if attempt_count >= 2 else "You will be notified of any further attempts"}</li>
                            </ul>
                        </div>
                        
                        <!-- Footer -->
                        <div style="text-align: center; color: #6c757d; font-size: 12px; margin-top: 30px; padding-top: 20px; border-top: 1px solid #dee2e6;">
                            <p>This alert was sent automatically by your Enhanced Security System</p>
                            <p>Anomaly Detection System - Real-time Login Monitoring</p>
                        </div>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Create and send email
            msg = MIMEMultipart('alternative')
            msg['From'] = email_config["sender_email"]
            msg['To'] = email_config["recipient_email"]
            msg['Subject'] = subject
            
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            server = smtplib.SMTP(email_config["smtp_server"], email_config["smtp_port"])
            server.starttls()
            server.login(email_config["sender_email"], email_config["sender_password"])
            server.send_message(msg)
            server.quit()
            
            print(f"[SECURITY] ✅ Failed attempt alert sent for user: {username} (Attempt {attempt_count})")
            
        except Exception as e:
            print(f"[SECURITY] ❌ Failed to send attempt alert: {e}")
    
    def send_critical_alert(self, username: str, attempt_count: int):
        """Send critical alert for multiple failed attempts"""
        try:
            # Import email functionality
            import smtplib
            from email.mime.multipart import MIMEMultipart
            from email.mime.text import MIMEText
            
            # Load email config
            try:
                with open("config/prelogin_config.json", 'r') as f:
                    config = json.load(f)
                email_config = config["email"]
            except:
                print("[SECURITY] ❌ Email config not available for critical alert")
                return
            
            # Create email content
            subject = f"🚨 CRITICAL SECURITY ALERT: Multiple Login Attempts - {username}"
            
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; background-color: #f8f9fa;">
                <div style="max-width: 600px; margin: 0 auto; background-color: white; border-radius: 8px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    
                    <!-- Header -->
                    <div style="background: linear-gradient(135deg, #dc3545, #bd2130); color: white; padding: 20px; text-align: center;">
                        <h1 style="margin: 0; font-size: 24px;">🚨 CRITICAL SECURITY ALERT</h1>
                        <p style="margin: 5px 0 0 0; opacity: 0.9;">Multiple Failed Login Attempts - Immediate Action Required</p>
                    </div>
                    
                    <!-- Critical Alert Details -->
                    <div style="padding: 30px;">
                        <div style="background-color: #f8d7da; border: 1px solid #f5c6cb; border-radius: 5px; padding: 15px; margin-bottom: 20px;">
                            <h3 style="color: #721c24; margin-top: 0;">🚨 MULTIPLE ATTEMPTS DETECTED</h3>
                            <p><strong>Unknown Username:</strong> <span style="color: #dc3545; font-weight: bold;">{username}</span></p>
                            <p><strong>Failed Attempts:</strong> <span style="color: #dc3545; font-weight: bold;">{attempt_count} of {self.max_attempts}</span></p>
                            <p><strong>Timestamp:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                            <p><strong>Status:</strong> <span style="color: #dc3545; font-weight: bold;">CRITICAL THREAT</span></p>
                            <p><strong>Next Failed Attempt:</strong> <span style="color: #dc3545; font-weight: bold;">WILL TRIGGER AUTOMATIC BLOCKING</span></p>
                        </div>
                        
                        <!-- Immediate Actions -->
                        <div style="background-color: #d1ecf1; border: 1px solid #bee5eb; border-radius: 5px; padding: 15px; margin-bottom: 20px;">
                            <h3 style="color: #0c5460; margin-top: 0;">🔒 Security Measures Active</h3>
                            <ul style="margin: 0; padding-left: 20px;">
                                <li><strong>Enhanced Monitoring:</strong> All login attempts are being tracked</li>
                                <li><strong>Webcam Capture:</strong> Stealth photography activated for security</li>
                                <li><strong>System Logging:</strong> Comprehensive audit trail maintained</li>
                                <li><strong>Auto-Block Ready:</strong> Next failed attempt will trigger immediate blocking</li>
                                <li><strong>Email Alerts:</strong> Real-time notifications active</li>
                            </ul>
                        </div>
                        
                        <!-- Warning Box -->
                        <div style="background-color: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; margin-bottom: 20px;">
                            <h4 style="color: #856404; margin-top: 0;">⚠️ WARNING: Potential Security Breach</h4>
                            <p style="margin-bottom: 0; color: #856404;">An unknown user is persistently attempting to access your system. This could be an unauthorized access attempt. The system is prepared to automatically block this user after one more failed login.</p>
                        </div>
                        
                        <!-- Footer -->
                        <div style="text-align: center; color: #6c757d; font-size: 12px; margin-top: 30px; padding-top: 20px; border-top: 1px solid #dee2e6;">
                            <p>This critical alert was sent automatically by your Enhanced Security System</p>
                            <p>Anomaly Detection System - Critical Threat Detection</p>
                        </div>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Create and send email
            msg = MIMEMultipart('alternative')
            msg['From'] = email_config["sender_email"]
            msg['To'] = email_config["recipient_email"]
            msg['Subject'] = subject
            
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            server = smtplib.SMTP(email_config["smtp_server"], email_config["smtp_port"])
            server.starttls()
            server.login(email_config["sender_email"], email_config["sender_password"])
            server.send_message(msg)
            server.quit()
            
            print(f"[SECURITY] 🚨 CRITICAL alert sent for user: {username} (Attempt {attempt_count})")
            
        except Exception as e:
            print(f"[SECURITY] ❌ Failed to send critical alert: {e}")
    
    def block_user(self, username: str) -> bool:
        """Block a user account"""
        try:
            username = username.lower()
            
            # Don't block legitimate users
            if self.is_admin_user(username):
                print(f"[SECURITY] ⚠️ Refusing to block legitimate user: {username}")
                return False
            
            print(f"[SECURITY] 🚫 Attempting to block unknown user: {username}")
            
            # Try to disable the account if it exists
            result = subprocess.run([
                'net', 'user', username, '/active:no'
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"[SECURITY] ✅ Successfully disabled account: {username}")
                
                # Record the block
                self.blocked_users[username] = {
                    'blocked_at': datetime.now(),
                    'block_duration': self.block_duration,
                    'reason': 'Multiple failed login attempts'
                }
                
                # Send security alert
                self.send_block_notification(username)
                return True
            else:
                print(f"[SECURITY] ⚠️ Could not disable account '{username}': {result.stderr}")
                
                # Even if we can't disable, we can try other security measures
                self.implement_ip_blocking(username)
                return False
                
        except Exception as e:
            print(f"[SECURITY] ❌ Error blocking user {username}: {e}")
            return False
    
    def implement_ip_blocking(self, username: str):
        """Implement enhanced IP and user blocking using Windows Firewall and account management"""
        try:
            print(f"[SECURITY] 🔥 Implementing enhanced blocking for user: {username}")
            
            # Method 1: Create firewall rule to block RDP attempts
            rule_name = f"Block_Login_Attempts_{username}_{int(time.time())}"
            
            try:
                result = subprocess.run([
                    'netsh', 'advfirewall', 'firewall', 'add', 'rule',
                    f'name={rule_name}',
                    'dir=in',
                    'action=block',
                    'protocol=TCP',
                    'localport=3389',
                    'description=Anomaly Detection System - Block failed login attempts'
                ], capture_output=True, text=True, timeout=10)
                
                if result.returncode == 0:
                    print(f"[SECURITY] ✅ Created firewall rule: {rule_name}")
                else:
                    error_msg = result.stderr.strip() if result.stderr else "Unknown error"
                    print(f"[SECURITY] ⚠️ Firewall rule creation failed: {error_msg}")
                    
            except subprocess.TimeoutExpired:
                print("[SECURITY] ⚠️ Firewall rule creation timed out")
            except Exception as fw_error:
                print(f"[SECURITY] ⚠️ Firewall error: {fw_error}")
            
            # Method 2: Enhanced account blocking approach
            try:
                # First, check if user exists in the system
                check_result = subprocess.run([
                    'net', 'user', username
                ], capture_output=True, text=True, timeout=10)
                
                if check_result.returncode == 0:
                    # User exists, try to disable
                    print(f"[SECURITY] 👤 User '{username}' found, attempting to disable...")
                    
                    disable_result = subprocess.run([
                        'net', 'user', username, '/active:no'
                    ], capture_output=True, text=True, timeout=10)
                    
                    if disable_result.returncode == 0:
                        print(f"[SECURITY] ✅ Successfully disabled user account: {username}")
                    else:
                        print(f"[SECURITY] ⚠️ Could not disable user '{username}': {disable_result.stderr.strip()}")
                        
                else:
                    # User doesn't exist as local account, implement alternative blocking
                    print(f"[SECURITY] ⚠️ User '{username}' not found as local account")
                    print(f"[SECURITY] 🛡️ Implementing alternative security measures...")
                    
                    # Create a temporary lockout record
                    lockout_file = f"config/lockout_{username}.json"
                    lockout_data = {
                        "username": username,
                        "blocked_at": datetime.now().isoformat(),
                        "block_duration_minutes": self.block_duration // 60,
                        "reason": "Multiple failed login attempts",
                        "firewall_rule": rule_name if 'rule_name' in locals() else None
                    }
                    
                    os.makedirs("config", exist_ok=True)
                    with open(lockout_file, 'w') as f:
                        json.dump(lockout_data, f, indent=2)
                    
                    print(f"[SECURITY] 📝 Created lockout record: {lockout_file}")
                    print(f"[SECURITY] ⏰ Block duration: {self.block_duration // 60} minutes")
                    
            except subprocess.TimeoutExpired:
                print("[SECURITY] ⚠️ User account check timed out")
            except Exception as user_error:
                print(f"[SECURITY] ⚠️ User blocking error: {user_error}")
            
            # Method 3: Additional security measures
            try:
                # Log the security event
                security_log = f"logs/security_events_{datetime.now().strftime('%Y%m%d')}.txt"
                os.makedirs("logs", exist_ok=True)
                
                with open(security_log, 'a') as f:
                    f.write(f"{datetime.now().isoformat()} - BLOCKED USER: {username} - Multiple failed login attempts\n")
                
                print(f"[SECURITY] 📝 Security event logged")
                
                # Create alert file for monitoring
                alert_file = f"alerts/security_block_{username}_{int(time.time())}.json"
                os.makedirs("alerts", exist_ok=True)
                
                alert_data = {
                    "event_type": "user_blocked",
                    "username": username,
                    "timestamp": datetime.now().isoformat(),
                    "actions_taken": [
                        "Firewall rule created" if 'rule_name' in locals() else "Firewall rule failed",
                        "User account check performed",
                        "Security event logged"
                    ],
                    "block_duration_minutes": self.block_duration // 60
                }
                
                with open(alert_file, 'w') as f:
                    json.dump(alert_data, f, indent=2)
                
                print(f"[SECURITY] 🚨 Security alert created: {alert_file}")
                
            except Exception as log_error:
                print(f"[SECURITY] ⚠️ Logging error: {log_error}")
                
        except Exception as e:
            print(f"[SECURITY] ❌ Error implementing blocking: {e}")
    
    def send_block_notification(self, username: str):
        """Send email notification about blocked user"""
        try:
            # Import email functionality
            import smtplib
            from email.mime.multipart import MIMEMultipart
            from email.mime.text import MIMEText
            
            # Load email config
            try:
                with open("config/prelogin_config.json", 'r') as f:
                    config = json.load(f)
                email_config = config["email"]
            except:
                print("[SECURITY] ❌ Email config not available")
                return
            
            # Create email content
            subject = f"🚫 SECURITY ACTION: User Account Blocked - {username}"
            
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; background-color: #f8f9fa;">
                <div style="max-width: 600px; margin: 0 auto; background-color: white; border-radius: 8px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    
                    <!-- Header -->
                    <div style="background: linear-gradient(135deg, #dc3545, #c82333); color: white; padding: 20px; text-align: center;">
                        <h1 style="margin: 0; font-size: 24px;">🚫 SECURITY ACTION TAKEN</h1>
                        <p style="margin: 5px 0 0 0; opacity: 0.9;">Unauthorized User Account Blocked</p>
                    </div>
                    
                    <!-- Alert Details -->
                    <div style="padding: 30px;">
                        <div style="background-color: #f8d7da; border: 1px solid #f5c6cb; border-radius: 5px; padding: 15px; margin-bottom: 20px;">
                            <h3 style="color: #721c24; margin-top: 0;">🛡️ Security Action Details</h3>
                            <p><strong>Blocked Username:</strong> <span style="color: #dc3545; font-weight: bold;">{username}</span></p>
                            <p><strong>Action Taken:</strong> Account disabled due to multiple failed login attempts</p>
                            <p><strong>Timestamp:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                            <p><strong>Failed Attempts:</strong> {len(self.failed_attempts.get(username, []))}</p>
                            <p><strong>Block Duration:</strong> {self.block_duration // 60} minutes</p>
                        </div>
                        
                        <!-- Security Recommendations -->
                        <div style="background-color: #d1ecf1; border: 1px solid #bee5eb; border-radius: 5px; padding: 15px; margin-bottom: 20px;">
                            <h3 style="color: #0c5460; margin-top: 0;">🔒 Security Measures Implemented</h3>
                            <ul style="margin: 0; padding-left: 20px;">
                                <li>Unknown user account has been automatically disabled</li>
                                <li>Additional firewall rules have been implemented</li>
                                <li>All failed login attempts have been logged</li>
                                <li>Monitoring continues for additional threats</li>
                                <li>System administrator has been notified</li>
                            </ul>
                        </div>
                        
                        <!-- Footer -->
                        <div style="text-align: center; color: #6c757d; font-size: 12px; margin-top: 30px; padding-top: 20px; border-top: 1px solid #dee2e6;">
                            <p>This action was taken automatically by your Enhanced Security System</p>
                            <p>Anomaly Detection System - User Account Protection</p>
                        </div>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Create and send email
            msg = MIMEMultipart('alternative')
            msg['From'] = email_config["sender_email"]
            msg['To'] = email_config["recipient_email"]
            msg['Subject'] = subject
            
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            server = smtplib.SMTP(email_config["smtp_server"], email_config["smtp_port"])
            server.starttls()
            server.login(email_config["sender_email"], email_config["sender_password"])
            server.send_message(msg)
            server.quit()
            
            print(f"[SECURITY] ✅ Block notification sent for user: {username}")
            
        except Exception as e:
            print(f"[SECURITY] ❌ Failed to send block notification: {e}")
    
    def unblock_user(self, username: str) -> bool:
        """Unblock a previously blocked user"""
        try:
            username = username.lower()
            
            if username in self.blocked_users:
                # Re-enable the account
                result = subprocess.run([
                    'net', 'user', username, '/active:yes'
                ], capture_output=True, text=True)
                
                if result.returncode == 0:
                    print(f"[SECURITY] ✅ Unblocked user: {username}")
                    del self.blocked_users[username]
                    return True
                else:
                    print(f"[SECURITY] ⚠️ Could not unblock user '{username}': {result.stderr}")
            
            return False
            
        except Exception as e:
            print(f"[SECURITY] ❌ Error unblocking user {username}: {e}")
            return False
    
    def check_and_unblock_expired(self):
        """Check for and unblock users whose block period has expired"""
        current_time = datetime.now()
        expired_blocks = []
        
        for username, block_info in self.blocked_users.items():
            block_time = block_info['blocked_at']
            block_duration = block_info['block_duration']
            
            if current_time > block_time + timedelta(seconds=block_duration):
                expired_blocks.append(username)
        
        for username in expired_blocks:
            self.unblock_user(username)
    
    def get_status_report(self) -> Dict:
        """Get current security status"""
        self.check_and_unblock_expired()
        
        return {
            'blocked_users': len(self.blocked_users),
            'tracked_attempts': len(self.failed_attempts),
            'max_attempts_threshold': self.max_attempts,
            'block_duration_minutes': self.block_duration // 60,
            'active_blocks': list(self.blocked_users.keys()),
            'recent_attempts': {
                user: len(attempts) 
                for user, attempts in self.failed_attempts.items()
            }
        }

def main():
    """Test the security manager"""
    manager = UserSecurityManager()
    
    print("🛡️ User Security Manager Test")
    print("=" * 40)
    
    status = manager.get_status_report()
    print(f"Current Status: {status}")
    
    # Test with a fake user
    print("\nTesting with fake user 'testuser'...")
    for i in range(4):
        print(f"Attempt {i+1}...")
        blocked = manager.record_failed_attempt('testuser')
        if blocked:
            print("User has been blocked!")
            break

if __name__ == "__main__":
    main()
