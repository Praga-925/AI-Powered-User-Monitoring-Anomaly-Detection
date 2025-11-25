#!/usr/bin/env python3
"""
🌐 ALTERNATIVE NGROK SETUP - NO EXECUTABLE NEEDED
Uses pyngrok's built-in ngrok binary management
"""

import os
import sys

def fix_pyngrok_permissions():
    """Fix Windows Defender blocking pyngrok binary"""
    try:
        from pyngrok import ngrok, conf
        from pyngrok.installer import install_ngrok, get_ngrok_bin
        
        print("=" * 80)
        print("🔧 FIXING PYNGROK CONFIGURATION")
        print("=" * 80)
        print()
        
        # Get pyngrok binary location
        ngrok_path = get_ngrok_bin()
        print(f"📁 Ngrok binary location: {ngrok_path}")
        print()
        
        if not os.path.exists(ngrok_path):
            print("📥 Downloading ngrok binary...")
            install_ngrok()
            print("✅ Ngrok binary installed")
        else:
            print("✅ Ngrok binary exists")
        
        print()
        print("=" * 80)
        print("⚠️  WINDOWS DEFENDER BLOCKING DETECTED")
        print("=" * 80)
        print()
        print("The ngrok binary is being blocked by Windows Defender.")
        print()
        print("🔧 SOLUTION OPTIONS:")
        print()
        print("OPTION 1: Add Windows Defender Exclusion (Recommended)")
        print("-" * 80)
        print("1. Run PowerShell AS ADMINISTRATOR")
        print("2. Execute: .\\fix_defender.ps1")
        print("3. Restart PowerShell and test again")
        print()
        print("OPTION 2: Manual Command")
        print("-" * 80)
        print("In Admin PowerShell, run:")
        print(f'Add-MpPreference -ExclusionPath "{os.path.dirname(ngrok_path)}"')
        print()
        print("OPTION 3: Use External Ngrok (Manual)")
        print("-" * 80)
        print("1. Download from: https://ngrok.com/download")
        print("2. Extract to a folder")
        print("3. Open terminal in that folder")
        print("4. Run: .\\ngrok.exe config add-authtoken YOUR_TOKEN")
        print("5. Run: .\\ngrok.exe http 5000")
        print("6. In another terminal, run your system")
        print()
        print("OPTION 4: Skip Ngrok (Localhost Only)")
        print("-" * 80)
        print("Your system works perfectly without ngrok!")
        print("Just run: python master_launcher.py")
        print("Access dashboard at: http://localhost:5000/dashboard")
        print()
        print("=" * 80)
        
        return ngrok_path
        
    except Exception as e:
        print(f"Error: {e}")
        return None

def test_without_defender_block():
    """Test ngrok with proper error handling"""
    try:
        from pyngrok import ngrok, conf
        
        print("=" * 80)
        print("🧪 TESTING NGROK (WITH ERROR HANDLING)")
        print("=" * 80)
        print()
        
        # Set authtoken from config file
        config_file = os.path.expanduser("~/.ngrok2/ngrok.yml")
        if os.path.exists(config_file):
            print("✅ Ngrok config file found")
            print(f"📁 Location: {config_file}")
        else:
            print("⚠️  No ngrok config found")
            print("💡 Run: .\\configure_ngrok.bat")
            return False
        
        print()
        print("🚀 Attempting to start tunnel...")
        print()
        
        try:
            # Try to connect
            public_url = ngrok.connect(5000, bind_tls=True)
            
            print("=" * 80)
            print("🎉 SUCCESS! NGROK IS WORKING!")
            print("=" * 80)
            print()
            print(f"🌍 Public URL: {public_url}")
            print(f"🏠 Local URL: http://localhost:5000")
            print()
            print("✅ Your system can now be accessed remotely!")
            print()
            
            # Clean up
            ngrok.disconnect(public_url)
            print("🔌 Test tunnel disconnected")
            print()
            
            return True
            
        except Exception as e:
            error_msg = str(e).lower()
            
            if "225" in str(e) or "virus" in error_msg or "unwanted" in error_msg:
                print("=" * 80)
                print("❌ WINDOWS DEFENDER IS BLOCKING NGROK")
                print("=" * 80)
                print()
                print("📋 QUICK FIX:")
                print()
                print("1. Close this terminal")
                print("2. Right-click PowerShell → Run as Administrator")
                print("3. Run: cd 'D:\\Mini Project\\Anomoly_Detection'")
                print("4. Run: .\\fix_defender.ps1")
                print("5. Close admin terminal")
                print("6. Open normal terminal and test again")
                print()
            else:
                print(f"❌ Error: {e}")
            
            return False
            
    except ImportError:
        print("❌ pyngrok not installed")
        print("💡 Run: pip install pyngrok")
        return False

def main():
    """Main function"""
    print()
    
    if len(sys.argv) > 1 and sys.argv[1] == "fix":
        fix_pyngrok_permissions()
    else:
        test_without_defender_block()
    
    print()

if __name__ == "__main__":
    main()
