#!/usr/bin/env python3
"""
📧 CLEAN EMAIL ALERT SYSTEM (NO CAMERA)
Enhanced Email Notifications for Anomaly Detection
"""

import os
import smtplib
import socket
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import json
import csv
import io

# Email configuration with environment variables
EMAIL_USER = os.getenv('EMAIL_USER', "praga.jv@gmail.com")
EMAIL_PASS = os.getenv('EMAIL_PASS', "yvpqatrafnzwxoie")
EMAIL_RECEIVER = os.getenv('EMAIL_RECEIVER', "praga.jv@gmail.com")

def get_system_info():
    """Get basic system information without camera"""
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

def get_location_info():
    """Get location information (basic implementation)"""
    try:
        # You can integrate with IP geolocation API here
        hostname = socket.gethostname()
        return f"{hostname} - Location tracking disabled for privacy"
    except:
        return "Unknown Location"

def determine_threat_level(threat_data):
    """Determine overall threat level based on detected threats"""
    if not threat_data or not isinstance(threat_data, dict):
        return '<span style="color: #28a745;">🟢 LOW</span>'
    
    total_threats = 0
    critical_count = 0
    
    for category, threats in threat_data.items():
        if threats and isinstance(threats, list):
            total_threats += len(threats)
            # Count critical threats
            for threat in threats:
                if isinstance(threat, dict):
                    risk = threat.get('risk_level', '').upper()
                    if risk in ['CRITICAL', 'HIGH']:
                        critical_count += 1
    
    if critical_count > 2 or total_threats > 10:
        return '<span style="color: #dc3545;">🔴 CRITICAL</span>'
    elif critical_count > 0 or total_threats > 5:
        return '<span style="color: #fd7e14;">🟡 HIGH</span>'
    elif total_threats > 0:
        return '<span style="color: #ffc107;">🟠 MEDIUM</span>'
    else:
        return '<span style="color: #28a745;">🟢 LOW</span>'

