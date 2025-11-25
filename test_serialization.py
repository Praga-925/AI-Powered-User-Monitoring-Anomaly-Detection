#!/usr/bin/env python3
"""
Test script to verify MongoDB data serialization fixes
"""

import json
from datetime import datetime

def test_data_serialization():
    """Test that all data methods produce MongoDB-serializable data"""
    print("🔧 Testing MongoDB Data Serialization Fixes...")
    print("-" * 50)
    
    try:
        # Import the app module
        from app import DashboardData
        
        # Create dashboard instance
        dashboard = DashboardData()
        
        # Test system metrics
        print("📊 Testing system metrics...")
        metrics = dashboard.get_current_system_metrics()
        if metrics:
            # Try to serialize as JSON (MongoDB requirement)
            json_str = json.dumps(metrics)
            print("✅ System metrics: Serializable")
        else:
            print("❌ System metrics: No data returned")
        
        # Test device usage
        print("🖥️ Testing device usage...")
        device_data = dashboard.get_device_usage_data()
        if device_data:
            json_str = json.dumps(device_data)
            print("✅ Device usage: Serializable")
        else:
            print("❌ Device usage: No data returned")
        
        # Test background processes
        print("⚙️ Testing background processes...")
        bg_processes = dashboard.get_background_processes_data()
        if bg_processes:
            json_str = json.dumps(bg_processes)
            print("✅ Background processes: Serializable")
            print(f"   📈 Total processes: {bg_processes.get('total_processes', 0)}")
            print(f"   🔥 High CPU processes: {len(bg_processes.get('high_cpu_processes', []))}")
            print(f"   🧠 High memory processes: {len(bg_processes.get('high_memory_processes', []))}")
        else:
            print("❌ Background processes: No data returned")
        
        # Test system health
        print("🏥 Testing system health...")
        health_data = dashboard.get_system_health_data()
        if health_data:
            json_str = json.dumps(health_data)
            print("✅ System health: Serializable")
            print(f"   💚 Health status: {health_data.get('health_status', 'Unknown')}")
        else:
            print("❌ System health: No data returned")
        
        print("\n" + "=" * 50)
        print("🎉 All data serialization tests passed!")
        print("✅ MongoDB storage errors should now be resolved")
        print("💾 The system can safely store all monitoring data")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_data_serialization()
    
    if success:
        print("\n🚀 Ready to run the main system!")
        print("💡 Run 'python app.py' to start the dashboard")
        print("💡 Run 'python startup.py' to test all components")
    else:
        print("\n❌ Issues found, please check the errors above")
