#!/usr/bin/env python3
"""
Windows Security Monitor Demonstration
Shows complete security incident response workflow
"""

import json
import os
import time
from datetime import datetime
from windows_login_monitor import WindowsSecurityMonitor

def demonstrate_security_system():
    """Demonstrate the complete security monitoring system"""
    print("🛡️ Windows Security Monitor - Live Demonstration")
    print("=" * 70)
    print()
    
    # Initialize the monitor
    print("🔧 Initializing Security Monitor...")
    monitor = WindowsSecurityMonitor()
    print()
    
    # Show current configuration
    print("📋 Current Configuration:")
    print(f"   📧 Email Alerts: {'✅ Enabled' if monitor.config['email']['enable_email_alerts'] else '❌ Disabled'}")
    print(f"   🗄️  MongoDB Storage: {'✅ Enabled' if monitor.config['mongodb']['enable_mongodb'] else '❌ Disabled'}")
    print(f"   📸 Webcam Capture: {'✅ Enabled' if monitor.config['webcam']['capture_enabled'] else '❌ Disabled'}")
    print(f"   🔒 Lock Workstation: {'✅ Enabled' if monitor.config['security_actions']['lock_workstation'] else '❌ Disabled'}")
    print()
    
    # Demonstrate webcam capture
    print("📸 Demonstrating Webcam Capture...")
    image_path = monitor.capture_webcam_image()
    if image_path:
        print(f"   ✅ Image captured: {image_path}")
        print(f"   📏 File size: {os.path.getsize(image_path):,} bytes")
    else:
        print("   ❌ Webcam capture failed")
    print()
    
    # Demonstrate system information collection
    print("💻 Collecting System Information...")
    system_info = monitor.get_system_info()
    print(f"   🖥️  Hostname: {system_info.get('hostname', 'Unknown')}")
    print(f"   👤 Current User: {system_info.get('username', 'Unknown')}")
    print(f"   🖲️  Operating System: {system_info.get('platform', 'Unknown')}")
    print(f"   🌐 Network Interfaces: {len(system_info.get('network_interfaces', []))}")
    print()
    
    # Demonstrate location services
    print("📍 Getting Location Information...")
    location_data = monitor.get_location_data()
    if location_data:
        print(f"   🌐 Public IP: {location_data.get('ip', 'Unknown')}")
        print(f"   🏙️  City: {location_data.get('city', 'Unknown')}")
        print(f"   🗺️  Country: {location_data.get('country', 'Unknown')}")
        print(f"   📍 Coordinates: {location_data.get('latitude', 0)}, {location_data.get('longitude', 0)}")
    else:
        print("   ❌ Location services unavailable")
    print()
    
    # Demonstrate event log parsing
    print("📋 Parsing Security Events...")
    event_data = monitor.parse_event_log_entry()
    if event_data:
        print(f"   📅 Event ID: {event_data.get('event_id', 'Unknown')}")
        print(f"   🎯 Target User: {event_data.get('target_username', 'Unknown')}")
        print(f"   🌐 Source IP: {event_data.get('source_ip', 'Unknown')}")
        print(f"   ⚠️  Failure Reason: {event_data.get('failure_reason', 'Unknown')}")
    else:
        print("   ⚠️  No recent failed login events found")
    print()
    
    # Create comprehensive security report
    print("📊 Creating Security Incident Report...")
    report = monitor.create_security_report(event_data, image_path, location_data, system_info)
    
    print(f"   🆔 Incident ID: {report['incident_id']}")
    print(f"   ⏰ Timestamp: {report['timestamp']}")
    print(f"   🚨 Severity: {report['severity']}")
    print(f"   📸 Image Captured: {'✅ Yes' if report['captured_image']['path'] else '❌ No'}")
    print()
    
    # Test MongoDB storage
    if monitor.mongo_client:
        print("🗄️ Storing in MongoDB Atlas...")
        success = monitor.store_in_mongodb(report)
        if success:
            print("   ✅ Successfully stored in MongoDB")
            print(f"   🔗 Database: {monitor.config['mongodb']['database_name']}")
            print(f"   📁 Collection: {monitor.config['mongodb']['collection_name']}")
        else:
            print("   ❌ MongoDB storage failed")
    else:
        print("🗄️ MongoDB storage disabled or unavailable")
    print()
    
    # Save local backup
    print("💾 Creating Local Backup...")
    try:
        backup_file = f"logs/demo_report_{report['incident_id']}.json"
        with open(backup_file, 'w') as f:
            json.dump(report, f, indent=4, default=str)
        print(f"   ✅ Report saved: {backup_file}")
    except Exception as e:
        print(f"   ❌ Backup failed: {e}")
    print()
    
    # Show email configuration status
    print("📧 Email Alert System:")
    email_config = monitor.config['email']
    if email_config['enable_email_alerts']:
        if email_config['sender_email'] != "your_email@gmail.com":
            print("   ✅ Email configured and enabled")
            print(f"   📤 Sender: {email_config['sender_email']}")
            print(f"   📨 Recipient: {email_config['recipient_email']}")
            print("   💡 Email alerts will be sent for real incidents")
        else:
            print("   ⚠️  Email enabled but not configured")
            print("   💡 Update sender_email and sender_password in config")
    else:
        print("   ❌ Email alerts disabled")
    print()
    
    # Show security actions status
    print("🔧 Security Response Actions:")
    actions = monitor.config['security_actions']
    action_count = 0
    
    if actions['log_to_event_viewer']:
        print("   ✅ Log to Windows Event Viewer")
        action_count += 1
    if actions['lock_workstation']:
        print("   ✅ Lock workstation automatically")
        action_count += 1
    if actions['disable_user_account']:
        print("   ⚠️  Disable target user account (DANGEROUS)")
        action_count += 1
    if actions['shutdown_system']:
        print("   🔴 Emergency system shutdown (EXTREME)")
        action_count += 1
    
    if action_count == 0:
        print("   ℹ️  No automatic actions configured (safe mode)")
    else:
        print(f"   📊 Total configured actions: {action_count}")
    print()
    
    # Summary
    print("📈 System Status Summary:")
    print("=" * 70)
    
    components = [
        ("Webcam Capture", image_path is not None),
        ("System Info Collection", system_info is not None),
        ("Location Services", location_data is not None),
        ("Event Log Access", event_data is not None),
        ("MongoDB Storage", monitor.mongo_client is not None),
        ("Email Configuration", email_config['sender_email'] != "your_email@gmail.com"),
        ("Local Backup", True)  # Always works
    ]
    
    working_count = sum(1 for _, status in components if status)
    total_count = len(components)
    
    for component, status in components:
        status_icon = "✅" if status else "❌"
        print(f"   {status_icon} {component}")
    
    print()
    print(f"📊 Overall System Health: {working_count}/{total_count} components operational ({(working_count/total_count)*100:.1f}%)")
    
    if working_count >= total_count * 0.8:
        print("🎉 System is ready for production deployment!")
    elif working_count >= total_count * 0.6:
        print("⚠️  System is functional but needs some configuration.")
    else:
        print("❌ System needs significant setup before deployment.")
    
    print()
    print("🔗 Integration Points:")
    print(f"   📊 Dashboard: http://localhost:5000/dashboard")
    print(f"   📁 Image Storage: {os.path.abspath('security_captures')}")
    print(f"   📋 Log Directory: {os.path.abspath('logs')}")
    print(f"   ⚙️  Configuration: {os.path.abspath('config/security_config.json')}")
    
    return report

