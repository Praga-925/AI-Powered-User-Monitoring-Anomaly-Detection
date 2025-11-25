#!/usr/bin/env python3
"""
🚀 Environment Setup and Testing Script
Run this to ensure everything is configured correctly.
"""

import os
import sys
import subprocess
from email_alert_clean import send_test_email

def check_virtual_environment():
    """Check if we're in the virtual environment"""
    print("🔍 Checking Virtual Environment...")
    
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✅ Virtual environment is active")
        return True
    else:
        print("❌ Virtual environment is NOT active")
        print("📋 Please activate it first:")
        print("   cd D:\\Anomoly_Detection")
        print("   .\\venv\\Scripts\\Activate.ps1")
        return False

def check_email_credentials():
    """Check if email credentials are configured"""
    print("\n📧 Checking Email Configuration...")
    
    if os.path.exists('.env'):
        print("✅ .env file found")
        try:
            with open('.env', 'r', encoding='utf-8') as f:
                env_content = f.read()
                if 'EMAIL_PASS=rpdqvzkcyswqzvym' in env_content:
                    print("✅ Gmail app password configured")
                    return True
                else:
                    print("❌ Gmail app password not found in .env")
                    return False
        except UnicodeDecodeError:
            # Try with different encoding
            with open('.env', 'r', encoding='latin-1') as f:
                env_content = f.read()
                if 'EMAIL_PASS=rpdqvzkcyswqzvym' in env_content:
                    print("✅ Gmail app password configured")
                    return True
                else:
                    print("❌ Gmail app password not found in .env")
                    return False
    else:
        print("❌ .env file not found")
        return False

def test_email_system():
    """Test the email system"""
    print("\n📬 Testing Email System...")
    
    try:
        send_test_email()
        print("✅ Email test successful!")
        return True
    except Exception as e:
        print(f"❌ Email test failed: {str(e)}")
        return False

def check_dependencies():
    """Check if required packages are installed"""
    print("\n📦 Checking Dependencies...")
    
    required_packages = [
        'smtplib',  # Built-in
        'email',    # Built-in
        'os',       # Built-in
        'datetime', # Built-in
        'socket',   # Built-in
        'psutil',
        'pymongo'
    ]
    
    missing = []
    for package in required_packages:
        try:
            if package in ['smtplib', 'email', 'os', 'datetime', 'socket']:
                # These are built-in modules
                __import__(package)
            else:
                __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing.append(package)
    
    if missing:
        print(f"\n📥 Install missing packages:")
        print(f"   pip install {' '.join(missing)}")
        return False
    
    return True

def main():
    """Main setup check"""
    print("🔧 ANOMALY DETECTION SYSTEM SETUP CHECK")
    print("=" * 45)
    
    all_good = True
    
    # Check virtual environment
    if not check_virtual_environment():
        all_good = False
    
    # Check dependencies
    if not check_dependencies():
        all_good = False
    
    # Check email configuration
    if not check_email_credentials():
        all_good = False
    
    # Test email system if everything else is good
    if all_good:
        if not test_email_system():
            all_good = False
    
    print("\n" + "=" * 45)
    if all_good:
        print("🎉 ALL SYSTEMS READY!")
        print("✅ You can now run any of the monitoring scripts:")
        print("   • python simple_clean.py")
        print("   • python main_clean.py")
        print("   • python startup_monitor.py")
    else:
        print("⚠️  SETUP INCOMPLETE")
        print("❌ Please fix the issues above before running the system")

if __name__ == "__main__":
    main()
