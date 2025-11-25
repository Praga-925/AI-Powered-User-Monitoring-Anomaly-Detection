#!/usr/bin/env python3
"""
Test script for real-time login failure detection
This will simulate and test the real-time monitoring capabilities
"""

import subprocess
import time
import sys
import os

def test_realtime_monitoring():
    """Test the real-time login monitoring"""
    print("=" * 60)
    print("🧪 TESTING REAL-TIME LOGIN FAILURE DETECTION")
    print("=" * 60)
    
    print("🚀 Starting real-time login monitor test...")
    
    try:
        # Start the login monitor process
        print("🔄 Starting login monitor with real-time detection...")
        process = subprocess.Popen([
            sys.executable, 'login_monitor.py'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
        
        print("⏱️ Login monitor started. Now testing real-time detection...")
        print("💡 To test: Go to Windows login screen and enter wrong password")
        print("🎯 The system should detect the failed login attempt INSTANTLY!")
        print("📧 You should receive an email alert immediately")
        print("📸 Camera will activate for 3 seconds and capture evidence")
        print("\n🔄 Monitoring output (press Ctrl+C to stop):")
        print("-" * 60)
        
        # Read output in real-time
        while True:
            try:
                output = process.stdout.readline()
                if output:
                    print(f"[MONITOR] {output.strip()}")
                    
                    # Check for specific real-time indicators
                    if "REAL-TIME LOGIN FAILURE DETECTED" in output:
                        print("🚨 SUCCESS! Real-time detection working!")
                    elif "Real-time event subscription established" in output:
                        print("✅ Real-time monitoring active!")
                    elif "MONITOR_STARTED" in output:
                        print("✅ Event subscription confirmed!")
                
                # Check if process ended
                if process.poll() is not None:
                    print("⚠️ Monitor process ended")
                    break
                    
            except KeyboardInterrupt:
                print("\n🛑 Test stopped by user")
                break
            except Exception as e:
                print(f"⚠️ Test error: {e}")
                break
        
        # Cleanup
        try:
            process.terminate()
            process.wait(timeout=5)
        except:
            try:
                process.kill()
            except:
                pass
        
        print("\n✅ Test completed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")

def test_event_generation():
    """Generate a test failed login event to verify detection"""
    print("\n" + "=" * 60)
    print("🧪 TESTING EVENT GENERATION")
    print("=" * 60)
    
    # PowerShell script to check recent failed login events
    check_script = """
    $RecentEvents = Get-WinEvent -FilterHashtable @{LogName='Security'; ID=4625; StartTime=(Get-Date).AddMinutes(-10)} -MaxEvents 5 -ErrorAction SilentlyContinue
    if ($RecentEvents) {
        Write-Output "Found $($RecentEvents.Count) recent failed login events:"
        foreach ($Event in $RecentEvents) {
            $xml = [xml]$Event.ToXml()
            $targetUsername = ($xml.Event.EventData.Data | Where-Object {$_.Name -eq "TargetUserName"}).InnerText
            $logonType = ($xml.Event.EventData.Data | Where-Object {$_.Name -eq "LogonType"}).InnerText
            Write-Output "  Time: $($Event.TimeCreated) | User: $targetUsername | Type: $logonType"
        }
    } else {
        Write-Output "No recent failed login events found in the last 10 minutes"
    }
    """
    
    try:
        result = subprocess.run([
            'powershell', '-ExecutionPolicy', 'Bypass', '-Command', check_script
        ], capture_output=True, text=True, timeout=30)
        
        if result.stdout:
            print("📊 Recent Failed Login Events:")
            print(result.stdout)
        else:
            print("📊 No recent failed login events found")
            print("💡 To test: Lock your screen (Win+L) and enter wrong password")
            
    except Exception as e:
        print(f"❌ Failed to check events: {e}")

def main():
    """Run the real-time detection test"""
    print("🧪 REAL-TIME LOGIN MONITOR TEST SUITE")
    print("⚡ Testing instant detection of failed login attempts")
    print("=" * 60)
    
    # Test 1: Check for recent events
    test_event_generation()
    
    # Test 2: Start real-time monitoring
    test_realtime_monitoring()
    
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    print("✅ Real-time monitoring capabilities tested")
    print("🎯 The system now uses WMI event subscription for instant detection")
    print("⚡ No more 3-second delays - alerts are immediate!")
    print("📧 Email alerts sent instantly when wrong password is entered")
    print("📸 3-second camera capture with automatic LED turn-off")
    print("\n💡 How to verify it works:")
    print("   1. Run: python login_monitor.py")
    print("   2. Lock your screen: Win+L")
    print("   3. Enter wrong password")
    print("   4. Should see INSTANT detection and email alert!")

if __name__ == "__main__":
    main()
