#!/usr/bin/env python3
"""
Separate Windows Login Monitor Module
Optimized for performance with 3-second camera operation
Runs independently to avoid slowing down other components
Enhanced with MongoDB integration for image storage
"""

import time
import sys
import os
import json
import threading
from datetime import datetime, timedelta
import socket
import subprocess
import platform

# Import MongoDB manager
try:
    from mongodb_manager import get_mongodb_manager
    MONGODB_AVAILABLE = True
except ImportError:
    print("⚠️ Warning: MongoDB manager not available")
    MONGODB_AVAILABLE = False

class WindowsLoginMonitor:
    """Optimized Windows Event Log monitor for failed login attempts with MongoDB integration"""
    
    def __init__(self):
        self.last_event_time = None
        self.event_cooldown = 30  # seconds between duplicate alerts
        self.failed_attempts_count = 0
        self.alerts_sent = 0
        
        # Enhanced tracking for multiple attempts
        self.failed_attempts_by_user = {}
        self.recent_attempts = []
        self.burst_threshold = 3
        self.burst_time_window = 300
        
        # Alert thresholds
        self.single_attempt_alert = True
        self.burst_alert = True
        self.escalation_threshold = 5
        
        # Camera optimization settings
        self.camera_active_duration = 3  # seconds to keep camera active
        self.camera_cooldown = 30  # seconds between camera activations
        self.last_camera_activation = None
        self.camera_lock = threading.Lock()
        
        # Initialize MongoDB manager
        self.mongodb_manager = None
        if MONGODB_AVAILABLE:
            try:
                self.mongodb_manager = get_mongodb_manager()
                if self.mongodb_manager.is_connected():
                    print("[LOGIN-MONITOR] ✅ MongoDB connected for image storage")
                    # Start monitoring session
                    session_id = self.mongodb_manager.start_monitoring_session({
                        'component': 'login_monitor',
                        'description': 'Windows login monitoring with webcam capture'
                    })
                    print(f"[LOGIN-MONITOR] 📊 Started monitoring session: {session_id}")
                else:
                    print("[LOGIN-MONITOR] ⚠️ MongoDB connection failed, using file storage")
            except Exception as e:
                print(f"[LOGIN-MONITOR] ⚠️ MongoDB initialization failed: {e}")
        
        print("[LOGIN-MONITOR] 🔒 Windows Login Monitor initialized")
        print(f"[LOGIN-MONITOR] ⏲️ Camera activation: {self.camera_active_duration}s duration, {self.camera_cooldown}s cooldown")
        
        # Initialize user security manager
        try:
            from user_security_manager import UserSecurityManager
            self.security_manager = UserSecurityManager()
            print("[LOGIN-MONITOR] ✅ User security manager initialized")
        except ImportError:
            self.security_manager = None
            print("[LOGIN-MONITOR] ⚠️ User security manager not available")
    
    def get_system_info(self):
        """Get system information for alerts"""
        try:
            return {
                'hostname': socket.gethostname(),
                'username': os.environ.get('USERNAME', 'Unknown'),
                'domain': os.environ.get('USERDOMAIN', 'Unknown'),
                'platform': platform.platform(),
                'processor': platform.processor(),
                'timestamp': datetime.now().isoformat()
            }
        except Exception:
            return {
                'hostname': 'Unknown',
                'username': 'Unknown', 
                'domain': 'Unknown',
                'platform': 'Unknown',
                'processor': 'Unknown',
                'timestamp': datetime.now().isoformat()
            }
    
    def get_location_info(self):
        """Get location information for alerts"""
        try:
            import requests
            response = requests.get('http://ipapi.co/json/', timeout=5)
            if response.status_code == 200:
                data = response.json()
                return f"{data.get('city', 'Unknown')}, {data.get('region', 'Unknown')}, {data.get('country_name', 'Unknown')}"
        except Exception:
            pass
        return "Location unavailable"

    def store_image_mongodb(self, image_path: str, event_details: dict) -> bool:
        """Store captured image in MongoDB using GridFS"""
        if not self.mongodb_manager or not self.mongodb_manager.is_connected():
            return False
        
        try:
            if not os.path.exists(image_path):
                print(f"[MONGODB] ❌ Image file not found: {image_path}")
                return False
            
            # Read image file
            with open(image_path, 'rb') as image_file:
                image_data = image_file.read()
            
            # Prepare image metadata
            image_metadata = {
                'timestamp': datetime.now().isoformat(),
                'filename': os.path.basename(image_path),
                'file_size': len(image_data),
                'capture_type': 'login_security',
                'event_type': event_details.get('event_type', 'failed_login'),
                'username': event_details.get('username', 'unknown'),
                'source_ip': event_details.get('source_ip', 'local'),
                'camera_duration': self.camera_active_duration,
                'enhancement_applied': True,
                'resolution': event_details.get('resolution', 'HD'),
                'quality_score': event_details.get('quality_score', 0)
            }
            
            # Store image using the mongodb manager
            success = self.mongodb_manager.store_captured_image({
                'image_data': image_data,
                'metadata': image_metadata
            })
            
            if success:
                print(f"[MONGODB] ✅ Stored image in MongoDB: {os.path.basename(image_path)}")
                print(f"[MONGODB] 📁 Size: {len(image_data)/1024:.1f} KB")
                return True
            else:
                print(f"[MONGODB] ❌ Failed to store image in MongoDB")
                return False
                
        except Exception as e:
            print(f"[MONGODB] ❌ Error storing image in MongoDB: {e}")
            return False

    def store_prelogin_data_mongodb(self, data_type: str, data: dict) -> bool:
        """Store pre-login data in MongoDB if available"""
        if not self.mongodb_manager or not self.mongodb_manager.is_connected():
            return False
        
        try:
            if data_type == 'prelogin_capture':
                return self.mongodb_manager.store_prelogin_capture(data)
            elif data_type == 'login_attempt':
                return self.mongodb_manager.store_login_attempt(data)
            elif data_type == 'captured_image':
                return self.mongodb_manager.store_captured_image(data)
            else:
                print(f"[LOGIN-MONITOR] ⚠️ Unknown data type for MongoDB: {data_type}")
                return False
        except Exception as e:
            print(f"[LOGIN-MONITOR] ❌ Failed to store {data_type} in MongoDB: {e}")
            return False

    def optimized_webcam_capture(self, event_details: dict = None):
        """Enhanced 3-second webcam capture with improved LED control and multiple frames"""
        try:
            print("[CAMERA] 📸 Starting enhanced 3-second camera capture...")
            
            import cv2
            import numpy as np
            import time
            
            # Check cooldown period
            current_time = time.time()
            if (self.last_camera_activation and 
                current_time - self.last_camera_activation < self.camera_cooldown):
                remaining_cooldown = self.camera_cooldown - (current_time - self.last_camera_activation)
                print(f"[CAMERA] ⏳ Camera in cooldown - {remaining_cooldown:.1f}s remaining")
                return None
            
            with self.camera_lock:
                self.last_camera_activation = current_time
                
                # Create captures directory
                os.makedirs("captures", exist_ok=True)
                
                # Enhanced camera initialization with better LED control
                print("[CAMERA] 🔍 Initializing camera with enhanced DirectShow backend...")
                cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
                
                if not cap.isOpened():
                    print("[CAMERA] ❌ Camera initialization failed")
                    return None
                
                try:
                    # Enhanced camera configuration for 3-second operation
                    print("[CAMERA] ⚙️ Configuring camera for 3-second optimized operation...")
                    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)   # Higher resolution for better quality
                    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)   # HD quality
                    cap.set(cv2.CAP_PROP_FPS, 30)             # Smooth capture
                    cap.set(cv2.CAP_PROP_EXPOSURE, -5)        # Better exposure
                    cap.set(cv2.CAP_PROP_GAIN, 50)            # Optimal gain
                    cap.set(cv2.CAP_PROP_BRIGHTNESS, 128)     # Balanced brightness
                    cap.set(cv2.CAP_PROP_CONTRAST, 128)       # Good contrast
                    
                    # Advanced LED suppression techniques
                    try:
                        cap.set(cv2.CAP_PROP_SETTINGS, 0)         # Disable camera UI
                        cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25) # Manual exposure control
                        cap.set(cv2.CAP_PROP_AUTOFOCUS, 0)        # Disable autofocus
                        print("[CAMERA] 💡 Advanced LED suppression activated")
                    except:
                        print("[CAMERA] ⚠️ Some LED suppression features may not be supported")
                    
                    # Quick warm up (minimal time)
                    print("[CAMERA] 🔥 Quick camera warm-up (0.5s)...")
                    for _ in range(5):
                        ret, frame = cap.read()
                        if not ret:
                            break
                        time.sleep(0.1)
                    
                    # Enhanced 3-second capture session with multiple frames
                    print("[CAMERA] 📷 Starting enhanced 3-second capture session...")
                    captured_frames = []
                    frame_qualities = []
                    capture_start = time.time()
                    frame_count = 0
                    
                    # Capture multiple frames over exactly 3 seconds
                    while time.time() - capture_start < self.camera_active_duration:
                        ret, frame = cap.read()
                        if ret and frame is not None:
                            # Calculate frame quality (using variance as a simple quality metric)
                            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                            quality = cv2.Laplacian(gray, cv2.CV_64F).var()
                            
                            captured_frames.append(frame.copy())
                            frame_qualities.append(quality)
                            frame_count += 1
                            
                        time.sleep(0.2)  # Capture every 200ms during the 3-second window
                    
                    capture_duration = time.time() - capture_start
                    print(f"[CAMERA] ✅ Captured {frame_count} frames in {capture_duration:.2f} seconds")
                    
                    if captured_frames and frame_qualities:
                        # Select the best quality frame
                        best_frame_index = frame_qualities.index(max(frame_qualities))
                        best_frame = captured_frames[best_frame_index]
                        
                        print(f"[CAMERA] 🎯 Selected best frame (#{best_frame_index + 1}) with quality score: {frame_qualities[best_frame_index]:.2f}")
                        
                        # Enhanced image processing
                        try:
                            # Apply multiple enhancement techniques
                            print("[CAMERA] 🎨 Applying enhanced image processing...")
                            
                            # 1. Improve brightness and contrast
                            enhanced_frame = cv2.convertScaleAbs(best_frame, alpha=1.3, beta=15)
                            
                            # 2. Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
                            lab = cv2.cvtColor(enhanced_frame, cv2.COLOR_BGR2LAB)
                            lab_planes = cv2.split(lab)
                            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
                            lab_planes[0] = clahe.apply(lab_planes[0])
                            enhanced_frame = cv2.merge(lab_planes)
                            enhanced_frame = cv2.cvtColor(enhanced_frame, cv2.COLOR_LAB2BGR)
                            
                            # 3. Apply smart sharpening
                            kernel = np.array([[-1,-1,-1], 
                                             [-1, 9,-1], 
                                             [-1,-1,-1]], dtype=np.float32)
                            enhanced_frame = cv2.filter2D(enhanced_frame, -1, kernel)
                            
                            # 4. Denoise while preserving details
                            enhanced_frame = cv2.fastNlMeansDenoisingColored(enhanced_frame, None, 10, 10, 7, 21)
                            
                            best_frame = enhanced_frame
                            print("[CAMERA] ✨ Image enhancement completed")
                            
                        except Exception as e:
                            print(f"[CAMERA] ⚠️ Image enhancement failed: {e}")
                        
                        # Save high-quality image
                        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                        filename = f"captures/login_security_hd_{timestamp}.jpg"
                        
                        # Use maximum quality JPEG compression
                        success = cv2.imwrite(filename, best_frame, [
                            cv2.IMWRITE_JPEG_QUALITY, 95,
                            cv2.IMWRITE_JPEG_PROGRESSIVE, 1,
                            cv2.IMWRITE_JPEG_OPTIMIZE, 1
                        ])
                        
                        if success:
                            file_size = os.path.getsize(filename) if os.path.exists(filename) else 0
                            print(f"[CAMERA] ✅ HD security photo saved: {filename}")
                            print(f"[CAMERA] 📁 File size: {file_size/1024:.1f} KB")
                            print(f"[CAMERA] 📐 Resolution: {best_frame.shape[1]}x{best_frame.shape[0]}")
                            print(f"[CAMERA] 🎯 Quality score: {frame_qualities[best_frame_index]:.2f}")
                            print(f"[CAMERA] ⏱️ Total frames captured: {frame_count}")
                            
                            # Store image in MongoDB
                            if event_details is None:
                                event_details = {}
                            
                            # Add capture details to event
                            event_details.update({
                                'resolution': f"{best_frame.shape[1]}x{best_frame.shape[0]}",
                                'quality_score': frame_qualities[best_frame_index],
                                'file_size': file_size,
                                'frames_captured': frame_count,
                                'capture_duration': capture_duration
                            })
                            
                            # Attempt to store in MongoDB
                            mongodb_success = self.store_image_mongodb(filename, event_details)
                            if mongodb_success:
                                print(f"[CAMERA] 💾 Image successfully stored in MongoDB")
                            else:
                                print(f"[CAMERA] ⚠️ MongoDB storage failed, image saved locally only")
                            
                            # Store pre-login capture data
                            prelogin_data = {
                                'timestamp': datetime.now().isoformat(),
                                'capture_type': 'prelogin_webcam',
                                'filename': filename,
                                'event_details': event_details,
                                'system_info': {
                                    'hostname': os.environ.get('COMPUTERNAME', 'Unknown'),
                                    'username': os.environ.get('USERNAME', 'Unknown'),
                                    'capture_path': filename
                                },
                                'capture_stats': {
                                    'frames_captured': frame_count,
                                    'best_quality_score': frame_qualities[best_frame_index] if frame_qualities else 0,
                                    'capture_duration': capture_duration,
                                    'file_size_kb': file_size / 1024,
                                    'resolution': f"{best_frame.shape[1]}x{best_frame.shape[0]}"
                                }
                            }
                            
                            if self.store_prelogin_data_mongodb('prelogin_capture', prelogin_data):
                                print(f"[CAMERA] 💾 Pre-login capture data stored in MongoDB")
                            
                            return filename
                        else:
                            print("[CAMERA] ❌ Failed to save captured image")
                            return None
                    else:
                        print("[CAMERA] ❌ No frames captured successfully")
                        return None
                        
                finally:
                    # Enhanced camera cleanup and LED control
                    print("[CAMERA] 🔌 Enhanced camera cleanup and LED shutdown...")
                    
                    # Step 1: Release the main capture
                    cap.release()
                    
                    # Step 2: Force LED off with multiple attempts
                    for attempt in range(3):
                        try:
                            led_off_cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
                            if led_off_cap.isOpened():
                                # Try to set LED control properties
                                led_off_cap.set(cv2.CAP_PROP_SETTINGS, 0)
                                led_off_cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0)
                                time.sleep(0.1)  # Brief pause
                                led_off_cap.release()
                            time.sleep(0.2)  # Small delay between attempts
                        except:
                            pass
                    
                    # Step 3: Force destroy all OpenCV windows
                    cv2.destroyAllWindows()
                    
                    # Step 4: Additional delay to ensure LED turns off
                    time.sleep(0.5)
                    
                    print("[CAMERA] 💡 Camera LED turned off - 3-second session complete")
        
        except ImportError:
            print("[CAMERA] ❌ OpenCV not available - install with: pip install opencv-python")
            return None
        except Exception as e:
            print(f"[CAMERA] ❌ Enhanced camera capture error: {e}")
            return None

    def send_intrusion_alert(self, event_details):
        """Send immediate email alert with optimized photo attachment"""
        try:
            print("[LOGIN-ALERT] 🚨 Sending intrusion detection email...")
            
            # Import required modules
            import smtplib
            from email.mime.multipart import MIMEMultipart
            from email.mime.text import MIMEText
            from email.mime.image import MIMEImage
            from email.mime.base import MIMEBase
            from email import encoders
            
            # Capture security photo with optimized timing and event context
            print("[LOGIN-ALERT] 📸 Initiating optimized photo capture...")
            
            # Prepare event details for MongoDB storage
            capture_event_details = {
                'event_type': 'failed_login',
                'username': event_details.get('TargetUsername', event_details.get('target_username', 'Unknown')),
                'timestamp': event_details.get('TimeCreated', event_details.get('timestamp', datetime.now().isoformat())),
                'workstation_name': event_details.get('WorkstationName', event_details.get('workstation_name', 'Unknown')),
                'source_ip': event_details.get('IpAddress', event_details.get('ip_address', 'local')),
                'logon_type': event_details.get('LogonType', event_details.get('logon_type', 'Unknown')),
                'user_attempt_count': event_details.get('user_attempt_count', 1),
                'total_recent_attempts': event_details.get('total_recent_attempts', 1)
            }
            
            photo_path = self.optimized_webcam_capture(capture_event_details)
            
            if photo_path:
                print(f"[LOGIN-ALERT] ✅ Security photo captured: {photo_path}")
            else:
                print("[LOGIN-ALERT] ⚠️ Photo capture unavailable - continuing with alert")
            
            # Get system and location information
            system_info = self.get_system_info()
            location = self.get_location_info()
            
            # Email configuration
            SMTP_SERVER = "smtp.gmail.com"
            SMTP_PORT = 587
            EMAIL_ADDRESS = "praga.jv@gmail.com"
            EMAIL_PASSWORD = "rpdqvzkcyswqzvym"
            TO_EMAIL = "praga.jv@gmail.com"
            
            # Extract event details
            username = event_details.get('TargetUsername', event_details.get('target_username', 'Unknown'))
            timestamp = event_details.get('TimeCreated', event_details.get('timestamp', datetime.now().isoformat()))
            workstation = event_details.get('WorkstationName', event_details.get('workstation_name', 'Unknown'))
            ip_address = event_details.get('IpAddress', event_details.get('ip_address', 'Unknown'))
            
            # Determine threat level
            user_attempts = event_details.get('user_attempt_count', 1)
            total_attempts = event_details.get('total_recent_attempts', 1)
            
            is_escalated = user_attempts >= 3
            is_burst = total_attempts >= 3
            
            # Create dynamic subject with photo indicator
            photo_indicator = " 📸 [Photo Evidence]" if photo_path else ""
            if is_escalated:
                subject = f"🚨 CRITICAL LOGIN ALERT: User '{username}' - {user_attempts} Failed Attempts{photo_indicator}"
            elif is_burst:
                subject = f"⚠️ SECURITY ALERT: Multiple Login Failures - {total_attempts} Attempts{photo_indicator}"
            else:
                subject = f"🔒 LOGIN ALERT: Failed Login Attempt - User '{username}'{photo_indicator}"
            
            # Create HTML email content
            html_content = self._create_email_html(
                username, timestamp, workstation, ip_address, 
                system_info, location, photo_path, 
                is_escalated, is_burst, user_attempts, total_attempts
            )
            
            # Create and send email
            msg = MIMEMultipart('related')
            msg['From'] = EMAIL_ADDRESS
            msg['To'] = TO_EMAIL
            msg['Subject'] = subject
            
            # Attach HTML content
            msg.attach(MIMEText(html_content, 'html'))
            
            # Attach photo if available
            if photo_path and os.path.exists(photo_path):
                try:
                    with open(photo_path, 'rb') as f:
                        photo_data = f.read()
                    
                    if photo_path.endswith('.jpg') or photo_path.endswith('.jpeg'):
                        photo_attachment = MIMEImage(photo_data)
                        photo_attachment.add_header('Content-Disposition', 
                                                  f'attachment; filename="{os.path.basename(photo_path)}"')
                        msg.attach(photo_attachment)
                        print("[LOGIN-ALERT] 📎 Photo attached to email")
                    else:
                        # Handle text placeholders
                        photo_attachment = MIMEBase('application', 'octet-stream')
                        photo_attachment.set_payload(photo_data)
                        encoders.encode_base64(photo_attachment)
                        photo_attachment.add_header('Content-Disposition', 
                                                  f'attachment; filename="{os.path.basename(photo_path)}"')
                        msg.attach(photo_attachment)
                        print("[LOGIN-ALERT] 📎 Placeholder file attached to email")
                        
                except Exception as attach_error:
                    print(f"[LOGIN-ALERT] ⚠️ Photo attachment failed: {attach_error}")
            
            # Send email
            print("[LOGIN-ALERT] 📧 Sending email via Gmail SMTP...")
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                server.starttls()
                server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
                server.send_message(msg)
            
            print("[LOGIN-ALERT] ✅ Intrusion alert email sent successfully")
            self.alerts_sent += 1
            
            # Save alert locally
            self.save_alert_locally(event_details, photo_path)
            
        except Exception as e:
            print(f"[LOGIN-ALERT] ❌ Failed to send intrusion alert: {e}")
            # Save locally even if email fails
            try:
                self.save_alert_locally(event_details, None)
            except:
                pass

    def _create_email_html(self, username, timestamp, workstation, ip_address, 
                          system_info, location, photo_path, is_escalated, is_burst, 
                          user_attempts, total_attempts):
        """Create HTML email content"""
        
        # Photo section
        if photo_path:
            photo_filename = os.path.basename(photo_path)
            photo_section = f"""
                    <div style="background-color: #e7f3ff; border: 1px solid #b8daff; border-radius: 8px; padding: 20px; margin: 20px 0; text-align: center;">
                        <h3 style="color: #004085; margin-top: 0;">📸 Security Evidence Captured</h3>
                        <p><strong>Photo Evidence:</strong> {photo_filename}</p>
                        <p><strong>Capture Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                        <p style="color: #004085;"><strong>⚠️ Photo attached - 3-second optimized capture</strong></p>
                        <div style="background: linear-gradient(45deg, #007bff, #0056b3); color: white; padding: 10px; border-radius: 5px; margin: 10px 0;">
                            <strong>🛡️ OPTIMIZED STEALTH CAPTURE - LED AUTO-OFF AFTER 3 SECONDS</strong>
                        </div>
                    </div>
            """
        else:
            photo_section = f"""
                    <div style="background-color: #fff3cd; border: 1px solid #ffeaa7; border-radius: 8px; padding: 15px; margin: 20px 0; text-align: center;">
                        <h4 style="color: #856404; margin-top: 0;">📸 Security Camera Status</h4>
                        <p>Camera in cooldown period or unavailable</p>
                        <p style="color: #856404;">Next capture available after cooldown expires</p>
                    </div>
            """
        
        # Create complete HTML
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.6; background-color: #f8f9fa; margin: 0; padding: 20px; }}
                .container {{ max-width: 650px; margin: 0 auto; background-color: white; border-radius: 12px; overflow: hidden; box-shadow: 0 8px 25px rgba(0,0,0,0.15); }}
                .header {{ background: linear-gradient(135deg, {'#dc3545, #c82333' if is_escalated else '#fd7e14, #e55100' if is_burst else '#17a2b8, #138496'}); color: white; padding: 30px; text-align: center; }}
                .content {{ padding: 30px; }}
                .alert-box {{ background-color: {'#f8d7da' if is_escalated else '#fff3cd' if is_burst else '#d1ecf1'}; border: 1px solid {'#f5c6cb' if is_escalated else '#ffeaa7' if is_burst else '#bee5eb'}; border-radius: 8px; padding: 20px; margin: 20px 0; }}
                .info-table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
                .info-table th, .info-table td {{ padding: 12px; text-align: left; border-bottom: 1px solid #dee2e6; }}
                .info-table th {{ background-color: #f8f9fa; font-weight: bold; color: #495057; }}
                .threat-level {{ display: inline-block; padding: 5px 15px; border-radius: 20px; font-weight: bold; color: white; background: {'#dc3545' if is_escalated else '#fd7e14' if is_burst else '#28a745'}; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>{'🚨 CRITICAL SECURITY ALERT' if is_escalated else '⚠️ SECURITY BREACH DETECTED' if is_burst else '🔒 LOGIN FAILURE DETECTED'}</h1>
                    <p>Optimized Login Monitor - 3-Second Camera Operation</p>
                    <div class="threat-level">
                        {'CRITICAL THREAT' if is_escalated else 'HIGH THREAT' if is_burst else 'SECURITY EVENT'}
                    </div>
                </div>
                
                <div class="content">
                    {photo_section}
                    
                    <div class="alert-box">
                        <h3>🔍 Login Failure Details</h3>
                        <table class="info-table">
                            <tr><th>👤 Username</th><td>{username}</td></tr>
                            <tr><th>⏰ Time</th><td>{timestamp}</td></tr>
                            <tr><th>💻 Workstation</th><td>{workstation}</td></tr>
                            <tr><th>🌐 IP Address</th><td>{ip_address}</td></tr>
                            <tr><th>📊 User Attempts</th><td>{user_attempts}</td></tr>
                            <tr><th>🔢 Total Attempts</th><td>{total_attempts}</td></tr>
                        </table>
                    </div>
                    
                    <div class="alert-box">
                        <h3>🖥️ System Information</h3>
                        <table class="info-table">
                            <tr><th>🏠 Hostname</th><td>{system_info.get('hostname', 'Unknown')}</td></tr>
                            <tr><th>👤 Current User</th><td>{system_info.get('username', 'Unknown')}</td></tr>
                            <tr><th>🏢 Domain</th><td>{system_info.get('domain', 'Unknown')}</td></tr>
                            <tr><th>🌍 Location</th><td>{location}</td></tr>
                        </table>
                    </div>
                    
                    <div style="background-color: #d4edda; border: 1px solid #c3e6cb; border-radius: 8px; padding: 15px; margin: 20px 0;">
                        <h4 style="color: #155724; margin-top: 0;">⚡ Optimized Performance Features</h4>
                        <ul style="color: #155724;">
                            <li><strong>3-Second Camera Operation:</strong> Camera activates for exactly 3 seconds then automatically turns off</li>
                            <li><strong>LED Auto-Off:</strong> Camera LED is automatically disabled after capture</li>
                            <li><strong>30-Second Cooldown:</strong> Camera rests between activations to prevent overheating</li>
                            <li><strong>Separate Process:</strong> Login monitor runs independently to avoid slowing other components</li>
                            <li><strong>Multiple Frame Capture:</strong> Best quality frame selected from 3-second session</li>
                        </ul>
                    </div>
                </div>
                
                <div style="text-align: center; color: #6c757d; font-size: 12px; padding: 20px; background-color: #f8f9fa;">
                    Optimized Windows Login Security Monitor<br>
                    Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                </div>
            </div>
        </body>
        </html>
        """
        
        return html_content

    def save_alert_locally(self, event_details, photo_path):
        """Save alert information locally"""
        try:
            os.makedirs("alerts", exist_ok=True)
            
            alert_data = {
                'timestamp': datetime.now().isoformat(),
                'event_details': event_details,
                'photo_path': photo_path,
                'system_info': self.get_system_info(),
                'location': self.get_location_info(),
                'alert_type': 'login_failure',
                'camera_duration': self.camera_active_duration,
                'camera_cooldown': self.camera_cooldown
            }
            
            filename = f"alerts/login_alert_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(filename, 'w') as f:
                json.dump(alert_data, f, indent=2)
            
            print(f"[LOGIN-ALERT] 💾 Alert saved locally: {filename}")
            
        except Exception as e:
            print(f"[LOGIN-ALERT] ⚠️ Failed to save alert locally: {e}")

    def get_login_events(self):
        """Get recent failed login events from Windows Event Log"""
        try:
            print("[LOGIN-MONITOR] 🔍 Checking Windows Event Log for failed logins...")
            
            # Enhanced PowerShell command to get Event ID 4625 (failed logons)
            powershell_script = """
            Get-WinEvent -FilterHashtable @{LogName='Security'; ID=4625; StartTime=(Get-Date).AddMinutes(-5)} -MaxEvents 10 -ErrorAction SilentlyContinue | ForEach-Object {
                $event = $_
                $xml = [xml]$event.ToXml()
                
                # Extract relevant data from the event
                $targetUsername = ($xml.Event.EventData.Data | Where-Object {$_.Name -eq "TargetUserName"}).InnerText
                $targetDomain = ($xml.Event.EventData.Data | Where-Object {$_.Name -eq "TargetDomainName"}).InnerText
                $workstationName = ($xml.Event.EventData.Data | Where-Object {$_.Name -eq "WorkstationName"}).InnerText
                $ipAddress = ($xml.Event.EventData.Data | Where-Object {$_.Name -eq "IpAddress"}).InnerText
                $logonType = ($xml.Event.EventData.Data | Where-Object {$_.Name -eq "LogonType"}).InnerText
                $subStatus = ($xml.Event.EventData.Data | Where-Object {$_.Name -eq "SubStatus"}).InnerText
                
                # Focus on interactive logons (type 2, 10, 11)
                if ($logonType -eq "2" -or $logonType -eq "10" -or $logonType -eq "11") {
                    $eventData = @{
                        'TimeCreated' = $event.TimeCreated.ToString("yyyy-MM-ddTHH:mm:ss")
                        'TargetUsername' = $targetUsername
                        'TargetDomain' = $targetDomain
                        'WorkstationName' = $workstationName
                        'IpAddress' = $ipAddress
                        'LogonType' = $logonType
                        'SubStatus' = $subStatus
                        'EventId' = $event.Id
                    }
                    
                    $eventData | ConvertTo-Json -Compress
                }
            }
            """
            
            result = subprocess.run([
                'powershell', '-ExecutionPolicy', 'Bypass', '-Command', powershell_script
            ], capture_output=True, text=True, timeout=30)
            
            events = []
            if result.stdout:
                for line in result.stdout.strip().split('\n'):
                    if line.strip():
                        try:
                            event_data = json.loads(line.strip())
                            events.append(event_data)
                        except json.JSONDecodeError:
                            continue
            
            if events:
                print(f"[LOGIN-MONITOR] 📊 Found {len(events)} recent failed login attempts")
            else:
                print("[LOGIN-MONITOR] ✅ No recent failed login attempts found")
            
            return events
            
        except Exception as e:
            print(f"[LOGIN-MONITOR] ❌ Error retrieving login events: {e}")
            return []

    def process_login_events(self, events):
        """Process and analyze login events"""
        current_time = datetime.now()
        
        for event in events:
            try:
                event_time = datetime.fromisoformat(event['TimeCreated'])
                username = event.get('TargetUsername', 'Unknown')
                
                # Skip if this is a duplicate within cooldown period
                if (self.last_event_time and 
                    (current_time - self.last_event_time).total_seconds() < self.event_cooldown):
                    continue
                
                # Track user-specific attempts
                if username not in self.failed_attempts_by_user:
                    self.failed_attempts_by_user[username] = []
                
                self.failed_attempts_by_user[username].append(event_time)
                
                # Track recent attempts for burst detection
                self.recent_attempts.append({
                    'username': username,
                    'timestamp': event_time,
                    'event': event
                })
                
                # Clean old attempts (outside time window)
                cutoff_time = current_time - timedelta(seconds=self.burst_time_window)
                self.recent_attempts = [
                    attempt for attempt in self.recent_attempts 
                    if attempt['timestamp'] > cutoff_time
                ]
                
                # Clean user-specific old attempts
                for user in self.failed_attempts_by_user:
                    self.failed_attempts_by_user[user] = [
                        attempt for attempt in self.failed_attempts_by_user[user]
                        if attempt > cutoff_time
                    ]
                
                # Enhance event with attempt counts
                user_attempts = len(self.failed_attempts_by_user[username])
                total_recent = len(self.recent_attempts)
                
                event['user_attempt_count'] = user_attempts
                event['total_recent_attempts'] = total_recent
                
                print(f"[LOGIN-MONITOR] 🚨 Failed login detected:")
                print(f"   👤 User: {username}")
                print(f"   ⏰ Time: {event['TimeCreated']}")
                print(f"   💻 Workstation: {event.get('WorkstationName', 'Unknown')}")
                print(f"   📊 User attempts: {user_attempts}")
                print(f"   🔢 Total recent: {total_recent}")
                
                # Send immediate alert
                self.send_intrusion_alert(event)
                
                # Block user if escalation threshold reached
                if self.security_manager and user_attempts >= self.escalation_threshold:
                    try:
                        self.security_manager.block_user(username, f"Exceeded {self.escalation_threshold} failed login attempts")
                        print(f"[LOGIN-MONITOR] 🚫 User '{username}' blocked after {user_attempts} attempts")
                    except Exception as block_error:
                        print(f"[LOGIN-MONITOR] ⚠️ Failed to block user: {block_error}")
                
                self.last_event_time = current_time
                self.failed_attempts_count += 1
                
            except Exception as e:
                print(f"[LOGIN-MONITOR] ⚠️ Error processing event: {e}")
                continue

    def monitor_login_failures_realtime(self):
        """Fast polling for near real-time login failure detection (no admin required)"""
        print("[LOGIN-MONITOR] 🚀 Starting FAST REAL-TIME login failure monitoring...")
        print("[LOGIN-MONITOR] ⚡ Using optimized 1-second polling for instant detection...")
        print(f"[LOGIN-MONITOR] ⏲️ Camera settings: {self.camera_active_duration}s active, {self.camera_cooldown}s cooldown")
        
        # Store last processed event time to avoid duplicates
        last_processed_time = datetime.now() - timedelta(minutes=1)
        
        # PowerShell script for fast event polling
        realtime_script = f"""
        $LastProcessedTime = (Get-Date).AddMinutes(-1)
        $CheckInterval = 1  # Check every 1 second for near real-time detection
        
        Write-Output "MONITOR_STARTED: Fast real-time login failure monitoring active (1-second polling)"
        Write-Output "INFO: Monitoring Event ID 4625 for interactive login failures (types 2, 10, 11)"
        
        while ($true) {{
            try {{
                # Check for new events since last check
                $NewEvents = Get-WinEvent -FilterHashtable @{{LogName='Security'; ID=4625; StartTime=$LastProcessedTime}} -MaxEvents 10 -ErrorAction SilentlyContinue
                
                if ($NewEvents) {{
                    foreach ($Event in $NewEvents) {{
                        $xml = [xml]$Event.ToXml()
                        $logonType = ($xml.Event.EventData.Data | Where-Object {{$_.Name -eq "LogonType"}}).InnerText
                        
                        # Focus on interactive logons (type 2, 10, 11) - actual login screen attempts
                        if ($logonType -eq "2" -or $logonType -eq "10" -or $logonType -eq "11") {{
                            $targetUsername = ($xml.Event.EventData.Data | Where-Object {{$_.Name -eq "TargetUserName"}}).InnerText
                            $targetDomain = ($xml.Event.EventData.Data | Where-Object {{$_.Name -eq "TargetDomainName"}}).InnerText
                            $workstationName = ($xml.Event.EventData.Data | Where-Object {{$_.Name -eq "WorkstationName"}}).InnerText
                            $ipAddress = ($xml.Event.EventData.Data | Where-Object {{$_.Name -eq "IpAddress"}}).InnerText
                            $subStatus = ($xml.Event.EventData.Data | Where-Object {{$_.Name -eq "SubStatus"}}).InnerText
                            
                            $eventData = @{{
                                'TimeCreated' = $Event.TimeCreated.ToString("yyyy-MM-ddTHH:mm:ss")
                                'TargetUsername' = $targetUsername
                                'TargetDomain' = $targetDomain
                                'WorkstationName' = $workstationName
                                'IpAddress' = $ipAddress
                                'LogonType' = $logonType
                                'SubStatus' = $subStatus
                                'EventId' = $Event.Id
                                'RealTime' = $true
                            }}
                            
                            # Output the event data immediately
                            "FAILED_LOGIN_EVENT:" + ($eventData | ConvertTo-Json -Compress)
                            
                            # Update last processed time
                            $LastProcessedTime = $Event.TimeCreated
                        }}
                    }}
                }}
                
                # Update last processed time to now if no events found
                if (-not $NewEvents) {{
                    $LastProcessedTime = (Get-Date).AddSeconds(-2)  # Small overlap to avoid missing events
                }}
                
                # Wait 1 second before next check for near real-time detection
                Start-Sleep -Seconds $CheckInterval
                
            }} catch {{
                Write-Output "ERROR: $($_.Exception.Message)"
                Start-Sleep -Seconds 5  # Wait longer on error
            }}
        }}
        """
        
        try:
            # Start PowerShell process for real-time monitoring
            self.powershell_process = subprocess.Popen([
                'powershell', '-ExecutionPolicy', 'Bypass', '-Command', realtime_script
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1, universal_newlines=True)
            
            print("[LOGIN-MONITOR] ✅ Fast real-time monitoring established (1-second polling)")
            print("[LOGIN-MONITOR] 🎯 Monitoring for Event ID 4625 (Failed Logon) with 1-second checks...")
            print("[LOGIN-MONITOR] 🖥️ Focusing on interactive login attempts (types 2, 10, 11)")
            
            # Read output in real-time
            while True:
                try:
                    output = self.powershell_process.stdout.readline()
                    if output:
                        output = output.strip()
                        if output.startswith("FAILED_LOGIN_EVENT:"):
                            # Parse and process the event immediately
                            event_json = output.replace("FAILED_LOGIN_EVENT:", "")
                            try:
                                event_data = json.loads(event_json)
                                print(f"[LOGIN-MONITOR] 🚨 FAST REAL-TIME LOGIN FAILURE DETECTED!")
                                print(f"[LOGIN-MONITOR] 👤 User: {event_data.get('TargetUsername', 'Unknown')}")
                                print(f"[LOGIN-MONITOR] 🕒 Time: {event_data.get('TimeCreated', 'Unknown')}")
                                print(f"[LOGIN-MONITOR] 💻 Type: {event_data.get('LogonType', 'Unknown')}")
                                print(f"[LOGIN-MONITOR] ⚡ Detection Delay: <1 second!")
                                
                                # Process the event immediately
                                self.process_login_events([event_data])
                                
                            except json.JSONDecodeError as e:
                                print(f"[LOGIN-MONITOR] ⚠️ Failed to parse event: {e}")
                        
                        elif output.startswith("MONITOR_STARTED:"):
                            print(f"[LOGIN-MONITOR] ✅ {output}")
                        elif output.startswith("INFO:"):
                            print(f"[LOGIN-MONITOR] ℹ️ {output}")
                        elif output.startswith("ERROR:"):
                            print(f"[LOGIN-MONITOR] ❌ {output}")
                        elif output.startswith("MONITOR_STOPPED:"):
                            print(f"[LOGIN-MONITOR] ⚠️ {output}")
                            break
                    
                    # Check if process ended
                    if self.powershell_process.poll() is not None:
                        print("[LOGIN-MONITOR] ⚠️ PowerShell monitoring process ended")
                        break
                        
                except KeyboardInterrupt:
                    print("\n[LOGIN-MONITOR] � Monitoring stopped by user")
                    break
                except Exception as e:
                    print(f"[LOGIN-MONITOR] ⚠️ Monitoring error: {e}")
                    time.sleep(5)
                    
        except Exception as e:
            print(f"[LOGIN-MONITOR] ❌ Failed to start fast real-time monitoring: {e}")
            print("[LOGIN-MONITOR] 🔄 Falling back to standard polling mode...")
            self.monitor_login_failures_polling()
        finally:
            # Cleanup PowerShell process
            if hasattr(self, 'powershell_process') and self.powershell_process:
                try:
                    self.powershell_process.terminate()
                    self.powershell_process.wait(timeout=5)
                except:
                    try:
                        self.powershell_process.kill()
                    except:
                        pass
            print("[LOGIN-MONITOR] 👋 Fast real-time login monitor shutdown complete")

    def monitor_login_failures_polling(self):
        """Fallback polling method for login failures"""
        print("[LOGIN-MONITOR] 🔄 Starting polling-based login failure monitoring...")
        print(f"[LOGIN-MONITOR] ⏲️ Camera settings: {self.camera_active_duration}s active, {self.camera_cooldown}s cooldown")
        
        try:
            while True:
                try:
                    # Get recent login events
                    events = self.get_login_events()
                    
                    if events:
                        # Process events
                        self.process_login_events(events)
                    
                    # Sleep for 5 seconds before next check (slightly longer for fallback)
                    time.sleep(5)
                    
                except KeyboardInterrupt:
                    print("\n[LOGIN-MONITOR] 🛑 Monitoring stopped by user")
                    break
                except Exception as e:
                    print(f"[LOGIN-MONITOR] ⚠️ Monitoring error: {e}")
                    time.sleep(10)  # Wait longer on error
                    
        except Exception as e:
            print(f"[LOGIN-MONITOR] ❌ Critical monitoring error: {e}")
        finally:
            print("[LOGIN-MONITOR] 👋 Polling login monitor shutdown complete")

    def monitor_login_failures(self):
        """Main monitoring method - tries real-time first, falls back to polling"""
        try:
            # Try real-time monitoring first
            self.monitor_login_failures_realtime()
        except Exception as e:
            print(f"[LOGIN-MONITOR] ⚠️ Real-time monitoring failed: {e}")
            print("[LOGIN-MONITOR] 🔄 Falling back to polling mode...")
            self.monitor_login_failures_polling()

def main():
    """Main function to run the login monitor"""
    print("=" * 60)
    print("🔒 FAST REAL-TIME WINDOWS LOGIN MONITOR")
    print("=" * 60)
    print("📋 Features:")
    print("   • FAST 1-second polling for near real-time detection (no admin required!)")
    print("   • 3-second camera operation with auto LED-off")
    print("   • 30-second camera cooldown between activations") 
    print("   • Independent process (won't slow other components)")
    print("   • Event ID 4625 monitoring with <1 second detection delay")
    print("   • Immediate email alerts with photo evidence")
    print("   • Focuses on interactive login attempts (types 2, 10, 11)")
    print("   • User blocking after multiple failed attempts")
    print("   • Fallback to standard polling if fast polling fails")
    print("   • Optimized performance and resource usage")
    print("   • No elevated privileges required!")
    print("=" * 60)
    
    try:
        # Initialize and start login monitor
        monitor = WindowsLoginMonitor()
        monitor.monitor_login_failures()
        
    except KeyboardInterrupt:
        print("\n🛑 Login monitor stopped by user")
    except Exception as e:
        print(f"\n❌ Login monitor error: {e}")
    finally:
        print("👋 Login monitor shutdown complete")

if __name__ == "__main__":
    main()