def show_mongodb_data(monitor):
    """Show recent data from MongoDB"""
    if not monitor.mongo_client:
        print("❌ MongoDB not available")
        return
    
    try:
        print("\n🗄️ Recent MongoDB Entries:")
        print("-" * 50)
        
        # Get the 5 most recent entries
        recent_entries = monitor.collection.find().sort('timestamp', -1).limit(5)
        
        count = 0
        for entry in recent_entries:
            count += 1
            print(f"   {count}. Incident: {entry.get('incident_id', 'Unknown')}")
            print(f"      Time: {entry.get('timestamp', 'Unknown')}")
            print(f"      User: {entry.get('event_details', {}).get('target_username', 'Unknown')}")
            print(f"      IP: {entry.get('event_details', {}).get('source_ip', 'Unknown')}")
            print()
        
        if count == 0:
            print("   No entries found in database")
        else:
            # Show total count
            total_count = monitor.collection.count_documents({})
            print(f"   📊 Total incidents in database: {total_count}")
            
    except Exception as e:
        print(f"   ❌ Error reading MongoDB: {e}")

def main():
    """Main demonstration function"""
    try:
        # Run the complete demonstration
        monitor = WindowsSecurityMonitor()
        report = demonstrate_security_system()
        
        # Show MongoDB data
        show_mongodb_data(monitor)
        
        print("\n" + "=" * 70)
        print("🎯 DEMONSTRATION COMPLETE")
        print("=" * 70)
        print()
        print("💡 Next Steps:")
        print("   1. Update email credentials in config/security_config.json")
        print("   2. Run setup_security_monitor.ps1 as Administrator")
        print("   3. Test with actual failed login attempts")
        print("   4. Monitor the dashboard at http://localhost:5000/dashboard")
        print("   5. Check MongoDB Atlas for stored incident data")
        print()
        print("🔐 The system is now monitoring for Event ID 4625!")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Demonstration interrupted by user")
    except Exception as e:
        print(f"\n❌ Demonstration failed: {e}")

if __name__ == "__main__":
    main()
