#!/usr/bin/env python3
"""
Test script for the dashboard to verify Flask app and API endpoints
"""

import requests
import time
import json

def test_dashboard_endpoints():
    """Test all dashboard API endpoints"""
    print("🧪 TESTING DASHBOARD API ENDPOINTS")
    print("=" * 60)
    
    base_url = "http://localhost:5000"
    endpoints = [
        "/",
        "/api/threats",
        "/api/system/status", 
        "/api/metrics",
        "/api/user-behavior",
        "/api/app-frequency",
        "/api/cpu-spikes",
        "/api/process-analysis"
    ]
    
    results = {}
    
    for endpoint in endpoints:
        print(f"Testing {endpoint}...")
        try:
            response = requests.get(base_url + endpoint, timeout=5)
            
            if response.status_code == 200:
                print(f"✅ {endpoint} - OK")
                if endpoint.startswith('/api/'):
                    try:
                        data = response.json()
                        print(f"   📊 Data type: {type(data)}")
                        if isinstance(data, list):
                            print(f"   📊 Items: {len(data)}")
                        elif isinstance(data, dict):
                            print(f"   📊 Keys: {list(data.keys())}")
                    except:
                        print(f"   ⚠️ Non-JSON response")
                results[endpoint] = "OK"
            else:
                print(f"❌ {endpoint} - Status: {response.status_code}")
                results[endpoint] = f"Error {response.status_code}"
                
        except requests.exceptions.Timeout:
            print(f"⏰ {endpoint} - Timeout")
            results[endpoint] = "Timeout"
        except requests.exceptions.ConnectionError:
            print(f"🔌 {endpoint} - Connection Failed")
            results[endpoint] = "Connection Error"
        except Exception as e:
            print(f"❌ {endpoint} - Error: {e}")
            results[endpoint] = f"Error: {e}"
    
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 60)
    
    for endpoint, result in results.items():
        status_icon = "✅" if result == "OK" else "❌"
        print(f"{status_icon} {endpoint}: {result}")
    
    working_endpoints = sum(1 for result in results.values() if result == "OK")
    total_endpoints = len(results)
    
    print(f"\n📈 Success Rate: {working_endpoints}/{total_endpoints} ({working_endpoints/total_endpoints*100:.1f}%)")
    
    if working_endpoints == total_endpoints:
        print("🎉 ALL ENDPOINTS WORKING! Dashboard should load properly.")
    elif working_endpoints >= total_endpoints * 0.7:
        print("⚠️ Most endpoints working. Dashboard may load with some missing data.")
    else:
        print("❌ Many endpoints failing. Dashboard may not load properly.")
    
    return results

def test_dashboard_performance():
    """Test dashboard loading performance"""
    print("\n🚀 TESTING DASHBOARD PERFORMANCE")
    print("=" * 60)
    
    base_url = "http://localhost:5000"
    
    try:
        start_time = time.time()
        response = requests.get(base_url, timeout=10)
        load_time = time.time() - start_time
        
        print(f"📊 Dashboard Load Time: {load_time:.2f} seconds")
        
        if load_time < 2:
            print("✅ EXCELLENT - Dashboard loads quickly")
        elif load_time < 5:
            print("⚠️ ACCEPTABLE - Dashboard loads reasonably fast")
        else:
            print("❌ SLOW - Dashboard takes too long to load")
            
        return load_time
        
    except Exception as e:
        print(f"❌ Failed to test performance: {e}")
        return None

def generate_test_data():
    """Generate some test data to ensure dashboard has content"""
    print("\n🔧 GENERATING TEST DATA")
    print("=" * 60)
    
    import os
    
    # Create data directory
    if not os.path.exists("data"):
        os.makedirs("data")
        print("✅ Created data directory")
    
    # Create sample threat logs
    test_threats = [
        {
            "timestamp": "2025-07-31T12:00:00",
            "category": "Process Anomaly",
            "app_name": "test_app.exe",
            "pid": 1234,
            "risk_level": "MEDIUM",
            "reason": "Unusual CPU usage pattern",
            "details": "CPU usage: 75%"
        },
        {
            "timestamp": "2025-07-31T11:30:00", 
            "category": "New Process",
            "app_name": "suspicious.exe",
            "pid": 5678,
            "risk_level": "HIGH",
            "reason": "Unknown application detected",
            "details": "First time seen"
        }
    ]
    
    try:
        with open("data/threat_logs.json", "w") as f:
            json.dump(test_threats, f, indent=2)
        print("✅ Created sample threat logs")
    except Exception as e:
        print(f"⚠️ Failed to create threat logs: {e}")
    
    # Create sample baseline
    test_baseline = {
        "apps": ["chrome.exe", "notepad.exe", "explorer.exe"],
        "created_at": "2025-07-31T10:00:00",
        "learning_complete": True
    }
    
    try:
        with open("data/baseline_behavior.json", "w") as f:
            json.dump(test_baseline, f, indent=2)
        print("✅ Created sample baseline data")
    except Exception as e:
        print(f"⚠️ Failed to create baseline: {e}")

def main():
    """Run all dashboard tests"""
    print("🧪 DASHBOARD TEST SUITE")
    print("⚡ Testing Flask app functionality and performance")
    print("=" * 60)
    
    # Generate test data first
    generate_test_data()
    
    # Test API endpoints
    endpoint_results = test_dashboard_endpoints()
    
    # Test performance
    load_time = test_dashboard_performance()
    
    print("\n" + "=" * 60)
    print("🎯 DASHBOARD DIAGNOSIS")
    print("=" * 60)
    
    working_endpoints = sum(1 for result in endpoint_results.values() if result == "OK")
    total_endpoints = len(endpoint_results)
    
    if working_endpoints == total_endpoints and load_time and load_time < 5:
        print("🎉 DASHBOARD IS WORKING PERFECTLY!")
        print("✅ All API endpoints responding")
        print("✅ Fast loading times")
        print("✅ Ready for use")
    elif working_endpoints >= total_endpoints * 0.7:
        print("⚠️ DASHBOARD IS MOSTLY WORKING")
        print("✅ Most API endpoints responding")
        print("⚠️ Some features may be missing")
        print("💡 Check Flask app logs for errors")
    else:
        print("❌ DASHBOARD HAS ISSUES")
        print("❌ Many API endpoints failing")
        print("💡 Possible issues:")
        print("   - Flask app not running")
        print("   - Database/file access problems")
        print("   - Missing dependencies")
    
    print("\n💡 To fix dashboard issues:")
    print("   1. Make sure Flask app is running: python app.py")
    print("   2. Check data directory exists and has permissions")
    print("   3. Verify all Python dependencies are installed")
    print("   4. Check Flask app logs for specific errors")

if __name__ == "__main__":
    main()
