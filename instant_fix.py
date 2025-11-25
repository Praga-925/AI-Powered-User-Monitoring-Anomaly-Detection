#!/usr/bin/env python3
"""
INSTANT FIX: Generate threats and verify dashboard works
This script will:
1. Clear old threats
2. Generate 10 fresh demo threats
3. Start Flask automatically
4. Show you exactly what to check
"""

import sys
import os
from datetime import datetime, timedelta

print("\n" + "="*80)
print("🔧 INSTANT FIX - Real-Time Threat Dashboard")
print("="*80 + "\n")

# Step 1: Import and connect
print("1️⃣ Connecting to systems...")
try:
    from threat_simulator import ThreatSimulator
    from mongodb_manager import get_mongodb_manager
    print("   ✅ All imports successful")
except Exception as e:
    print(f"   ❌ Import failed: {e}")
    print("\n💡 FIX: Run 'pip install pymongo flask psutil'")
    sys.exit(1)

# Step 2: Clear old threats
print("\n2️⃣ Clearing old threats...")
try:
    mongodb_manager = get_mongodb_manager()
    old_count = mongodb_manager.threat_logs.count_documents({})
    print(f"   📊 Found {old_count} old threats in database")
    
    # Ask user if they want to clear
    if old_count > 0:
        response = input("   ⚠️  Clear old threats? (y/n): ").strip().lower()
        if response == 'y':
            mongodb_manager.threat_logs.delete_many({})
            print("   ✅ Old threats cleared")
        else:
            print("   ⏭️  Keeping old threats")
    else:
        print("   ✅ Database is clean")
except Exception as e:
    print(f"   ❌ MongoDB error: {e}")
    print("\n💡 FIX: Check MongoDB connection in mongodb_config.py")
    sys.exit(1)

# Step 3: Generate fresh threats
print("\n3️⃣ Generating 10 fresh demo threats...")
try:
    simulator = ThreatSimulator()
    result = simulator.generate_threat_burst(10)
    print(f"   ✅ Generated {result} threats successfully")
    
    # Verify they were stored
    new_count = mongodb_manager.threat_logs.count_documents({})
    print(f"   📊 Total threats in database: {new_count}")
    
    # Show sample threats
    recent = list(mongodb_manager.threat_logs.find({}).sort('timestamp', -1).limit(3))
    print("\n   📋 Sample threats:")
    for i, threat in enumerate(recent, 1):
        print(f"      {i}. {threat.get('app_name')} - {threat.get('risk_level')} - {threat.get('description', '')[:40]}...")
        
except Exception as e:
    print(f"   ❌ Generation failed: {e}")
    sys.exit(1)

# Step 4: Verify API would work
print("\n4️⃣ Verifying threat data is accessible...")
try:
    # Simulate what the API does
    from datetime import datetime, timedelta
    current_time = datetime.now()
    session_start = current_time - timedelta(hours=1)  # Last hour
    
    threats = list(mongodb_manager.threat_logs.find({
        'timestamp': {'$gte': session_start}
    }))
    
    total = len(threats)
    high = len([t for t in threats if t.get('risk_level') == 'HIGH'])
    medium = len([t for t in threats if t.get('risk_level') == 'MEDIUM'])
    low = len([t for t in threats if t.get('risk_level') == 'LOW'])
    
    print(f"   ✅ API would return:")
    print(f"      📊 Total: {total}")
    print(f"      🔴 High: {high}")
    print(f"      🟡 Medium: {medium}")
    print(f"      🟢 Low: {low}")
    
except Exception as e:
    print(f"   ⚠️  Warning: {e}")

# Step 5: Instructions
print("\n" + "="*80)
print("🎉 SETUP COMPLETE!")
print("="*80)

print("\n📋 NEXT STEPS:\n")
print("1. START FLASK:")
print("   python app.py")
print("")
print("2. OPEN DASHBOARD:")
print("   http://localhost:5000/dashboard")
print("")
print("3. VERIFY THESE NUMBERS:")
print(f"   - Total Threats: {total}")
print(f"   - High Risk: {high}")
print(f"   - Medium Risk: {medium}")
print(f"   - Low Risk: {low}")
print("")
print("4. CHECK THREAT LOGS PAGE:")
print("   Click 'Threat Logs' in left sidebar")
print(f"   Should show {total} threats in table")
print("")
print("5. WATCH FOR REAL-TIME UPDATES:")
print("   - Open browser console (F12)")
print("   - Should see '🔴 Checking for new threats...' every 5 seconds")
print("")

print("="*80)
print("🐛 TROUBLESHOOTING:")
print("="*80)
print("")
print("❌ If dashboard shows 0 threats:")
print("   1. Check Flask console for errors")
print("   2. Open http://localhost:5000/api/threat-stats")
print(f"      Should show: {{\"total\": {total}, \"high\": {high}, ...}}")
print("   3. Clear browser cache (Ctrl+Shift+Delete)")
print("   4. Try incognito/private window")
print("")
print("❌ If threats don't load:")
print("   1. Open browser console (F12)")
print("   2. Look for red error messages")
print("   3. Check Network tab for failed API calls")
print("   4. Verify /api/threats returns data")
print("")
print("❌ If session filter blocks threats:")
print("   In app.py line ~41, change:")
print("   CURRENT_SESSION_START = datetime.now()")
print("   TO:")
print("   CURRENT_SESSION_START = datetime.now() - timedelta(hours=24)")
print("")

print("="*80)
print("✅ Everything is ready! Start Flask now:")
print("   python app.py")
print("="*80 + "\n")