def create_threat_table(threats, table_type):
    """Create HTML table for threat data"""
    if not threats:
        return f'<p style="color: #6c757d; font-style: italic;">No {table_type} threats detected</p>'
    
    # Table header based on type
    if table_type == 'suspicious':
        headers = ['Application Name', 'Risk Level', 'Reason', 'Process ID']
    elif table_type == 'resource':
        headers = ['Application', 'CPU %', 'Memory %', 'Risk Level']
    elif table_type == 'malicious':
        headers = ['Application', 'Suspicious Behavior', 'Details', 'Risk Level']
    else:
        headers = ['Application Name', 'Status', 'Details', 'Risk Level']
    
    table_html = '''
    <table style="width: 100%; border-collapse: collapse; margin: 15px 0;">
        <thead>
            <tr style="background-color: #f8f9fa;">
    '''
    
    for header in headers:
        table_html += f'<th style="padding: 12px; text-align: left; border: 1px solid #dee2e6; font-weight: bold;">{header}</th>'
    
    table_html += '</tr></thead><tbody>'
    
    # Add threat rows
    for i, threat in enumerate(threats):
        row_color = '#ffffff' if i % 2 == 0 else '#f8f9fa'
        table_html += f'<tr style="background-color: {row_color};">'
        
        if isinstance(threat, dict):
            if table_type == 'suspicious':
                table_html += f'<td style="padding: 12px; border: 1px solid #dee2e6;">{threat.get("name", "Unknown")}</td>'
                risk_level = threat.get('risk_level', 'MEDIUM').upper()
                risk_color = get_risk_color(risk_level)
                table_html += f'<td style="padding: 12px; border: 1px solid #dee2e6; color: {risk_color}; font-weight: bold;">{risk_level}</td>'
                table_html += f'<td style="padding: 12px; border: 1px solid #dee2e6;">{threat.get("reason", "No reason provided")}</td>'
                table_html += f'<td style="padding: 12px; border: 1px solid #dee2e6;">{threat.get("pid", "N/A")}</td>'
            
            elif table_type == 'resource':
                table_html += f'<td style="padding: 12px; border: 1px solid #dee2e6;">{threat.get("name", "Unknown")}</td>'
                table_html += f'<td style="padding: 12px; border: 1px solid #dee2e6;">{threat.get("cpu_percent", "N/A")}%</td>'
                table_html += f'<td style="padding: 12px; border: 1px solid #dee2e6;">{threat.get("memory_percent", "N/A")}%</td>'
                risk_level = threat.get('risk_level', 'MEDIUM').upper()
                risk_color = get_risk_color(risk_level)
                table_html += f'<td style="padding: 12px; border: 1px solid #dee2e6; color: {risk_color}; font-weight: bold;">{risk_level}</td>'
            
            elif table_type == 'malicious':
                table_html += f'<td style="padding: 12px; border: 1px solid #dee2e6;">{threat.get("name", "Unknown")}</td>'
                table_html += f'<td style="padding: 12px; border: 1px solid #dee2e6;">{threat.get("behavior", "Unknown behavior")}</td>'
                table_html += f'<td style="padding: 12px; border: 1px solid #dee2e6;">{threat.get("details", "No details")}</td>'
                risk_level = threat.get('risk_level', 'MEDIUM').upper()
                risk_color = get_risk_color(risk_level)
                table_html += f'<td style="padding: 12px; border: 1px solid #dee2e6; color: {risk_color}; font-weight: bold;">{risk_level}</td>'
            
            else:  # default/new
                table_html += f'<td style="padding: 12px; border: 1px solid #dee2e6;">{threat.get("name", "Unknown")}</td>'
                table_html += f'<td style="padding: 12px; border: 1px solid #dee2e6;">{threat.get("status", "Detected")}</td>'
                table_html += f'<td style="padding: 12px; border: 1px solid #dee2e6;">{threat.get("details", "No details")}</td>'
                risk_level = threat.get('risk_level', 'MEDIUM').upper()
                risk_color = get_risk_color(risk_level)
                table_html += f'<td style="padding: 12px; border: 1px solid #dee2e6; color: {risk_color}; font-weight: bold;">{risk_level}</td>'
        else:
            # Handle simple string threats
            table_html += f'<td style="padding: 12px; border: 1px solid #dee2e6;" colspan="{len(headers)}">{str(threat)}</td>'
        
        table_html += '</tr>'
    
    table_html += '</tbody></table>'
    return table_html

def get_risk_color(risk_level):
    """Get color for risk level"""
    risk_colors = {
        'CRITICAL': '#dc3545',
        'HIGH': '#fd7e14', 
        'MEDIUM': '#ffc107',
        'LOW': '#28a745'
    }
    return risk_colors.get(risk_level.upper(), '#6c757d')

def create_embedded_threat_template():
    """Embedded HTML template as fallback"""
    return '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Security Threat Alert</title>
