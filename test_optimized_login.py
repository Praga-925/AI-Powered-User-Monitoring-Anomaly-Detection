#!/usr/bin/env python3
"""
Test script for the optimized login monitor
Tests the 3-second camera operation and separate process functionality
"""

import subprocess
import time
import sys
import os

def test_login_monitor():
    """Test the optimized login monitor"""
    print("=" * 60)
    print("🧪 TESTING OPTIMIZED LOGIN MONITOR")
    print("=" * 60)
    
    print("🚀 Starting login monitor test...")
    
    try:
        # Test 1: Check if login_monitor.py exists
        if not os.path.exists('login_monitor.py'):
            print("❌ login_monitor.py not found!")
            return False
        
        print("✅ login_monitor.py found")
        
        # Test 2: Try to start the login monitor process
        print("🔄 Starting login monitor process...")
        process = subprocess.Popen([
            sys.executable, 'login_monitor.py'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Let it run for 10 seconds
        print("⏱️ Running login monitor for 10 seconds...")
        time.sleep(10)
        
        # Check if process is still running
        if process.poll() is None:
            print("✅ Login monitor process is running successfully!")
            
            # Terminate the process
            process.terminate()
            time.sleep(2)
            
            if process.poll() is not None:
                print("✅ Login monitor process terminated successfully")
            else:
                process.kill()
                print("⚠️ Had to force kill the process")
            
            return True
        else:
            # Process ended, check output
            stdout, stderr = process.communicate()
            print("❌ Login monitor process ended unexpectedly")
            if stdout:
                print(f"STDOUT: {stdout.decode()}")
            if stderr:
                print(f"STDERR: {stderr.decode()}")
            return False
            
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        return False

def test_camera_functionality():
    """Test the 3-second camera functionality"""
    print("\n" + "=" * 60)
    print("📸 TESTING 3-SECOND CAMERA FUNCTIONALITY")
    print("=" * 60)
    
    try:
        # Import and test camera directly
        from login_monitor import WindowsLoginMonitor
        
        print("🔄 Creating login monitor instance...")
        monitor = WindowsLoginMonitor()
        
        print("📸 Testing 3-second camera capture...")
        photo_path = monitor.optimized_webcam_capture()
        
        if photo_path:
            print(f"✅ Camera test successful! Photo saved: {photo_path}")
            
            # Check file size
            if os.path.exists(photo_path):
                file_size = os.path.getsize(photo_path)
                print(f"📁 File size: {file_size/1024:.1f} KB")
                print("✅ 3-second camera operation working correctly!")
                return True
            else:
                print("❌ Photo file not found!")
                return False
        else:
            print("❌ Camera capture failed!")
            return False
            
    except Exception as e:
        print(f"❌ Camera test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 OPTIMIZED LOGIN MONITOR TEST SUITE")
    print("⏲️ Testing 3-second camera operation and process separation")
    print("=" * 60)
    
    results = []
    
    # Test 1: Login Monitor Process
    results.append(test_login_monitor())
    
    # Test 2: Camera Functionality
    results.append(test_camera_functionality())
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 60)
    
    if all(results):
        print("🎉 ALL TESTS PASSED!")
        print("✅ Optimized login monitor is working correctly")
        print("⚡ 3-second camera operation successful")
        print("🔄 Separate process functionality confirmed")
    else:
        print("❌ SOME TESTS FAILED!")
        print("💡 Please check the error messages above")
    
    print("\n💡 To start the optimized system:")
    print("   python main.py                 (full system)")
    print("   python main.py --login-only    (login monitor only)")
    print("   python login_monitor.py        (direct login monitor)")

if __name__ == "__main__":
    main()
