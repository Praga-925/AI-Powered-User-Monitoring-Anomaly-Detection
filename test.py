#!/usr/bin/env python3
"""
Test script to check location and baseline functionality
"""

import sys
import os

def test_location():
    """Test the location detection"""
    print("Testing improved location detection...")
    try:
        from utils import get_location, get_detailed_location_info
        
        print("📍 Basic Location:")
        location = get_location()
        print(f"   {location}")
        
        print("\n📊 Detailed Location Info:")
        detailed = get_detailed_location_info()
        for key, value in detailed.items():
            print(f"   {key}: {value}")
        
        print("\n✅ Location detection test complete")
    except Exception as e:
        print(f"❌ Location error: {e}")

def test_baseline():
    """Test baseline functionality"""
    print("\nTesting baseline functionality...")
    try:
        from monitor import AnomalyMonitor
        monitor = AnomalyMonitor()
        
        if monitor.learning_complete:
            print(f"✅ Baseline loaded: {len(monitor.baseline_apps)} applications")
        else:
            print("⚠️  No baseline found - system will learn on first run")
            
    except Exception as e:
        print(f"❌ Baseline error: {e}")

def test_email_format():
    """Test email template rendering"""
    print("\nTesting email template...")
    try:
        from utils import get_ip_address, get_location, get_running_apps
        from datetime import datetime
        
        # Get actual data
        ip = get_ip_address()
        loc = get_location()
        apps = get_running_apps()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        print(f"✅ IP: {ip}")
        print(f"✅ Location: {loc}")
        print(f"✅ Apps found: {len(apps)}")
        print(f"✅ Timestamp: {timestamp}")
        
    except Exception as e:
        print(f"❌ Email format error: {e}")

def main():
    print("=" * 50)
    print("🧪 ANOMALY DETECTION SYSTEM TESTS")
    print("=" * 50)
    
    test_location()
    test_baseline()
    test_email_format()
    
    print("\n" + "=" * 50)
    print("Available commands:")
    print("  python test.py                 - Run all tests")
    print("  python main.py                 - Start monitoring")
    print("  python main.py --reset-baseline - Reset learned behavior")
    print("=" * 50)

if __name__ == "__main__":
    main()
