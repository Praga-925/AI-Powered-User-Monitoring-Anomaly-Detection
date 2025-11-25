#!/usr/bin/env python3
"""
🌐 NGROK SETUP AND CONFIGURATION
Helps setup ngrok for remote access to the dashboard
"""

import os
import sys
from pyngrok import ngrok, conf

def setup_ngrok_authtoken():
    """Interactive setup for ngrok authtoken"""
    print("=" * 80)
    print("🌐 NGROK SETUP FOR REMOTE ACCESS")
    print("=" * 80)
    print()
    print("Ngrok allows you to access your dashboard remotely from anywhere!")
    print()
    print("📝 STEPS TO GET YOUR NGROK AUTHTOKEN:")
    print("1. Sign up for free at: https://ngrok.com")
    print("2. Login and go to: https://dashboard.ngrok.com/get-started/your-authtoken")
    print("3. Copy your authtoken (looks like: 2abc123def456ghi789jkl0mno1pqrs_2tuv)")
    print()
    
    authtoken = input("🔑 Enter your ngrok authtoken (or press Enter to skip): ").strip()
    
    if not authtoken:
        print()
        print("⚠️  Skipping ngrok setup.")
        print("💡 You can still use localhost access: http://localhost:5000")
        print("💡 To add authtoken later, run: ngrok config add-authtoken YOUR_TOKEN")
        return False
    
    try:
        # Set the authtoken
        conf.get_default().auth_token = authtoken
        ngrok.set_auth_token(authtoken)
        
        print()
        print("✅ Ngrok authtoken configured successfully!")
        print()
        
        # Test the connection
        print("🧪 Testing ngrok connection...")
        tunnel = ngrok.connect(5000, bind_tls=True)
        public_url = tunnel.public_url
        
        print()
        print("🎉 SUCCESS! Ngrok is working!")
        print(f"🌍 Public URL: {public_url}")
        print()
        print("You can now access your dashboard from anywhere using this URL!")
        
        # Close test tunnel
        ngrok.disconnect(public_url)
        
        return True
        
    except Exception as e:
        print()
        print(f"❌ Error setting up ngrok: {e}")
        print()
        print("💡 TROUBLESHOOTING:")
        print("   1. Make sure your authtoken is correct")
        print("   2. Check your internet connection")
        print("   3. Try running: ngrok config add-authtoken YOUR_TOKEN")
        return False

def test_ngrok():
    """Test if ngrok is properly configured"""
    print("=" * 80)
    print("🧪 TESTING NGROK CONFIGURATION")
    print("=" * 80)
    
    try:
        # Try to start a tunnel
        print("Starting test tunnel on port 5000...")
        tunnel = ngrok.connect(5000, bind_tls=True)
        public_url = tunnel.public_url
        
        print()
        print("✅ Ngrok is working!")
        print(f"🌍 Test URL: {public_url}")
        print()
        print("Closing test tunnel...")
        ngrok.disconnect(public_url)
        print("✅ Test complete!")
        
        return True
        
    except Exception as e:
        print()
        print(f"❌ Ngrok test failed: {e}")
        print()
        if "authtoken" in str(e).lower() or "unauthorized" in str(e).lower():
            print("💡 It looks like you need to add an authtoken.")
            print("   Run this script with 'setup' to add your authtoken.")
        return False

def show_status():
    """Show current ngrok status"""
    print("=" * 80)
    print("📊 NGROK STATUS")
    print("=" * 80)
    
    try:
        # Get active tunnels
        tunnels = ngrok.get_tunnels()
        
        if not tunnels:
            print("⚠️  No active tunnels")
            print("💡 Start your system to create tunnels automatically")
        else:
            print(f"✅ Active tunnels: {len(tunnels)}")
            for tunnel in tunnels:
                print(f"   🌍 {tunnel.public_url} → {tunnel.config['addr']}")
        
        print()
        
    except Exception as e:
        print(f"❌ Error checking status: {e}")

def main():
    """Main function"""
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "setup":
            setup_ngrok_authtoken()
        elif command == "test":
            test_ngrok()
        elif command == "status":
            show_status()
        else:
            print("Usage:")
            print("  python setup_ngrok.py setup   - Configure ngrok authtoken")
            print("  python setup_ngrok.py test    - Test ngrok connection")
            print("  python setup_ngrok.py status  - Show active tunnels")
    else:
        # Interactive mode
        print()
        print("Choose an option:")
        print("1. Setup ngrok authtoken")
        print("2. Test ngrok connection")
        print("3. Show status")
        print("4. Exit")
        print()
        
        choice = input("Enter choice (1-4): ").strip()
        
        if choice == "1":
            setup_ngrok_authtoken()
        elif choice == "2":
            test_ngrok()
        elif choice == "3":
            show_status()
        elif choice == "4":
            print("Goodbye!")
        else:
            print("Invalid choice")

if __name__ == "__main__":
    main()
