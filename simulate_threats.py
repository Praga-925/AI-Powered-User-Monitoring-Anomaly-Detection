#!/usr/bin/env python3
"""
Threat Simulation Script for Testing Anomaly Detection
This script simulates various threats to test the detection system
"""

import subprocess
import time
import os
import sys

def simulate_suspicious_process():
    """Simulate running a suspicious process"""
    print("🦠 Simulating suspicious process...")
    try:
        # Run the keylogger simulation
        process = subprocess.Popen([sys.executable, "test_keylogger.py"], 
                                 stdout=subprocess.PIPE, 
                                 stderr=subprocess.PIPE)
        print(f"Started suspicious process with PID: {process.pid}")
        print("✅ This should trigger the suspicious application detection!")
        return process
    except Exception as e:
        print(f"Error starting suspicious process: {e}")
        return None

def simulate_high_resource_usage():
    """Simulate high resource usage"""
    print("⚡ Simulating high resource usage...")
    try:
        # Run the high resource simulator without input parameter
        process = subprocess.Popen([sys.executable, "high_resource_simulator.py"], 
                                 stdout=subprocess.PIPE, 
                                 stderr=subprocess.PIPE)
        print(f"Started high resource process with PID: {process.pid}")
        print("✅ This should trigger the high resource usage detection!")
        return process
    except Exception as e:
        print(f"Error starting high resource process: {e}")
        return None

def check_monitoring_system():
    """Check if the monitoring system is running"""
    print("🔍 Checking if monitoring system is active...")
    
    # Check if baseline exists
    if os.path.exists("data/baseline_behavior.json"):
        print("✅ Baseline found - monitoring system should be active")
        return True
    else:
        print("❌ No baseline found - start monitoring with 'python main.py'")
        return False

def main():
    print("=" * 60)
    print("🧪 THREAT SIMULATION FOR TESTING")
    print("=" * 60)
    
    if not check_monitoring_system():
        print("\n💡 Please start the monitoring system first:")
        print("   python main.py")
        return
    
    print("\n🎯 Available threat simulations:")
    print("1. Suspicious Process (keylogger simulation)")
    print("2. High Resource Usage (CPU + Memory abuse)")
    print("3. Both threats simultaneously")
    print("4. Check current system status")
    
    choice = input("\nChoose simulation (1-4): ").strip()
    
    if choice == "1":
        print("\n" + "="*50)
        process = simulate_suspicious_process()
        if process:
            print("🕐 Waiting 30 seconds for detection...")
            time.sleep(30)
            process.terminate()
            print("✅ Simulation complete")
    
    elif choice == "2":
        print("\n" + "="*50)
        process = simulate_high_resource_usage()
        if process:
            print("🕐 Waiting 2 minutes for resource detection...")
            print("💡 Check your email for threat alerts!")
            time.sleep(120)  # Wait 2 minutes
            process.terminate()
            print("✅ Simulation complete")
    
    elif choice == "3":
        print("\n" + "="*50)
        print("🚨 Running BOTH threat simulations...")
        
        # Start both processes
        sus_process = simulate_suspicious_process()
        resource_process = simulate_high_resource_usage()
        
        if sus_process or resource_process:
            print("🕐 Waiting 2 minutes for full detection...")
            print("📧 You should receive detailed threat alert emails!")
            time.sleep(120)
            
            # Clean up processes
            if sus_process:
                sus_process.terminate()
            if resource_process:
                resource_process.terminate()
            
            print("✅ All simulations complete")
    
    elif choice == "4":
        print("\n📊 System Status:")
        print(f"✅ Baseline exists: {os.path.exists('data/baseline_behavior.json')}")
        print(f"✅ Logs directory: {os.path.exists('data')}")
        print(f"✅ Email template: {os.path.exists('templates/threat_alert_email.html')}")
        print("\n💡 If monitoring is active, threats should be detected immediately!")
    
    else:
        print("❌ Invalid choice")
    
    print("\n" + "="*60)
    print("🔍 Monitor your email for threat detection alerts!")
    print("📝 Check the terminal running 'python main.py' for real-time detection logs")
    print("="*60)

if __name__ == "__main__":
    main()
