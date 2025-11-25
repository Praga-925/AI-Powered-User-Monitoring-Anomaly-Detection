#!/usr/bin/env python3
"""
Quick test script to verify threat generation is working
Run this to check if threats are being created in MongoDB
"""

print("="*80)
print("🧪 TESTING THREAT GENERATION SYSTEM")
print("="*80)

# Test 1: Import modules
print("\n1️⃣ Testing imports...")
try:
    from threat_simulator import ThreatSimulator
    print("   ✅ threat_simulator imported successfully")
except Exception as e:
    print(f"   ❌ Failed to import threat_simulator: {e}")
    exit(1)

try:
    from mongodb_manager import get_mongodb_manager
    print("   ✅ mongodb_manager imported successfully")
except Exception as e:
    print(f"   ❌ Failed to import mongodb_manager: {e}")
    exit(1)

# Test 2: Create simulator
print("\n2️⃣ Creating threat simulator...")
try:
    simulator = ThreatSimulator()
    print("   ✅ ThreatSimulator created successfully")
except Exception as e:
    print(f"   ❌ Failed to create simulator: {e}")
    exit(1)

# Test 3: Check MongoDB connection
print("\n3️⃣ Testing MongoDB connection...")
try:
    mongodb_manager = get_mongodb_manager()
    count_before = mongodb_manager.threat_logs.count_documents({})
    print(f"   ✅ Connected to MongoDB")
    print(f"   📊 Current threats in database: {count_before}")
except Exception as e:
    print(f"   ❌ MongoDB connection failed: {e}")
    exit(1)

# Test 4: Generate threats
print("\n4️⃣ Generating 5 test threats...")
try:
    result = simulator.generate_threat_burst(5)
    print(f"   ✅ Generated {result} threats successfully")
except Exception as e:
    print(f"   ❌ Failed to generate threats: {e}")
    exit(1)

# Test 5: Verify threats were stored
print("\n5️⃣ Verifying threats were stored in MongoDB...")
try:
    count_after = mongodb_manager.threat_logs.count_documents({})
    new_threats = count_after - count_before
    print(f"   📊 Threats after generation: {count_after}")
    print(f"   ➕ New threats added: {new_threats}")
    
    if new_threats >= 5:
        print(f"   ✅ SUCCESS! {new_threats} threats were stored correctly")
    else:
        print(f"   ⚠️  Warning: Expected 5+ threats, only found {new_threats} new ones")
except Exception as e:
    print(f"   ❌ Failed to verify: {e}")
    exit(1)

# Test 6: Show sample threats
print("\n6️⃣ Sample threats from database:")
try:
    from datetime import datetime, timedelta
    recent_time = datetime.now() - timedelta(minutes=5)
    recent_threats = list(mongodb_manager.threat_logs.find({
        'timestamp': {'$gte': recent_time}
    }).sort('timestamp', -1).limit(3))
    
    if recent_threats:
        for i, threat in enumerate(recent_threats, 1):
            print(f"\n   Threat #{i}:")
            print(f"   - App: {threat.get('app_name', 'Unknown')}")
            print(f"   - Risk: {threat.get('risk_level', 'Unknown')}")
            print(f"   - Time: {threat.get('timestamp', 'Unknown')}")
            print(f"   - Desc: {threat.get('description', 'No description')[:60]}...")
    else:
        print("   ⚠️  No recent threats found (last 5 minutes)")
        
except Exception as e:
    print(f"   ❌ Failed to retrieve threats: {e}")

print("\n" + "="*80)
print("🎉 TEST COMPLETE!")
print("="*80)
print("\nNext steps:")
print("1. If all tests passed: Run 'python app.py' to start the web dashboard")
print("2. Open http://localhost:5000/dashboard in your browser")
print("3. You should see threat counts in the dashboard cards")
print("4. Click 'Threat Logs' to see the detailed threat table")
print("="*80)
