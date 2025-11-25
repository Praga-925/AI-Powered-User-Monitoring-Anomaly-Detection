#!/usr/bin/env python3
"""
Clear old threat data and reset for fresh monitoring
"""

import os
import json
from datetime import datetime
from mongodb_manager import MongoDBDataManager

def clear_old_data():
    """Clear old threat logs and MongoDB data"""
    print("=" * 60)
    print("🧹 CLEARING OLD DATA")
    print("=" * 60)
    
    # Files to clear
    files_to_clear = [
        'threat_logs.json',
        'behavior_logs.json',
        'system_metrics.json'
    ]
    
    for filename in files_to_clear:
        if os.path.exists(filename):
            try:
                # Backup old file
                backup_name = f"{filename}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                os.rename(filename, backup_name)
                print(f"✅ Backed up {filename} → {backup_name}")
                
                # Create empty file
                with open(filename, 'w') as f:
                    pass
                print(f"✅ Cleared {filename}")
            except Exception as e:
                print(f"❌ Error clearing {filename}: {e}")
        else:
            print(f"ℹ️  {filename} doesn't exist")
    
    # Clear MongoDB data
    try:
        print("\n🗄️  Clearing MongoDB data...")
        mongo = MongoDBDataManager()
        
        if mongo.client:
            # Clear threat logs
            result = mongo.db.threat_logs.delete_many({})
            print(f"✅ Deleted {result.deleted_count} threat logs from MongoDB")
            
            # Clear system metrics
            result = mongo.db.system_metrics.delete_many({})
            print(f"✅ Deleted {result.deleted_count} system metrics from MongoDB")
            
            # Clear user behavior logs
            result = mongo.db.user_behavior.delete_many({})
            print(f"✅ Deleted {result.deleted_count} behavior logs from MongoDB")
            
            mongo.close()
        else:
            print("❌ Could not connect to MongoDB")
    except Exception as e:
        print(f"❌ Error clearing MongoDB: {e}")
    
    print("\n" + "=" * 60)
    print("✅ OLD DATA CLEARED SUCCESSFULLY!")
    print("=" * 60)
    print("\n📝 Next steps:")
    print("1. Start the system: python master_launcher.py")
    print("2. System will begin collecting fresh data with current timestamps")
    print("3. Generate test threats: python simulate_threats.py")
    print("\n")

if __name__ == "__main__":
    response = input("⚠️  This will clear ALL old threat data. Continue? (yes/no): ")
    if response.lower() == 'yes':
        clear_old_data()
    else:
        print("❌ Operation cancelled")
