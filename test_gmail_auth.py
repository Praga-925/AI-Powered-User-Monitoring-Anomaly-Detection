#!/usr/bin/env python3
"""
Quick Gmail Authentication Test
"""

import smtplib
import os

def test_gmail_passwords():
    """Test different Gmail app password formats"""
    
    email = "praga.jv@gmail.com"
    
    # Try different password formats
    passwords_to_test = [
        ("Config file password", "rpdqvzkcyswqzvym"),
        ("Config with spaces", "rpdq vzk cysw qzvy m"),  # Sometimes spaces work
        ("Environment variable", os.getenv('EMAIL_PASS', '')),
    ]
    
    print("=" * 70)
    print("🔐 GMAIL AUTHENTICATION TEST")
    print("=" * 70)
    print(f"📧 Testing email: {email}")
    print()
    
    for name, password in passwords_to_test:
        if not password:
            print(f"⏭️  Skipping {name} (not set)")
            continue
            
        print(f"🔍 Testing: {name}")
        print(f"   Password: {password[:4]}...{password[-4:]} ({len(password)} chars)")
        
        try:
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(email, password)
            server.quit()
            
            print(f"   ✅ SUCCESS! This password works!")
            print(f"   💡 Use this password: {password}")
            print()
            return password
            
        except smtplib.SMTPAuthenticationError as e:
            print(f"   ❌ Authentication failed: {e}")
            print()
        except Exception as e:
            print(f"   ❌ Error: {e}")
            print()
    
    print("=" * 70)
    print("❌ ALL PASSWORDS FAILED!")
    print()
    print("📝 HOW TO FIX:")
    print("1. Go to: https://myaccount.google.com/security")
    print("2. Enable 2-Step Verification (if not already enabled)")
    print("3. Go to: https://myaccount.google.com/apppasswords")
    print("4. Create new app password:")
    print("   - App: Mail")
    print("   - Device: Windows Computer")
    print("5. Copy the 16-character password (example: abcd efgh ijkl mnop)")
    print("6. Update your config file or set environment variable:")
    print("   PowerShell: $env:EMAIL_PASS = 'your16digitpassword'")
    print("=" * 70)
    
    return None

if __name__ == "__main__":
    working_password = test_gmail_passwords()
    
    if working_password:
        print("\n🎉 Ready to go! Your system will work with this password.")
    else:
        print("\n⚠️  Please generate a new Google App Password and try again.")