</head>
<body style="font-family: Arial, sans-serif; line-height: 1.6; margin: 0; padding: 20px; background-color: #f8f9fa;">
    <div style="max-width: 800px; margin: 0 auto; background-color: white; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
        
        <!-- Header -->
        <div style="background: linear-gradient(135deg, #dc3545, #c82333); color: white; padding: 30px; border-radius: 10px 10px 0 0; text-align: center;">
            <h1 style="margin: 0; font-size: 24px;">🚨 SECURITY THREAT DETECTED</h1>
            <p style="margin: 10px 0 0 0; font-size: 16px; opacity: 0.9;">Immediate attention required for your system security</p>
        </div>

        <!-- System Information -->
        <div style="padding: 30px;">
            <div style="background-color: #f8f9fa; padding: 20px; border-radius: 8px; margin-bottom: 30px;">
                <h3 style="margin-top: 0; color: #333;">📍 System Information</h3>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr>
                        <td style="padding: 8px; font-weight: bold; width: 30%;">Timestamp:</td>
                        <td style="padding: 8px;">{{TIMESTAMP}}</td>
                    </tr>
                    <tr style="background-color: #ffffff;">
                        <td style="padding: 8px; font-weight: bold;">IP Address:</td>
                        <td style="padding: 8px;">{{IP}}</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px; font-weight: bold;">Location:</td>
                        <td style="padding: 8px;">{{LOCATION}}</td>
                    </tr>
                    <tr style="background-color: #ffffff;">
                        <td style="padding: 8px; font-weight: bold;">Threat Level:</td>
                        <td style="padding: 8px; font-size: 18px; font-weight: bold;">{{THREAT_LEVEL}}</td>
                    </tr>
                </table>
            </div>

            <!-- Suspicious Applications -->
            <div style="margin-bottom: 30px;">
                <h3 style="color: #dc3545; border-bottom: 2px solid #dc3545; padding-bottom: 10px;">
                    🦠 Suspicious Applications Detected
                </h3>
                {{SUSPICIOUS_APPS_TABLE}}
            </div>

            <!-- High Resource Usage -->
            <div style="margin-bottom: 30px;">
                <h3 style="color: #fd7e14; border-bottom: 2px solid #fd7e14; padding-bottom: 10px;">
                    ⚡ High Resource Usage Detected
                </h3>
                {{HIGH_RESOURCE_TABLE}}
            </div>

            <!-- New Suspicious Applications -->
            <div style="margin-bottom: 30px;">
                <h3 style="color: #ffc107; border-bottom: 2px solid #ffc107; padding-bottom: 10px;">
                    🆕 New Suspicious Applications
                </h3>
                {{NEW_SUSPICIOUS_TABLE}}
            </div>

            <!-- Malicious Behaviors -->
            <div style="margin-bottom: 30px;">
                <h3 style="color: #6f42c1; border-bottom: 2px solid #6f42c1; padding-bottom: 10px;">
                    ⚠️ Malicious Behaviors Detected
                </h3>
                {{MALICIOUS_BEHAVIORS_TABLE}}
            </div>

            <!-- Response Actions -->
            <div style="text-align: center; margin-bottom: 30px;">
                <h3 style="color: #333; margin-bottom: 20px;">🎯 Take Immediate Action</h3>
                
                <a href="{{NGROK_URL}}/continue" 
                   style="display: inline-block; padding: 15px 30px; background-color: #28a745; color: white; text-decoration: none; border-radius: 8px; margin: 10px; font-weight: bold; font-size: 16px;">
                    ✅ Continue Monitoring (False Alarm)
                </a>

                <a href="{{NGROK_URL}}/shutdown" 
                   style="display: inline-block; padding: 15px 30px; background-color: #dc3545; color: white; text-decoration: none; border-radius: 8px; margin: 10px; font-weight: bold; font-size: 16px;">
                    🚨 Emergency Shutdown System
                </a>
            </div>

            <!-- Dashboard Access -->
            <div style="text-align: center; margin: 25px 0; padding: 15px; background-color: #e9ecef; border-radius: 5px;">
                <h4 style="margin: 0 0 10px 0; color: #495057;">📊 Monitor Live Activity</h4>
                <a href="{{NGROK_URL}}/dashboard" 
                   style="padding: 10px 20px; background-color: #007bff; color: white; text-decoration: none; border-radius: 5px; display: inline-block; font-weight: bold; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                    View Real-time Dashboard
                </a>
            </div>
        </div>
    </div>
