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

def get_location_info():
    """Get device location information"""
    try:
        # Import location function from utils
        from utils import get_detailed_location_info
        location_data = get_detailed_location_info()
        
        # Format location string
        if location_data and 'city' in location_data:
            location_parts = []
            if location_data.get('city') and location_data['city'] != 'Unknown':
                location_parts.append(location_data['city'])
            if location_data.get('region') and location_data['region'] != 'Unknown':
                location_parts.append(location_data['region'])
            if location_data.get('country') and location_data['country'] != 'Unknown':
                location_parts.append(location_data['country'])
            
            if location_parts:
                location_str = ", ".join(location_parts)
                
                # Add coordinates if available
                if location_data.get('latitude') and location_data.get('longitude'):
                    lat = location_data['latitude']
                    lon = location_data['longitude']
                    if lat != 0 and lon != 0:
                        location_str += f" ({lat:.4f}, {lon:.4f})"
                
                return location_str
        
        return "Location unavailable"
    except Exception as e:
        print(f"[EMAIL] ⚠️ Could not get location: {e}")
        return "Location unavailable"

def get_system_info():
    """Get basic system information with location"""
    try:
        hostname = socket.gethostname()
        ip_address = socket.gethostbyname(hostname)
        location = get_location_info()
        
        return {
            'hostname': hostname,
            'ip_address': ip_address,
            'location': location,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    except Exception as e:
        return {
            'hostname': 'Unknown',
            'ip_address': 'Unknown',
            'location': 'Unknown',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'error': str(e)
        }

def send_threat_alert(threat_details, ngrok_url=None):
    """Send detailed threat alert using HTML template with location and working action buttons"""
    try:
        # Get ngrok URL if not provided
        if ngrok_url is None:
            try:
                from utils import get_ngrok_url
                ngrok_url = get_ngrok_url()
                print(f"[EMAIL] 🌐 Using ngrok URL: {ngrok_url}")
            except Exception as e:
                print(f"[EMAIL] ⚠️ Could not get ngrok URL: {e}")
                ngrok_url = "http://localhost:5000"
        
        # Get system info with location
        system_info = get_system_info()
        
        # Setup email structure
        msg = MIMEMultipart("alternative")
        msg["Subject"] = "🚨 SECURITY THREAT DETECTED - Clean System Alert"
        msg["From"] = YOUR_EMAIL
        msg["To"] = TO_EMAIL

        # Format running apps for email as HTML table rows
        apps_table_rows = ""
        if isinstance(threat_details, dict):
            # Get suspicious apps
            if 'suspicious_apps' in threat_details and threat_details['suspicious_apps']:
                for threat in threat_details['suspicious_apps']:
                    if isinstance(threat, dict):
                        threat_name = threat.get('name', 'Unknown')
                        threat_reason = threat.get('reason', 'No reason provided')
                        threat_risk = threat.get('risk_level', 'UNKNOWN')
                        threat_pid = threat.get('pid', 'N/A')
                        risk_class = 'risk-high' if threat_risk == 'HIGH' else 'risk-medium'
                        apps_table_rows += f"""
                        <tr>
                            <td>{threat_name}</td>
                            <td><span class="{risk_class}">{threat_risk}</span></td>
                            <td>{threat_reason}</td>
                            <td>{threat_pid}</td>
                        </tr>
                        """
            
            # If no suspicious apps, add a placeholder row
            if not apps_table_rows:
                apps_table_rows = """
                        <tr>
                            <td colspan="4" style="text-align: center; color: #b0b0b0;">No suspicious applications detected</td>
                        </tr>
                """
        elif isinstance(threat_details, list):
            # Handle list format
            for threat in threat_details:
                if isinstance(threat, dict):
                    threat_name = threat.get('name', threat.get('type', 'Unknown'))
                    apps_table_rows += f"""
                        <tr>
                            <td>{threat_name}</td>
                            <td><span class="risk-high">HIGH</span></td>
                            <td>{threat.get('reason', threat.get('value', 'No details'))}</td>
                            <td>N/A</td>
                        </tr>
                    """
        
        # If still empty, add placeholder
        if not apps_table_rows:
            apps_table_rows = """
                        <tr>
                            <td colspan="4" style="text-align: center; color: #b0b0b0;">System check detected anomalies</td>
                        </tr>
            """
        
        # Load HTML template from file
        template_path = os.path.join(os.path.dirname(__file__), 'templates', 'alert_email.html')
        
        if os.path.exists(template_path):
            print(f"[EMAIL] 📧 Using email template: {template_path}")
            with open(template_path, 'r', encoding='utf-8') as f:
                html_body = f.read()
            
            # Replace placeholders in template
            html_body = html_body.replace('{{TIMESTAMP}}', system_info['timestamp'])
            html_body = html_body.replace('{{IP}}', system_info['ip_address'])
            html_body = html_body.replace('{{LOC}}', system_info.get('location', 'Unknown'))
            html_body = html_body.replace('{{APPS}}', apps_table_rows)
            html_body = html_body.replace('{{NGROK_URL}}', ngrok_url)
            
            print(f"[EMAIL] ✅ Template loaded and populated successfully")
        else:
            print(f"[EMAIL] ⚠️ Template not found at {template_path}, using simple fallback")
            # Simple fallback HTML
            html_body = f"""
            <html>
            <body style="font-family: Arial, sans-serif; background-color: #1a1a1a; color: #e0e0e0;">
                <div style="max-width: 600px; margin: 0 auto; background-color: #2d2d2d; padding: 20px; border-radius: 12px;">
                    <h2 style="color: #dc3545;">� Security Alert</h2>
                    <p><b>Time:</b> {system_info['timestamp']}</p>
                    <p><b>IP:</b> {system_info['ip_address']}</p>
                    <p><b>Location:</b> {system_info.get('location', 'Unknown')}</p>
                    <div style="margin: 20px 0;">
                        <a href="{ngrok_url}/continue" style="display: inline-block; padding: 12px 30px; margin: 8px; background: #28a745; color: white; text-decoration: none; border-radius: 8px; font-weight: 600;">✅ Continue Monitoring</a>
                        <a href="{ngrok_url}/shutdown" style="display: inline-block; padding: 12px 30px; margin: 8px; background: #dc3545; color: white; text-decoration: none; border-radius: 8px; font-weight: 600;">� Shutdown</a>
                        <a href="{ngrok_url}/dashboard" style="display: inline-block; padding: 12px 30px; margin: 8px; background: #4ecdc4; color: #1a1a1a; text-decoration: none; border-radius: 8px; font-weight: 600;">📊 Dashboard</a>
                    </div>
                </div>
            </body>
            </html>
            """
        
        # Create plain text version as fallback
        plain_text = f"""
🛡️ CLEAN ANOMALY DETECTION SYSTEM ALERT

📅 Detection Time: {system_info['timestamp']}
🖥️ System: {system_info['hostname']} ({system_info['ip_address']})
📍 Location: {system_info.get('location', 'Unknown')}
🔗 Dashboard: {ngrok_url}

📋 SYSTEM STATUS:
• Clean System: ✅ NO camera/image capture
• Email Alerts: ✅ Active
• Monitoring: ✅ Process-based detection
• Dashboard: ✅ Available at {ngrok_url}

🎯 ACTION BUTTONS:
✅ Continue Monitoring (False Alarm): {ngrok_url}/continue
❌ Emergency Shutdown: {ngrok_url}/shutdown
📊 View Dashboard: {ngrok_url}/dashboard

This is an automated alert from your Clean Anomaly Detection System.
No camera or image data was collected in this detection.

Best regards,
Clean Anomaly Detection System
        """
        
        # Attach both plain text and HTML versions
        part1 = MIMEText(plain_text, "plain")
        part2 = MIMEText(html_body, "html")
        
        msg.attach(part1)
        msg.attach(part2)
        
        # Send email
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(YOUR_EMAIL, APP_PASSWORD)
            server.sendmail(YOUR_EMAIL, TO_EMAIL, msg.as_string())
            print(f"[EMAIL] ✅ Threat alert sent successfully to {TO_EMAIL}")
            print(f"[EMAIL] 📧 Subject: {msg['Subject']}")
            print(f"[EMAIL]  Location: {system_info.get('location', 'Unknown')}")
            print(f"[EMAIL] 🔗 Dashboard URL: {ngrok_url}")
            return True
            
    except Exception as e:
        print(f"[EMAIL] ❌ Failed to send threat alert: {e}")
        import traceback
        traceback.print_exc()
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
