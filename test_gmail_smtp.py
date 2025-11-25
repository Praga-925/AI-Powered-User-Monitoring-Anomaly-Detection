#!/usr/bin/env python3
"""
Quick test script to verify Gmail SMTP connection
"""

import smtplib
import time

EMAIL_USER = "praga.jv@gmail.com"
EMAIL_PASS = "yvpqatrafnzwxoie"

print("=" * 60)
print("📧 GMAIL SMTP CONNECTION TEST")
print("=" * 60)

print(f"\n[1] Testing basic connection...")
print(f"Email: {EMAIL_USER}")
print(f"Password: {'*' * 16}")

try:
    print(f"\n[2] Connecting to smtp.gmail.com:465...")
    server = smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30)
    print(f"✅ Connection established")
    
    print(f"\n[3] Sending EHLO...")
    server.ehlo()
    print(f"✅ EHLO successful")
    
    print(f"\n[4] Authenticating...")
    server.login(EMAIL_USER, EMAIL_PASS)
    print(f"✅ Authentication successful!")
    
    print(f"\n[5] Closing connection...")
    server.quit()
    print(f"✅ Connection closed cleanly")
    
    print(f"\n" + "=" * 60)
    print(f"🎉 SUCCESS! Gmail SMTP is working correctly!")
    print(f"=" * 60)
    
except smtplib.SMTPAuthenticationError as e:
    print(f"\n❌ AUTHENTICATION FAILED!")
    print(f"Error: {e}")
    print(f"\n💡 SOLUTION:")
    print(f"1. Go to: https://myaccount.google.com/apppasswords")
    print(f"2. Generate new 16-digit app password")
    print(f"3. Update EMAIL_PASS in email_alert_clean.py")
    
except smtplib.SMTPServerDisconnected as e:
    print(f"\n❌ SERVER DISCONNECTED!")
    print(f"Error: {e}")
    print(f"\n💡 POSSIBLE CAUSES:")
    print(f"1. Gmail detected suspicious activity")
    print(f"2. Too many connection attempts")
    print(f"3. Wait a few minutes and try again")
    
except Exception as e:
    print(f"\n❌ CONNECTION FAILED!")
    print(f"Error: {e}")
    print(f"\n💡 Check your internet connection and firewall")

print(f"\n" + "=" * 60)