</body>
</html>
    '''
    """Test Gmail SMTP connection"""
    try:
        print("[EMAIL-CONFIG] 📧 Testing Gmail SMTP connection...")
        print(f"[EMAIL-CONFIG] From: {EMAIL_USER}")
        print(f"[EMAIL-CONFIG] To: {EMAIL_RECEIVER}")
        print(f"[EMAIL-CONFIG] Password: {'✅ Set' if EMAIL_PASS else '❌ Missing'}")
        
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_USER, EMAIL_PASS)
            print("[EMAIL-CONFIG] ✅ Gmail SMTP connection successful!")
            return True
    except Exception as e:
        print(f"[EMAIL-CONFIG] ❌ Gmail SMTP failed: {e}")
        print("[EMAIL-CONFIG] 💡 SOLUTION:")
        print("   1. Go to Google Account → Security → App Passwords")
        print("   2. Generate new app password for 'Mail'")
        print("   3. Set environment variable: EMAIL_PASS=your_16_digit_password")
        return False

def test_email_configuration():
    """Test Gmail SMTP connection"""
    try:
        print("[EMAIL-CONFIG] 📧 Testing Gmail SMTP connection...")
        print(f"[EMAIL-CONFIG] From: {EMAIL_USER}")
        print(f"[EMAIL-CONFIG] To: {EMAIL_RECEIVER}")
        print(f"[EMAIL-CONFIG] Password: {'✅ Set' if EMAIL_PASS else '❌ Missing'}")
        
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_USER, EMAIL_PASS)
            print("[EMAIL-CONFIG] ✅ Gmail SMTP connection successful!")
            return True
    except Exception as e:
        print(f"[EMAIL-CONFIG] ❌ Gmail SMTP failed: {e}")
        print("[EMAIL-CONFIG] 💡 SOLUTION:")
        print("   1. Go to Google Account → Security → App Passwords")
        print("   2. Generate new app password for 'Mail'")
        print("   3. Set environment variable: EMAIL_PASS=your_16_digit_password")
        return False

def send_threat_alert(threat_data, ngrok_url="http://localhost:5000"):
    """Send enhanced HTML threat alert email with all interactive features"""
    import time
    max_retries = 3
    retry_delay = 2
    
    for attempt in range(max_retries):
        try:
            # Create email message
            msg = MIMEMultipart()
            msg["Subject"] = f"🚨 SECURITY THREAT DETECTED - Immediate Action Required"
            msg["From"] = EMAIL_USER
            msg["To"] = EMAIL_RECEIVER
            
            # Get system info
            system_info = get_system_info()
            
            # Load and process HTML template
            template_path = os.path.join(os.path.dirname(__file__), 'templates', 'threat_alert_email.html')
            
            try:
                with open(template_path, 'r', encoding='utf-8') as f:
                    html_template = f.read()
            except FileNotFoundError:
                # Fallback to embedded HTML if template file not found
                html_template = create_embedded_threat_template()
            
            # Process threat data and create tables
            suspicious_apps_table = create_threat_table(threat_data.get('suspicious_apps', []), 'suspicious')
            high_resource_table = create_threat_table(threat_data.get('high_resource', []), 'resource')
            new_suspicious_table = create_threat_table(threat_data.get('new_suspicious', []), 'new')
            malicious_behaviors_table = create_threat_table(threat_data.get('malicious_behaviors', []), 'malicious')
            
            # Determine threat level
            threat_level = determine_threat_level(threat_data)
            
            # Replace template variables
            html_content = html_template.replace('{{TIMESTAMP}}', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
            html_content = html_content.replace('{{IP}}', system_info['ip_address'])
            html_content = html_content.replace('{{LOCATION}}', get_location_info())
            html_content = html_content.replace('{{THREAT_LEVEL}}', threat_level)
            html_content = html_content.replace('{{NGROK_URL}}', ngrok_url)
            html_content = html_content.replace('{{SUSPICIOUS_APPS_TABLE}}', suspicious_apps_table)
            html_content = html_content.replace('{{HIGH_RESOURCE_TABLE}}', high_resource_table)
            html_content = html_content.replace('{{NEW_SUSPICIOUS_TABLE}}', new_suspicious_table)
            html_content = html_content.replace('{{MALICIOUS_BEHAVIORS_TABLE}}', malicious_behaviors_table)
            
            # Attach HTML content
            msg.attach(MIMEText(html_content, "html"))
            
            # Send email with timeout and better error handling
            print(f"[THREAT-EMAIL] 📧 Sending email (attempt {attempt + 1}/{max_retries})...")
            
            server = None
            try:
                # Create connection with timeout
                server = smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30)
                server.ehlo()  # Identify ourselves
                server.login(EMAIL_USER, EMAIL_PASS)
                server.sendmail(EMAIL_USER, EMAIL_RECEIVER, msg.as_string())
                print(f"[THREAT-EMAIL] ✅ Enhanced alert sent to {EMAIL_RECEIVER}")
                return True
            finally:
                if server:
                    try:
                        server.quit()
                    except:
                        pass
                
        except smtplib.SMTPAuthenticationError as e:
            print(f"[THREAT-EMAIL] ❌ Authentication failed: {e}")
            print("[THREAT-EMAIL] 💡 Check your app password in EMAIL_PASS environment variable")
            return False
            
        except smtplib.SMTPServerDisconnected as e:
            print(f"[THREAT-EMAIL] ⚠️ Server disconnected (attempt {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                print(f"[THREAT-EMAIL] ⏳ Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
                retry_delay *= 2  # Exponential backoff
            else:
                print(f"[THREAT-EMAIL] ❌ All retry attempts failed")
                return False
                
        except Exception as e:
            print(f"[THREAT-EMAIL] ❌ Failed to send enhanced alert (attempt {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                print(f"[THREAT-EMAIL] ⏳ Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
                retry_delay *= 2
            else:
                print(f"[THREAT-EMAIL] ❌ All retry attempts failed")
                return False
    
    return False

def send_security_log_email(log_data, subject_prefix="[SECURITY LOG REPORT]", ngrok_url="http://localhost:5000"):
    """Send security logs as email with CSV attachment"""
    try:
        # Create email message
        msg = MIMEMultipart()
        msg["Subject"] = f"{subject_prefix} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        msg["From"] = EMAIL_USER
        msg["To"] = EMAIL_RECEIVER
        
        # Get system info
        system_info = get_system_info()
        
        # Email body
        body = f"""
🛡️ SECURITY LOG REPORT

📅 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
🖥️ System: {system_info['hostname']} ({system_info['ip_address']})
📊 Total Events: {len(log_data)}
🔗 Dashboard: {ngrok_url}

This email contains the complete security log as a CSV attachment.
No camera or image data is included in this clean system.

📋 LOG SUMMARY:
• System monitoring events
• Process anomaly detections  
• Security threat notifications
• System performance metrics

Best regards,
Clean Anomaly Detection System
        """
        
        msg.attach(MIMEText(body, "plain"))
        
        # Create CSV attachment if data exists
        if log_data:
            csv_data = io.StringIO()
            if log_data and isinstance(log_data[0], dict):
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
            server.login(EMAIL_USER, EMAIL_PASS)
            server.sendmail(EMAIL_USER, EMAIL_RECEIVER, msg.as_string())
            print(f"[SECURITY-EMAIL] ✅ Report sent to {EMAIL_RECEIVER}")
            return True
            
    except Exception as e:
        print(f"[SECURITY-EMAIL] ❌ Failed to send report: {e}")
        return False

def send_daily_summary_email(summary_data, ngrok_url="http://localhost:5000"):
    """Send daily system summary email"""
    try:
        # Create email message
        msg = MIMEMultipart()
        msg["Subject"] = f"[DAILY SUMMARY] - {datetime.now().strftime('%Y-%m-%d')}"
        msg["From"] = EMAIL_USER
        msg["To"] = EMAIL_RECEIVER
        
        # Get system info
        system_info = get_system_info()
        
        # Format summary data
        summary_text = ""
        if isinstance(summary_data, dict):
            summary_text = f"""
📊 SYSTEM STATISTICS:
• Total Threats Detected: {summary_data.get('total_threats', 0)}
• High Risk Events: {summary_data.get('high_risk', 0)}
• Medium Risk Events: {summary_data.get('medium_risk', 0)}
• Low Risk Events: {summary_data.get('low_risk', 0)}
• System Uptime: {summary_data.get('uptime', 'Unknown')}
• CPU Average: {summary_data.get('avg_cpu', 'Unknown')}%
• Memory Average: {summary_data.get('avg_memory', 'Unknown')}%
            """
        
        # Email body
        body = f"""
🛡️ DAILY SECURITY SUMMARY

📅 Report Date: {datetime.now().strftime('%Y-%m-%d')}
🖥️ System: {system_info['hostname']} ({system_info['ip_address']})
🔗 Dashboard: {ngrok_url}

{summary_text}

🔍 SECURITY STATUS:
This clean anomaly detection system monitors your system without any camera 
or image capture functionality. All monitoring is focused on:

• Process anomaly detection
• System resource monitoring  
• Network activity analysis
• User behavior patterns
• Security threat identification

📈 RECOMMENDATIONS:
• Review dashboard for detailed analysis
• Check for any persistent high-risk threats
• Monitor system performance trends
• Update security protocols if needed

Best regards,
Clean Anomaly Detection System
        """
        
        msg.attach(MIMEText(body, "plain"))
        
        # Send email
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_USER, EMAIL_PASS)
            server.sendmail(EMAIL_USER, EMAIL_RECEIVER, msg.as_string())
            print(f"[DAILY-EMAIL] ✅ Summary sent to {EMAIL_RECEIVER}")
            return True
            
    except Exception as e:
        print(f"[DAILY-EMAIL] ❌ Failed to send summary: {e}")
        return False

def send_test_email():
    """Send a test email to verify configuration"""
    try:
        # Test the connection first
        if not test_email_configuration():
            return False
        
        # Create test message
        msg = MIMEMultipart()
        msg["Subject"] = f"[TEST EMAIL] Clean Anomaly Detection System - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        msg["From"] = EMAIL_USER
        msg["To"] = EMAIL_RECEIVER
        
        system_info = get_system_info()
        
        body = f"""
🧪 EMAIL CONFIGURATION TEST

📅 Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
🖥️ System: {system_info['hostname']} ({system_info['ip_address']})

✅ EMAIL SYSTEM STATUS:
• Gmail SMTP Connection: Working
• Email Authentication: Successful  
• Email Delivery: Functional

🛡️ CLEAN SYSTEM FEATURES:
• No camera or image capture
• Process monitoring enabled
• Threat detection active
• Email alerts configured
• MongoDB logging ready

If you receive this email, your clean anomaly detection system 
is properly configured and ready to send security alerts.

Best regards,
Clean Anomaly Detection System
        """
        
        msg.attach(MIMEText(body, "plain"))
        
        # Send email
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_USER, EMAIL_PASS)
            server.sendmail(EMAIL_USER, EMAIL_RECEIVER, msg.as_string())
            print(f"[TEST-EMAIL] ✅ Test email sent successfully to {EMAIL_RECEIVER}")
            return True
            
    except Exception as e:
        print(f"[TEST-EMAIL] ❌ Test email failed: {e}")
        return False

# Main execution for testing
if __name__ == "__main__":
    print("📧 CLEAN EMAIL ALERT SYSTEM")
    print("=" * 50)
    
    # Test email configuration
    print("\n1. Testing email configuration...")
    if test_email_configuration():
        print("✅ Email configuration is working!")
        
        # Send test email
        print("\n2. Sending test email...")
        if send_test_email():
            print("✅ Test email sent successfully!")
        else:
            print("❌ Test email failed!")
    else:
        print("❌ Email configuration failed!")
        print("\n💡 TROUBLESHOOTING:")
        print("1. Check your Google App Password")
        print("2. Verify EMAIL_USER and EMAIL_RECEIVER")
        print("3. Ensure 2-factor authentication is enabled")
        print("4. Set environment variables or update code directly")
