#!/usr/bin/env python3
"""
Test email system with ngrok URL and working buttons
"""

def test_ngrok_connection():
    """Test if ngrok is running and get URL"""
    print("=" * 60)
    print("🧪 Testing Ngrok Connection")
    print("=" * 60)
    
    try:
        from utils import get_ngrok_url, start_ngrok_if_not_running
        
        # Check if ngrok is running
        print("\n[1] Checking if ngrok is running...")
        ngrok_url = get_ngrok_url()
        
        if "localhost" in ngrok_url:
            print("❌ Ngrok not running, starting it...")
            if start_ngrok_if_not_running():
                import time
                time.sleep(3)
                ngrok_url = get_ngrok_url()
                print(f"✅ Ngrok started: {ngrok_url}")
            else:
                print("❌ Failed to start ngrok")
                return None
        else:
            print(f"✅ Ngrok already running: {ngrok_url}")
        
        return ngrok_url
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_email_with_location():
    """Test email with location information"""
    print("\n" + "=" * 60)
    print("📧 Testing Email with Location")
    print("=" * 60)
    
    try:
        from email_alert import get_location_info, get_system_info
        
        print("\n[2] Getting system information...")
        system_info = get_system_info()
        
        print(f"   🖥️  Hostname: {system_info['hostname']}")
        print(f"   🌐 IP: {system_info['ip_address']}")
        print(f"   📍 Location: {system_info.get('location', 'Not available')}")
        print(f"   📅 Time: {system_info['timestamp']}")
        
        return system_info
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_send_email():
    """Send a test email with working buttons"""
    print("\n" + "=" * 60)
    print("📧 Sending Test Email with Working Buttons")
    print("=" * 60)
    
    try:
        # Get ngrok URL
        ngrok_url = test_ngrok_connection()
        if not ngrok_url:
            print("⚠️  Warning: No ngrok URL, using localhost")
            ngrok_url = "http://localhost:5000"
        
        # Test system info with location
        test_email_with_location()
        
        # Create test threat data
        test_threats = {
            'suspicious_apps': [
                {'name': 'test_process.exe', 'risk': 'MEDIUM', 'reason': 'Test suspicious process', 'pid': 1234}
            ],
            'high_resource_apps': [
                {'name': 'chrome.exe', 'cpu': '85.5%', 'memory': '45.2%', 'pid': 5678, 'risk': 'LOW'}
            ]
        }
        
        print("\n[3] Sending test email...")
        print(f"   🌐 Ngrok URL: {ngrok_url}")
        print(f"   📧 To: praga.jv@gmail.com")
        
        from email_alert import send_threat_alert
        result = send_threat_alert(test_threats, ngrok_url=ngrok_url)
        
        if result:
            print("\n✅ Test email sent successfully!")
            print("\n📝 Email contains:")
            print(f"   ✅ Continue button: {ngrok_url}/continue")
            print(f"   ❌ Shutdown button: {ngrok_url}/shutdown")
            print(f"   📊 Dashboard link: {ngrok_url}/dashboard")
            print(f"   📍 Device location information")
            print(f"   🖥️  System information")
            
            print("\n🧪 Test the buttons:")
            print(f"   1. Open your email")
            print(f"   2. Click 'Continue Monitoring' button")
            print(f"   3. It should open: {ngrok_url}/continue")
            print(f"   4. You should see a success message")
            
            return True
        else:
            print("❌ Failed to send test email")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def verify_flask_routes():
    """Verify Flask routes are working"""
    print("\n" + "=" * 60)
    print("🔍 Verifying Flask Routes")
    print("=" * 60)
    
    try:
        import requests
        
        print("\n[4] Checking Flask server...")
        response = requests.get("http://localhost:5000/", timeout=5)
        if response.status_code == 200:
            print("✅ Flask server is running")
        else:
            print(f"⚠️  Flask returned status: {response.status_code}")
        
        print("\n[5] Testing routes:")
        routes_to_test = [
            ('/dashboard', 'Dashboard'),
            ('/continue', 'Continue Monitoring'),
            ('/shutdown', 'Shutdown (won\'t actually shutdown)')
        ]
        
        for route, name in routes_to_test:
            try:
                response = requests.get(f"http://localhost:5000{route}", timeout=5, allow_redirects=False)
                print(f"   ✅ {name}: {route} - Status {response.status_code}")
            except Exception as e:
                print(f"   ❌ {name}: {route} - Error: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Flask server not running: {e}")
        print("💡 Start the system first: python main.py")
        return False

def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("🧪 EMAIL BUTTON & NGROK TEST SUITE")
    print("=" * 60)
    
    # Run tests
    ngrok_ok = test_ngrok_connection()
    location_ok = test_email_with_location()
    flask_ok = verify_flask_routes()
    email_ok = test_send_email()
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    print(f"   Ngrok:    {'✅ Working' if ngrok_ok else '❌ Failed'}")
    print(f"   Location: {'✅ Working' if location_ok else '❌ Failed'}")
    print(f"   Flask:    {'✅ Working' if flask_ok else '❌ Failed'}")
    print(f"   Email:    {'✅ Working' if email_ok else '❌ Failed'}")
    
    if all([ngrok_ok, location_ok, flask_ok, email_ok]):
        print("\n🎉 All tests passed! Email buttons should work.")
    else:
        print("\n⚠️  Some tests failed. Check the output above.")
        
        if not flask_ok:
            print("\n💡 Solution: Start the main system first")
            print("   python main.py")
        
        if not ngrok_ok:
            print("\n💡 Solution: Install or configure ngrok")
            print("   1. Download from https://ngrok.com/")
            print("   2. Add to system PATH")
            print("   3. Set up authtoken: python setup_ngrok.py")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
