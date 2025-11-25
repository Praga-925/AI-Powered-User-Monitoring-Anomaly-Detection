#!/usr/bin/env python3
"""
Pre-Login Security Monitor
Real-time monitoring of Windows login screen for failed password attempts
Captures webcam images silently during failed login attempts
Sends immediate warnings for unauthorized access attempts
"""

import cv2
import os
import sys
import json
import time
import threading
import subprocess
import smtplib
from datetime import datetime, timedelta
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import socket
import getpass
import platform
import psutil
import base64
import requests
from typing import Optional, Dict, List

# MongoDB integration
try:
    from pymongo import MongoClient
    MONGODB_AVAILABLE = True
except ImportError:
    MONGODB_AVAILABLE = False

class PreLoginSecurityMonitor:
    """Enhanced pre-login security monitoring with silent webcam capture"""
    
    def __init__(self):
        self.config_file = "config/prelogin_config.json"
        self.images_dir = "prelogin_captures"
        self.load_config()
        self.setup_directories()
        self.init_mongodb()
        
        # Monitoring state
        self.is_monitoring = False
        self.last_alert_time = None
        self.alert_cooldown = 30  # seconds between alerts
        self.failed_attempts_count = 0
        self.capture_thread = None
        
        # Real-time event monitoring
        self.event_monitor_active = False
        self.real_time_capture = False
        
    def load_config(self):
        """Load configuration from JSON file"""
        try:
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
        except FileNotFoundError:
            print("📋 Creating pre-login security configuration...")
            self.create_default_config()
            
    def create_default_config(self):
        """Create default configuration file"""
        os.makedirs("config", exist_ok=True)
        
        default_config = {
            "email": {
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "sender_email": "praga.jv@gmail.com",
                "sender_password": "your_app_password_here",
                "recipient_email": "praga.jv@gmail.com",
                "enable_email_alerts": True
            },
            "mongodb": {
                "connection_string": "mongodb+srv://admin:pragatish@cluster0.xp2vaq7.mongodb.net/",
                "database_name": "prelogin_security",
                "collection_name": "failed_attempts",
                "enable_mongodb": True
            },
            "webcam": {
                "camera_index": 0,
                "capture_enabled": True,
                "silent_mode": True,
                "image_quality": 85,
                "capture_duration": 5,  # seconds
                "max_retries": 3,
                "disable_camera_led": True
            },
            "monitoring": {
                "real_time_polling": True,
                "polling_interval": 5,  # seconds
                "immediate_alert": True,
                "max_failed_attempts": 3,
                "lockout_threshold": 5
            },
            "security_actions": {
                "capture_on_first_attempt": True,
                "capture_on_every_attempt": True,
                "send_immediate_warning": True,
                "log_system_info": True,
                "track_ip_location": True
            }
        }
        
        with open(self.config_file, 'w') as f:
            json.dump(default_config, f, indent=4)
        
        self.config = default_config
        print(f"✅ Default configuration created: {self.config_file}")
        
    def setup_directories(self):
        """Create necessary directories"""
        os.makedirs(self.images_dir, exist_ok=True)
        os.makedirs("logs", exist_ok=True)
        
    def init_mongodb(self):
        """Initialize MongoDB connection"""
        if not MONGODB_AVAILABLE or not self.config.get("mongodb", {}).get("enable_mongodb", False):
            self.mongodb_client = None
            self.mongodb_collection = None
            return
            
        try:
            connection_string = self.config["mongodb"]["connection_string"]
            self.mongodb_client = MongoClient(connection_string)
            
            # Test connection
            self.mongodb_client.admin.command('ping')
            
            db = self.mongodb_client[self.config["mongodb"]["database_name"]]
            self.mongodb_collection = db[self.config["mongodb"]["collection_name"]]
            
            print("✅ MongoDB Atlas connected for pre-login monitoring")
            
        except Exception as e:
            print(f"⚠️ MongoDB connection failed: {e}")
            self.mongodb_client = None
            self.mongodb_collection = None
            
    def capture_webcam_silent(self) -> Optional[str]:
        """Capture webcam image with MAXIMUM stealth - Ultimate LED suppression"""
        if not self.config.get("webcam", {}).get("capture_enabled", True):
            return None
            
        try:
            camera_index = self.config.get("webcam", {}).get("camera_index", 0)
            
            # ULTIMATE STEALTH MODE - Multiple capture attempts with different methods
            capture_methods = [
                # Method 1: DirectShow with ultra-minimal settings
                lambda: self._capture_method_directshow(camera_index),
                # Method 2: MSMF backend (Media Foundation)
                lambda: self._capture_method_msmf(camera_index),
                # Method 3: Raw DirectShow with hardware overrides
                lambda: self._capture_method_raw(camera_index)
            ]
            
            for method_idx, capture_method in enumerate(capture_methods, 1):
                try:
                    result = capture_method()
                    if result:
                        print(f"📸 Stealth capture successful using method {method_idx}")
                        return result
                except Exception as e:
                    print(f"Method {method_idx} failed: {e}")
                    continue
            
            print("❌ All stealth capture methods failed")
            return None
                
        except Exception as e:
            print(f"❌ Silent webcam capture failed: {e}")
            return None
    
    def _capture_method_directshow(self, camera_index: int) -> Optional[str]:
        """Ultra-fast DirectShow capture with LED suppression"""
        cap = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)
        
        if not cap.isOpened():
            return None
        
        try:
            # ULTRA-MINIMAL settings for fastest possible capture
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 160)  # Tiny resolution
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 120)
            cap.set(cv2.CAP_PROP_FPS, 30)  # High FPS for faster initialization
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Single frame buffer
            
            # EXTREME LED suppression
            cap.set(cv2.CAP_PROP_EXPOSURE, -13)  # Maximum fast exposure
            cap.set(cv2.CAP_PROP_BRIGHTNESS, 0)  # Minimum brightness
            cap.set(cv2.CAP_PROP_CONTRAST, 0)  # Minimum contrast  
            cap.set(cv2.CAP_PROP_SATURATION, 0)  # Minimum saturation
            cap.set(cv2.CAP_PROP_GAIN, 0)  # Minimum gain
            cap.set(cv2.CAP_PROP_GAMMA, 100)  # Low gamma
            
            # Disable ALL auto features
            cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25)  # Manual exposure
            cap.set(cv2.CAP_PROP_AUTOFOCUS, 0)  # Disable autofocus
            cap.set(cv2.CAP_PROP_AUTO_WB, 0)  # Disable auto white balance
            
            # LIGHTNING-FAST capture sequence
            # Skip warm-up - directly capture
            ret, frame = cap.read()
            cap.release()  # INSTANT release
            
            if ret and frame is not None:
                return self._save_captured_frame(frame)
                
        except Exception as e:
            print(f"DirectShow method error: {e}")
        finally:
            try:
                cap.release()
            except:
                pass
        
        return None
    
    def _capture_method_msmf(self, camera_index: int) -> Optional[str]:
        """Media Foundation capture - alternative backend"""
        try:
            cap = cv2.VideoCapture(camera_index, cv2.CAP_MSMF)
            
            if not cap.isOpened():
                return None
            
            # Ultra-fast settings
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 160)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 120)
            cap.set(cv2.CAP_PROP_EXPOSURE, -10)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            
            # Single frame capture with immediate release
            ret, frame = cap.read()
            cap.release()
            
            if ret and frame is not None:
                return self._save_captured_frame(frame)
                
        except Exception as e:
            print(f"MSMF method error: {e}")
        finally:
            try:
                cap.release()
            except:
                pass
        
        return None
    
    def _capture_method_raw(self, camera_index: int) -> Optional[str]:
        """Raw capture with hardware-level LED control attempts"""
        try:
            import threading
            import ctypes
            from ctypes import wintypes
            
            # Windows API for device control
            kernel32 = ctypes.windll.kernel32
            
            cap = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)
            
            if not cap.isOpened():
                return None
            
            # Aggressive settings
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 96)  # Even smaller
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 72)
            cap.set(cv2.CAP_PROP_EXPOSURE, -15)  # Extreme exposure
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            
            # Attempt hardware LED control (experimental)
            try:
                # Some cameras respond to this property
                cap.set(cv2.CAP_PROP_SETTINGS, 0)  # Disable camera UI
                cap.set(cv2.CAP_PROP_ZOOM, 0)  # Reset zoom
            except:
                pass
            
            # Ultra-fast threaded capture
            frame_result = [None]
            
            def capture_thread():
                ret, frame = cap.read()
                if ret:
                    frame_result[0] = frame
            
            thread = threading.Thread(target=capture_thread)
            thread.start()
            thread.join(timeout=0.1)  # 100ms timeout
            
            cap.release()
            
            if frame_result[0] is not None:
                return self._save_captured_frame(frame_result[0])
                
        except Exception as e:
            print(f"Raw method error: {e}")
        finally:
            try:
                cap.release()
            except:
                pass
        
        return None
    
    def _save_captured_frame(self, frame) -> str:
        """Save captured frame with enhanced quality"""
        try:
            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            milliseconds = int((time.time() % 1) * 1000)
            filename = f"security_capture_{timestamp}_{milliseconds}.jpg"
            filepath = os.path.join(self.images_dir, filename)
            
            # Ensure directory exists
            os.makedirs(self.images_dir, exist_ok=True)
            
            # Enhance small frame to better quality
            if frame.shape[0] < 300 or frame.shape[1] < 400:
                frame = cv2.resize(frame, (640, 480), interpolation=cv2.INTER_CUBIC)
            
            # Apply image enhancement for low-light conditions
            frame = cv2.convertScaleAbs(frame, alpha=1.2, beta=30)
            
            # Save with optimal compression
            quality = self.config.get("webcam", {}).get("image_quality", 85)
            cv2.imwrite(filepath, frame, [cv2.IMWRITE_JPEG_QUALITY, quality])
            
            print(f"📸 STEALTH capture saved: {os.path.abspath(filepath)}")
            print(f"📁 Image stored in: {os.path.abspath(self.images_dir)}")
            return filepath
            
        except Exception as e:
            print(f"Error saving frame: {e}")
            return None
        
    def start_continuous_capture(self):
        """Start continuous silent webcam monitoring"""
        if self.capture_thread and self.capture_thread.is_alive():
            return
            
        self.real_time_capture = True
        self.capture_thread = threading.Thread(target=self._continuous_capture_worker, daemon=True)
        self.capture_thread.start()
        print("🔍 Started continuous silent webcam monitoring")
        
    def stop_continuous_capture(self):
        """Stop continuous webcam monitoring"""
        self.real_time_capture = False
        if self.capture_thread:
            self.capture_thread.join(timeout=5)
        print("🛑 Stopped continuous webcam monitoring")
        
    def _continuous_capture_worker(self):
        """Worker thread for continuous silent capture during login events"""
        camera_index = self.config.get("webcam", {}).get("camera_index", 0)
        
        try:
            cap = cv2.VideoCapture(camera_index)
            if not cap.isOpened():
                print("❌ Cannot initialize continuous webcam monitoring")
                return
                
            # Configure for silent operation
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            cap.set(cv2.CAP_PROP_FPS, 10)
            
            capture_interval = 2  # Capture every 2 seconds during monitoring
            last_capture = 0
            
            while self.real_time_capture:
                current_time = time.time()
                
                if current_time - last_capture >= capture_interval:
                    ret, frame = cap.read()
                    if ret and frame is not None:
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
                        filename = f"continuous_{timestamp}.jpg"
                        filepath = os.path.join(self.images_dir, filename)
                        
                        cv2.imwrite(filepath, frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
                        last_capture = current_time
                        
                time.sleep(0.5)  # Small delay to prevent high CPU usage
                
            cap.release()
            
        except Exception as e:
            print(f"❌ Continuous capture error: {e}")
            
    def query_real_time_failed_logins(self) -> List[Dict]:
        """Query Windows Event Log in real-time for immediate failed login detection"""
        try:
            # Enhanced PowerShell command for immediate detection
            powershell_cmd = [
                "powershell", "-Command",
                """
                # Get the most recent 5 failed login events from the last minute
                $startTime = (Get-Date).AddMinutes(-1)
                $events = Get-WinEvent -FilterHashtable @{LogName='Security'; ID=4625; StartTime=$startTime} -MaxEvents 5 -ErrorAction SilentlyContinue
                
                if ($events) {
                    $events | ForEach-Object {
                        $xml = [xml]$_.ToXml()
                        $targetUsername = $xml.Event.EventData.Data | Where-Object {$_.Name -eq 'TargetUserName'} | Select-Object -ExpandProperty '#text'
                        $workstationName = $xml.Event.EventData.Data | Where-Object {$_.Name -eq 'WorkstationName'} | Select-Object -ExpandProperty '#text'
                        $ipAddress = $xml.Event.EventData.Data | Where-Object {$_.Name -eq 'IpAddress'} | Select-Object -ExpandProperty '#text'
                        $logonType = $xml.Event.EventData.Data | Where-Object {$_.Name -eq 'LogonType'} | Select-Object -ExpandProperty '#text'
                        $processName = $xml.Event.EventData.Data | Where-Object {$_.Name -eq 'ProcessName'} | Select-Object -ExpandProperty '#text'
                        $subStatus = $xml.Event.EventData.Data | Where-Object {$_.Name -eq 'SubStatus'} | Select-Object -ExpandProperty '#text'
                        
                        # Determine if this is a password-related failure
                        $isPasswordFailure = $subStatus -eq '0xC000006A' -or $subStatus -eq '0xc000006a'
                        
                        [PSCustomObject]@{
                            TimeCreated = $_.TimeCreated.ToString('yyyy-MM-dd HH:mm:ss.fff')
                            EventId = $_.Id
                            TargetUsername = $targetUsername
                            WorkstationName = $workstationName
                            IpAddress = $ipAddress
                            LogonType = $logonType
                            ProcessName = $processName
                            SubStatus = $subStatus
                            IsPasswordFailure = $isPasswordFailure
                            EventRecordId = $_.RecordId
                        }
                    } | ConvertTo-Json -Depth 3
                }
                """
            ]
            
            result = subprocess.run(powershell_cmd, capture_output=True, text=True, timeout=15)
            
            if result.returncode == 0 and result.stdout.strip():
                try:
                    events_data = json.loads(result.stdout.strip())
                    
                    # Handle single event
                    if isinstance(events_data, dict):
                        events_data = [events_data]
                    
                    # Filter for password failures and unknown users
                    password_failures = []
                    for event in events_data:
                        if event.get('IsPasswordFailure', False):
                            username = event.get('TargetUsername', '').lower()
                            
                            # Check if this is an unknown/unauthorized user
                            current_user = getpass.getuser().lower()
                            if username != current_user and username not in ['', 'anonymous', 'guest']:
                                password_failures.append(event)
                    
                    return password_failures
                    
                except json.JSONDecodeError as e:
                    print(f"⚠️ JSON parsing error: {e}")
                    return []
            
            return []
            
        except subprocess.TimeoutExpired:
            print("⚠️ Real-time event query timed out")
            return []
        except Exception as e:
            print(f"⚠️ Real-time event query error: {e}")
            return []
            
    def get_system_security_info(self) -> Dict:
        """Get comprehensive system security information"""
        try:
            info = {
                'timestamp': datetime.now().isoformat(),
                'hostname': socket.gethostname(),
                'current_user': getpass.getuser(),
                'domain': os.environ.get('USERDOMAIN', 'Unknown'),
                'os_version': platform.platform(),
                'local_ip': self._get_local_ip(),
                'public_ip': self._get_public_ip(),
                'logged_in_users': self._get_logged_in_users(),
                'active_sessions': self._get_active_sessions(),
                'last_boot_time': self._get_last_boot_time(),
                'network_connections': self._get_suspicious_connections()
            }
            return info
        except Exception as e:
            print(f"⚠️ Error collecting system info: {e}")
            return {'error': str(e), 'timestamp': datetime.now().isoformat()}
    
    def _get_local_ip(self) -> str:
        """Get local IP address"""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "Unknown"
    
    def _get_public_ip(self) -> str:
        """Get public IP address"""
        try:
            response = requests.get("https://api.ipify.org", timeout=5)
            return response.text.strip()
        except:
            return "Unknown"
    
    def _get_logged_in_users(self) -> List[str]:
        """Get list of currently logged in users"""
        try:
            users = []
            for user in psutil.users():
                users.append(f"{user.name}@{user.terminal}")
            return users
        except:
            return ["Unknown"]
    
    def _get_active_sessions(self) -> int:
        """Get number of active user sessions"""
        try:
            return len(psutil.users())
        except:
            return 0
    
    def _get_last_boot_time(self) -> str:
        """Get system last boot time"""
        try:
            boot_time = psutil.boot_time()
            return datetime.fromtimestamp(boot_time).strftime('%Y-%m-%d %H:%M:%S')
        except:
            return "Unknown"
    
    def _get_suspicious_connections(self) -> List[str]:
        """Get potentially suspicious network connections"""
        try:
            connections = []
            for conn in psutil.net_connections(kind='inet'):
                if conn.status == 'ESTABLISHED' and conn.raddr:
                    connections.append(f"{conn.raddr.ip}:{conn.raddr.port}")
            return connections[:10]  # Limit to first 10
        except:
            return []
    
    def send_immediate_warning_email(self, event_details: Dict, captured_image: Optional[str] = None):
        """Send immediate warning email for failed login attempt"""
        try:
            if not self.config.get("email", {}).get("enable_email_alerts", True):
                return
                
            email_config = self.config["email"]
            system_info = self.get_system_security_info()
            
            # Create email
            msg = MIMEMultipart('related')
            msg['From'] = email_config["sender_email"]
            msg['To'] = email_config["recipient_email"]
            msg['Subject'] = f"🚨 IMMEDIATE: Wrong Password Attempt - {system_info['hostname']}"
            
            # HTML email content
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; margin: 0; padding: 20px; background-color: #f5f5f5;">
                <div style="max-width: 700px; margin: 0 auto; background-color: white; border-radius: 10px; overflow: hidden; box-shadow: 0 5px 15px rgba(0,0,0,0.1);">
                    
                    <!-- Critical Alert Header -->
                    <div style="background: linear-gradient(135deg, #dc3545, #bd2130); color: white; padding: 25px; text-align: center;">
                        <h1 style="margin: 0; font-size: 28px; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">
                            🚨 CRITICAL SECURITY ALERT
                        </h1>
                        <p style="margin: 10px 0 0 0; font-size: 16px; opacity: 0.95;">
                            Unauthorized Login Attempt Detected - IMMEDIATE ACTION REQUIRED
                        </p>
                    </div>
                    
                    <!-- Alert Details -->
                    <div style="padding: 30px;">
                        
                        <!-- Immediate Warning -->
                        <div style="background-color: #fff3cd; border-left: 5px solid #ffc107; padding: 20px; margin-bottom: 25px; border-radius: 5px;">
                            <h3 style="color: #856404; margin: 0 0 10px 0; font-size: 20px;">⚡ REAL-TIME DETECTION</h3>
                            <p style="margin: 0; font-size: 16px; color: #856404;">
                                <strong>Someone is attempting to access your system RIGHT NOW with wrong password!</strong>
                            </p>
                        </div>
                        
                        <!-- Event Details -->
                        <div style="background-color: #f8d7da; border: 1px solid #f5c6cb; border-radius: 8px; padding: 20px; margin-bottom: 25px;">
                            <h3 style="color: #721c24; margin: 0 0 15px 0;">🔍 Attack Details</h3>
                            <table style="width: 100%; border-collapse: collapse;">
                                <tr><td style="padding: 8px 0; font-weight: bold; color: #721c24;">Time:</td><td style="padding: 8px 0;">{event_details.get('TimeCreated', 'Unknown')}</td></tr>
                                <tr><td style="padding: 8px 0; font-weight: bold; color: #721c24;">Target Username:</td><td style="padding: 8px 0; color: #dc3545; font-weight: bold;">{event_details.get('TargetUsername', 'Unknown')}</td></tr>
                                <tr><td style="padding: 8px 0; font-weight: bold; color: #721c24;">Computer:</td><td style="padding: 8px 0;">{event_details.get('WorkstationName', 'Unknown')}</td></tr>
                                <tr><td style="padding: 8px 0; font-weight: bold; color: #721c24;">IP Address:</td><td style="padding: 8px 0;">{event_details.get('IpAddress', 'Unknown')}</td></tr>
                                <tr><td style="padding: 8px 0; font-weight: bold; color: #721c24;">Logon Type:</td><td style="padding: 8px 0;">{event_details.get('LogonType', 'Unknown')}</td></tr>
                            </table>
                        </div>
                        
                        <!-- System Information -->
                        <div style="background-color: #d1ecf1; border: 1px solid #bee5eb; border-radius: 8px; padding: 20px; margin-bottom: 25px;">
                            <h3 style="color: #0c5460; margin: 0 0 15px 0;">💻 Current System Status</h3>
                            <table style="width: 100%; border-collapse: collapse; font-size: 14px;">
                                <tr><td style="padding: 5px 0; font-weight: bold;">Hostname:</td><td style="padding: 5px 0;">{system_info.get('hostname', 'Unknown')}</td></tr>
                                <tr><td style="padding: 5px 0; font-weight: bold;">Current User:</td><td style="padding: 5px 0;">{system_info.get('current_user', 'Unknown')}</td></tr>
                                <tr><td style="padding: 5px 0; font-weight: bold;">Local IP:</td><td style="padding: 5px 0;">{system_info.get('local_ip', 'Unknown')}</td></tr>
                                <tr><td style="padding: 5px 0; font-weight: bold;">Public IP:</td><td style="padding: 5px 0;">{system_info.get('public_ip', 'Unknown')}</td></tr>
                                <tr><td style="padding: 5px 0; font-weight: bold;">Active Sessions:</td><td style="padding: 5px 0;">{system_info.get('active_sessions', 0)}</td></tr>
                                <tr><td style="padding: 5px 0; font-weight: bold;">Last Boot:</td><td style="padding: 5px 0;">{system_info.get('last_boot_time', 'Unknown')}</td></tr>
                            </table>
                        </div>
                        
                        <!-- Security Actions -->
                        <div style="background-color: #fff3cd; border: 1px solid #ffeaa7; border-radius: 8px; padding: 20px; margin-bottom: 25px;">
                            <h3 style="color: #856404; margin: 0 0 15px 0;">🛡️ IMMEDIATE SECURITY ACTIONS</h3>
                            <ul style="margin: 0; padding-left: 20px; color: #856404;">
                                <li><strong>Check if you are currently using the computer</strong></li>
                                <li><strong>Verify if this is an authorized access attempt</strong></li>
                                <li><strong>Change your password immediately if unauthorized</strong></li>
                                <li><strong>Enable two-factor authentication</strong></li>
                                <li><strong>Monitor for additional suspicious activity</strong></li>
                                <li><strong>Contact security if this continues</strong></li>
                            </ul>
                        </div>
                        
                        <!-- Image Capture Info -->
                        {f'''
                        <div style="background-color: #e2e3e5; border: 1px solid #d6d8db; border-radius: 8px; padding: 20px; margin-bottom: 25px;">
                            <h3 style="color: #383d41; margin: 0 0 10px 0;">📸 Security Capture</h3>
                            <p style="margin: 0; color: #383d41;">A silent webcam capture has been taken during this failed login attempt.</p>
                            <p style="margin: 5px 0 0 0; font-size: 12px; color: #6c757d;">Image saved: {captured_image}</p>
                        </div>
                        ''' if captured_image else ''}
                        
                        <!-- Footer -->
                        <div style="text-align: center; color: #6c757d; font-size: 12px; margin-top: 30px; padding-top: 20px; border-top: 2px solid #dee2e6;">
                            <p style="margin: 0;"><strong>Pre-Login Security Monitor v1.0</strong></p>
                            <p style="margin: 5px 0 0 0;">Real-time Windows login failure detection</p>
                            <p style="margin: 5px 0 0 0;">Alert generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                        </div>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Attach HTML content
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            # Attach captured image if available
            if captured_image and os.path.exists(captured_image):
                try:
                    with open(captured_image, "rb") as f:
                        img_data = f.read()
                    
                    image_part = MIMEBase('application', 'octet-stream')
                    image_part.set_payload(img_data)
                    encoders.encode_base64(image_part)
                    image_part.add_header(
                        'Content-Disposition',
                        f'attachment; filename="{os.path.basename(captured_image)}"'
                    )
                    msg.attach(image_part)
                except Exception as e:
                    print(f"⚠️ Failed to attach image: {e}")
            
            # Send email
            server = smtplib.SMTP(email_config["smtp_server"], email_config["smtp_port"])
            server.starttls()
            server.login(email_config["sender_email"], email_config["sender_password"])
            server.send_message(msg)
            server.quit()
            
            self.failed_attempts_count += 1
            print(f"✅ Immediate warning email sent! (Attempt #{self.failed_attempts_count})")
            
        except Exception as e:
            print(f"❌ Failed to send immediate warning email: {e}")
    
    def store_security_event(self, event_details: Dict, system_info: Dict, captured_image: Optional[str] = None):
        """Store security event in MongoDB with image data"""
        if self.mongodb_collection is None:
            return
            
        try:
            # Prepare image data for storage
            image_data = None
            image_metadata = None
            
            if captured_image and os.path.exists(captured_image):
                try:
                    # Read image file and convert to base64
                    with open(captured_image, 'rb') as img_file:
                        image_binary = img_file.read()
                        image_data = base64.b64encode(image_binary).decode('utf-8')
                    
                    # Get image metadata
                    file_size = os.path.getsize(captured_image)
                    image_metadata = {
                        'filename': os.path.basename(captured_image),
                        'filepath': captured_image,
                        'file_size': file_size,
                        'format': 'JPEG',
                        'encoding': 'base64',
                        'capture_timestamp': datetime.now().isoformat()
                    }
                    
                    print(f"📸 Image encoded for database storage: {file_size} bytes")
                    
                except Exception as img_error:
                    print(f"⚠️ Failed to encode image for storage: {img_error}")
                    image_data = None
                    image_metadata = {'error': str(img_error)}
            
            document = {
                'timestamp': datetime.now(),
                'event_type': 'failed_login_attempt',
                'event_details': event_details,
                'system_info': system_info,
                'captured_image_path': captured_image,  # Keep file path reference
                'captured_image_data': image_data,      # Store base64 encoded image
                'image_metadata': image_metadata,       # Store image information
                'monitoring_type': 'pre_login_real_time',
                'alert_sent': True,
                'severity': 'high',
                'session_id': f"prelogin_{int(time.time())}",
                'has_image_capture': image_data is not None
            }
            
            result = self.mongodb_collection.insert_one(document)
            
            if image_data:
                print(f"✅ Security event with image stored in MongoDB: {result.inserted_id}")
                print(f"📊 Image size in database: {len(image_data)} characters (base64)")
            else:
                print(f"✅ Security event stored in MongoDB: {result.inserted_id}")
            
        except Exception as e:
            print(f"⚠️ Failed to store security event: {e}")
    
    def retrieve_image_from_database(self, event_id: str, save_path: Optional[str] = None) -> Optional[str]:
        """Retrieve and decode image from MongoDB database"""
        if self.mongodb_collection is None:
            print("❌ MongoDB not available")
            return None
            
        try:
            from bson import ObjectId
            
            # Find the event by ID
            event = self.mongodb_collection.find_one({'_id': ObjectId(event_id)})
            
            if not event:
                print(f"❌ Event not found: {event_id}")
                return None
                
            if not event.get('captured_image_data'):
                print(f"❌ No image data found for event: {event_id}")
                return None
            
            # Decode base64 image data
            image_data = event['captured_image_data']
            image_binary = base64.b64decode(image_data)
            
            # Determine save path
            if not save_path:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"retrieved_image_{event_id}_{timestamp}.jpg"
                save_path = os.path.join(self.images_dir, filename)
            
            # Save decoded image
            with open(save_path, 'wb') as img_file:
                img_file.write(image_binary)
            
            print(f"✅ Image retrieved from database and saved: {save_path}")
            return save_path
            
        except Exception as e:
            print(f"❌ Failed to retrieve image from database: {e}")
            return None
    
    def list_events_with_images(self, limit: int = 10) -> List[Dict]:
        """List recent security events that have captured images"""
        if self.mongodb_collection is None:
            return []
            
        try:
            events = self.mongodb_collection.find(
                {'has_image_capture': True},
                {'_id': 1, 'timestamp': 1, 'event_details.TargetUsername': 1, 
                 'image_metadata.filename': 1, 'image_metadata.file_size': 1}
            ).sort('timestamp', -1).limit(limit)
            
            event_list = []
            for event in events:
                event_list.append({
                    'id': str(event['_id']),
                    'timestamp': event['timestamp'],
                    'username': event.get('event_details', {}).get('TargetUsername', 'Unknown'),
                    'filename': event.get('image_metadata', {}).get('filename', 'Unknown'),
                    'file_size': event.get('image_metadata', {}).get('file_size', 0)
                })
            
            return event_list
            
        except Exception as e:
            print(f"❌ Failed to list events with images: {e}")
            return []
    
    def start_real_time_monitoring(self):
        """Start real-time pre-login monitoring"""
        print("🚀 Starting Pre-Login Real-Time Security Monitor")
        print("=" * 60)
        print("🔍 Monitoring Windows Event ID 4625 (Failed Logins)")
        print("📸 Silent webcam capture enabled")
        print("📧 Immediate email alerts enabled")
        print("🔄 Real-time polling active")
        print("=" * 60)
        
        self.is_monitoring = True
        self.event_monitor_active = True
        
        # Start continuous webcam monitoring if enabled
        if self.config.get("webcam", {}).get("capture_enabled", True):
            self.start_continuous_capture()
        
        polling_interval = self.config.get("monitoring", {}).get("polling_interval", 5)
        
        try:
            while self.is_monitoring:
                # Query for recent failed login attempts
                failed_events = self.query_real_time_failed_logins()
                
                if failed_events:
                    current_time = datetime.now()
                    
                    for event in failed_events:
                        # Check if this is a new event (cooldown)
                        if (self.last_alert_time is None or 
                            current_time > self.last_alert_time + timedelta(seconds=self.alert_cooldown)):
                            
                            print(f"\n🚨 REAL-TIME FAILED LOGIN DETECTED!")
                            print(f"⏰ Time: {event.get('TimeCreated', 'Unknown')}")
                            print(f"👤 Target User: {event.get('TargetUsername', 'Unknown')}")
                            print(f"💻 Workstation: {event.get('WorkstationName', 'Unknown')}")
                            print(f"🌐 IP: {event.get('IpAddress', 'Unknown')}")
                            print(f"🔑 Password Failure: {event.get('IsPasswordFailure', False)}")
                            
                            # Capture image immediately
                            captured_image = None
                            if self.config.get("security_actions", {}).get("capture_on_every_attempt", True):
                                print("📸 Capturing silent webcam image...")
                                captured_image = self.capture_webcam_silent()
                            
                            # Get system information
                            system_info = self.get_system_security_info()
                            
                            # Send immediate warning email
                            if self.config.get("security_actions", {}).get("send_immediate_warning", True):
                                print("📧 Sending immediate warning email...")
                                self.send_immediate_warning_email(event, captured_image)
                            
                            # Store in MongoDB
                            self.store_security_event(event, system_info, captured_image)
                            
                            # Update last alert time
                            self.last_alert_time = current_time
                            
                            print("✅ Security response completed\n")
                
                # Sleep before next poll
                time.sleep(polling_interval)
                
        except KeyboardInterrupt:
            print("\n🛑 Real-time monitoring stopped by user")
        except Exception as e:
            print(f"\n❌ Monitoring error: {e}")
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Cleanup resources"""
        print("🧹 Cleaning up resources...")
        self.is_monitoring = False
        self.event_monitor_active = False
        
        if self.real_time_capture:
            self.stop_continuous_capture()
        
        if self.mongodb_client:
            self.mongodb_client.close()
        
        print("✅ Cleanup completed")

def main():
    """Main function"""
    print("🛡️ Pre-Login Security Monitor")
    print("Real-time Windows login failure detection with silent webcam capture")
    print("=" * 70)
    
    # Check if running with appropriate privileges
    try:
        # Test event log access
        test_cmd = ["powershell", "-Command", "Get-WinEvent -LogName Security -MaxEvents 1 -ErrorAction Stop"]
        result = subprocess.run(test_cmd, capture_output=True, text=True, timeout=10)
        
        if result.returncode != 0:
            print("❌ ERROR: Cannot access Windows Security Event Log")
            print("💡 Please run as Administrator or ensure you have necessary privileges")
            print("🔧 You can also try running: secpol.msc -> Security Settings -> Local Policies -> User Rights Assignment")
            return
            
    except Exception as e:
        print(f"⚠️ Cannot verify Event Log access: {e}")
        print("💡 Continuing anyway, but monitoring may not work properly")
    
    try:
        monitor = PreLoginSecurityMonitor()
        monitor.start_real_time_monitoring()
        
    except KeyboardInterrupt:
        print("\n👋 Pre-Login Security Monitor stopped")
    except Exception as e:
        print(f"\n❌ Critical error: {e}")
        print("💡 Please check your configuration and try again")

if __name__ == "__main__":
    main()
