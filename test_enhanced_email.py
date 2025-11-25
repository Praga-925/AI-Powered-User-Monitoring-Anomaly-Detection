#!/usr/bin/env python3
"""
🧪 Test Enhanced Email Alert System
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from email_alert_clean import send_threat_alert, test_email_configuration
from utils import get_ngrok_url, start_ngrok_if_not_running

def create_sample_threat_data():
    """Create sample threat data that matches your screenshot"""
    return {
        'suspicious_apps': [
            {
                'name': 'WinHkopUrlMonitor.exe',
                'risk_level': 'HIGH',
                'reason': 'Contains malware keywords',
                'pid': '6136'
            }
        ],
        'high_resource': [
            {
                'name': 'System',
                'cpu_percent': '347',
                'memory_percent': '347',
                'risk_level': 'MEDIUM'
            },
            {
                'name': 'MemCompression', 
                'cpu_percent': '102',
                'memory_percent': '102',
                'risk_level': 'MEDIUM'
            },
            {
                'name': 'DismCoreCtrlSvc.exe',
                'cpu_percent': '95',
                'memory_percent': '95', 
                'risk_level': 'MEDIUM'
            }
        ],
        'new_suspicious': [],
        'malicious_behaviors': [
            {
                'name': 'System',
                'behavior': 'Excessive CPU usage',
                'details': 'CPU usage exceeded normal thresholds',
                'risk_level': 'MEDIUM'
            },
            {
                'name': 'MemCompression',
                'behavior': 'Excessive memory usage', 
                'details': 'Memory usage exceeded normal thresholds',
                'risk_level': 'MEDIUM'
            }
        ]
    }

def main():
    print("🧪 TESTING ENHANCED EMAIL ALERT SYSTEM")
    print("=" * 50)
    
    # Test email configuration
    print("\n1. Testing email configuration...")
    if test_email_configuration():
        print("✅ Email configuration working!")
        
        # Setup ngrok tunnel
        print("\n2. Setting up ngrok tunnel...")
        start_ngrok_if_not_running()
        ngrok_url = get_ngrok_url()
        print(f"🌐 Ngrok URL: {ngrok_url}")
        
        # Test enhanced threat alert
        print("\n3. Testing enhanced threat alert email...")
        sample_threats = create_sample_threat_data()
        
        if send_threat_alert(sample_threats, ngrok_url):
            print("✅ Enhanced threat alert sent successfully!")
            print("📧 Check your email for the rich HTML alert!")
            print(f"🔗 Dashboard: {ngrok_url}/dashboard")
            print(f"✅ Continue: {ngrok_url}/continue")
            print(f"🚨 Shutdown: {ngrok_url}/shutdown")
        else:
            print("❌ Failed to send enhanced threat alert!")
    else:
        print("❌ Email configuration failed!")

if __name__ == "__main__":
    main()
