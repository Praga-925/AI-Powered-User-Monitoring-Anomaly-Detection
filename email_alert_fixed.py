#!/usr/bin/env python3
"""
📧 CLEAN EMAIL ALERT SYSTEM (NO CAMERA)
Enhanced Email Notifications for Anomaly Detection
"""

import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
import socket

# Email configuration using environment variables for security
YOUR_EMAIL = os.getenv('EMAIL_USER', "praga.jv@gmail.com")
TO_EMAIL = os.getenv('EMAIL_RECEIVER', "praga.jv@gmail.com") 
APP_PASSWORD = os.getenv('EMAIL_PASS', "yvpqatrafnzwxoie")  # USE GOOGLE APP PASSWORD (16-digit)

print(f"[EMAIL-CONFIG] Using email: {YOUR_EMAIL}")
print(f"[EMAIL-CONFIG] Sending to: {TO_EMAIL}")
print(f"[EMAIL-CONFIG] Password configured: {'Yes' if APP_PASSWORD else 'No'}")
print("[EMAIL-CONFIG] ⚠️ Make sure EMAIL_PASS is a Google App Password (16-digit from Google Account → Security → App Passwords)")

def get_system_info():
    """Get basic system information without camera dependencies"""
    try:
        hostname = socket.gethostname()
        ip_address = socket.gethostbyname(hostname)
        return {
            'hostname': hostname,
            'ip_address': ip_address,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    except Exception as e:
        return {
            'hostname': 'Unknown',
            'ip_address': 'Unknown',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'error': str(e)
        }

def send_threat_alert(threat_details):
    """Send detailed threat alert - NO CAMERA"""
    try:
        # Get system info without external dependencies
        system_info = get_system_info()
        ngrok_url = "http://localhost:5000"  # Default dashboard URL
        
        # Setup email structure
        msg = MIMEMultipart("alternative")
        msg["Subject"] = "🚨 SECURITY THREAT DETECTED - Clean System Alert"
        msg["From"] = YOUR_EMAIL
        msg["To"] = TO_EMAIL

        # Create clean email body without camera references
        threat_summary = ""
        total_threats = 0
        
        if isinstance(threat_details, dict):
            for category, threats in threat_details.items():
                if threats:
                    threat_summary += f"\n🚨 {category.upper().replace('_', ' ')}:\n"
                    for threat in threats:
                        if isinstance(threat, dict):
                            threat_summary += f"  • {threat.get('name', 'Unknown')}: {threat.get('reason', 'No reason')}\n"
                            total_threats += 1
                        else:
                            threat_summary += f"  • {threat}\n"
                            total_threats += 1
        elif isinstance(threat_details, list):
            threat_summary = "\n🚨 DETECTED THREATS:\n"
            for threat in threat_details:
                if isinstance(threat, dict):
                    threat_summary += f"  • {threat.get('type', 'Unknown')}: {threat.get('value', 'No details')}\n"
                    total_threats += 1
                else:
                    threat_summary += f"  • {threat}\n"
                    total_threats += 1
        
        # Calculate threat level
        threat_level = calculate_threat_level(threat_details)
        
        # Create email body
        email_body = f"""
🛡️ CLEAN ANOMALY DETECTION SYSTEM ALERT

📅 Detection Time: {system_info['timestamp']}
🖥️ System: {system_info['hostname']} ({system_info['ip_address']})
🔗 Dashboard: {ngrok_url}
⚠️ Threat Level: {threat_level}
📊 Total Threats: {total_threats}

{threat_summary}

📋 SYSTEM STATUS:
• Clean System: ✅ NO camera/image capture
• Email Alerts: ✅ Active
• Monitoring: ✅ Process-based detection
• Dashboard: ✅ Available at {ngrok_url}

📊 RECOMMENDED ACTIONS:
• Check the dashboard for detailed information
• Review system processes for suspicious activity
• Monitor system performance metrics
• Take appropriate security measures if needed

This is an automated alert from your Clean Anomaly Detection System.
No camera or image data was collected in this detection.

Best regards,
Clean Anomaly Detection System
        """
        
        # Attach the email body
        msg.attach(MIMEText(email_body, "plain"))
        
        # Send email
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(YOUR_EMAIL, APP_PASSWORD)
            server.sendmail(YOUR_EMAIL, TO_EMAIL, msg.as_string())
            print(f"[EMAIL] ✅ Threat alert sent successfully to {TO_EMAIL}")
            print(f"[EMAIL] 📧 Subject: {msg['Subject']}")
            print(f"[EMAIL] 📊 Threats detected: {total_threats}")
            return True
            
    except Exception as e:
        print(f"[EMAIL] ❌ Failed to send threat alert: {e}")
        return False

def calculate_threat_level(threat_details):
    """Calculate overall threat level based on detected threats"""
    if not threat_details:
        return "NONE"
    
    high_risk_count = 0
    medium_risk_count = 0
    
    if isinstance(threat_details, dict):
        for category, threats in threat_details.items():
            if threats:
                for threat in threats:
                    if isinstance(threat, dict):
                        risk = threat.get('risk', '').lower()
                        if 'high' in risk:
                            high_risk_count += 1
                        elif 'medium' in risk:
                            medium_risk_count += 1
    elif isinstance(threat_details, list):
        for threat in threat_details:
            if isinstance(threat, dict):
                risk = threat.get('risk', '').lower()
                if 'high' in risk:
                    high_risk_count += 1
                elif 'medium' in risk:
                    medium_risk_count += 1
    
    if high_risk_count > 0:
        return "HIGH"
    elif medium_risk_count > 2:
        return "MEDIUM-HIGH"
    elif medium_risk_count > 0:
        return "MEDIUM"
    else:
        return "LOW"

def test_email_configuration():
    """Test Gmail SMTP connection"""
    try:
        print("[EMAIL-TEST] 🧪 Testing Gmail SMTP connection...")
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(YOUR_EMAIL, APP_PASSWORD)
            print("[EMAIL-TEST] ✅ Gmail SMTP connection successful!")
            return True
    except Exception as e:
        print(f"[EMAIL-TEST] ❌ Gmail SMTP failed: {e}")
        print("[EMAIL-TEST] 💡 SOLUTION:")
        print("   1. Go to Google Account → Security → App Passwords")
        print("   2. Generate new app password for 'Mail'")
        print("   3. Set environment variable: EMAIL_PASS=your_16_digit_password")
        return False

def send_alert():
    """Legacy function for backward compatibility"""
    # Basic alert without detailed threat analysis
    threat_details = {
        'suspicious_apps': [],
        'high_resource_apps': [],
        'new_suspicious_apps': [],
        'malicious_behaviors': []
    }
    return send_threat_alert(threat_details)

# Trigger function
if __name__ == "__main__":
    print("📧 TESTING CLEAN EMAIL ALERT SYSTEM")
    print("=" * 50)
    
    # Test email configuration
    if test_email_configuration():
        print("✅ Email configuration working!")
        
        # Send test alert
        test_threats = [
            {'type': 'High CPU Usage', 'value': '85%', 'risk': 'Medium'},
            {'type': 'Suspicious Process', 'value': 'unknown.exe', 'risk': 'High'}
        ]
        
        print("📧 Sending test threat alert...")
        if send_threat_alert(test_threats):
            print("✅ Test email sent successfully!")
        else:
            print("❌ Test email failed!")
    else:
        print("❌ Email configuration failed!")
