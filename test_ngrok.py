#!/usr/bin/env python3
"""
Test Ngrok Connection and Get Public URL
"""

import requests
import time

def test_ngrok():
    """Test if ngrok is running and get the public URL"""
    print("=" * 80)
    print("🌐 NGROK CONNECTION TEST")
    print("=" * 80)
    print()
    
    try:
        response = requests.get("http://127.0.0.1:4040/api/tunnels", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            tunnels = data.get('tunnels', [])
            
            if not tunnels:
                print("❌ Ngrok is running but no tunnels active")
                print()
                print("💡 Start a tunnel:")
                print("   .\\ngrok.exe http 5000")
                return False
            
            print(f"✅ Ngrok is running with {len(tunnels)} tunnel(s)")
            print()
            
            for tunnel in tunnels:
                public_url = tunnel.get('public_url', '')
                proto = tunnel.get('proto', '')
                
                print(f"🔗 {proto.upper()} Tunnel:")
                print(f"   Public URL: {public_url}")
                print(f"   Local: http://localhost:5000")
                print()
            
            # Get HTTPS URL
            for tunnel in tunnels:
                if tunnel.get('proto') == 'https':
                    https_url = tunnel.get('public_url')
                    print("=" * 80)
                    print(f"✅ YOUR DASHBOARD URL: {https_url}/dashboard")
                    print("=" * 80)
                    print()
                    print("📧 This URL will be used in email alerts!")
                    print("🌍 You can access your dashboard from anywhere!")
                    return True
            
            return True
            
        else:
            print(f"❌ Ngrok API returned status {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Ngrok is not running")
        print()
        print("💡 START NGROK:")
        print("   .\\ngrok.exe http 5000")
        print()
        print("   Or let the system start it automatically:")
        print("   python master_launcher.py")
        return False
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    test_ngrok()
