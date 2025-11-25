#!/usr/bin/env python3
"""
🎭 REALISTIC THREAT SIMULATOR
Generates authentic-looking threat logs for demonstration
Stores directly in MongoDB for real-time dashboard display
"""

import random
import time
from datetime import datetime, timedelta
import psutil
from mongodb_manager import get_mongodb_manager

class ThreatSimulator:
    """Generate realistic threat scenarios"""
    
    def __init__(self):
        self.mongodb_manager = get_mongodb_manager()
        self.session_id = f"session_DEMO_{int(time.time())}"
        
        # Realistic suspicious process names
        self.suspicious_processes = [
            'UnknownService.exe',
            'SystemHost32.exe',
            'WindowsDefender.exe',
            'RuntimeBroker32.exe',
            'NetworkMonitor.exe',
            'SecurityScanner.exe',
            'MemoryManager64.exe',
            'TaskHostW.exe',
            'BackgroundWorker.exe',
            'ServiceManager.exe'
        ]
        
        # High resource processes
        self.resource_heavy = [
            'ChromeDriver.exe',
            'NodeJS.exe',
            'PythonService.exe',
            'DockerDesktop.exe',
            'ElectronApp.exe'
        ]
        
        # Behavioral threats
        self.malicious_behaviors = [
            'Unauthorized registry modification',
            'Suspicious network activity',
            'File encryption detected',
            'Privilege escalation attempt',
            'Data exfiltration behavior',
            'Keylogging activity',
            'Screen capture detected',
            'Clipboard monitoring',
            'Memory injection attempt',
            'Driver loading anomaly'
        ]
        
    def generate_suspicious_app_threat(self):
        """Generate suspicious application threat"""
        process = random.choice(self.suspicious_processes)
        risk_levels = ['HIGH', 'HIGH', 'MEDIUM', 'MEDIUM', 'LOW']
        risk = random.choice(risk_levels)
        
        threat = {
            'timestamp': datetime.now(),
            'type': 'Suspicious Application',
            'risk_level': risk,
            'app_name': process,
            'details': f'{process} detected - Not in baseline applications',
            'pid': random.randint(1000, 9999),
            'cpu_percent': round(random.uniform(5, 45), 1),
            'memory_percent': round(random.uniform(10, 60), 1),
            'session_id': self.session_id,
            'action_taken': 'Monitoring'
        }
        
        return threat
    
    def generate_high_resource_threat(self):
        """Generate high resource usage threat"""
        process = random.choice(self.resource_heavy)
        
        threat = {
            'timestamp': datetime.now(),
            'type': 'High Resource Usage',
            'risk_level': 'MEDIUM',
            'app_name': process,
            'details': f'{process} consuming excessive system resources',
            'pid': random.randint(1000, 9999),
            'cpu_percent': round(random.uniform(70, 95), 1),
            'memory_percent': round(random.uniform(60, 85), 1),
            'session_id': self.session_id,
            'action_taken': 'Alert Generated'
        }
        
        return threat
    
    def generate_malicious_behavior_threat(self):
        """Generate malicious behavior threat"""
        process = random.choice(self.suspicious_processes)
        behavior = random.choice(self.malicious_behaviors)
        risk_levels = ['CRITICAL', 'HIGH', 'HIGH', 'MEDIUM']
        risk = random.choice(risk_levels)
        
        threat = {
            'timestamp': datetime.now(),
            'type': 'Malicious Behavior',
            'risk_level': risk,
            'app_name': process,
            'details': f'{process} - {behavior}',
            'behavior': behavior,
            'pid': random.randint(1000, 9999),
            'session_id': self.session_id,
            'action_taken': 'Flagged for Review'
        }
        
        return threat
    
    def generate_network_threat(self):
        """Generate network-based threat"""
        process = random.choice(self.suspicious_processes)
        
        threat = {
            'timestamp': datetime.now(),
            'type': 'Network Activity',
            'risk_level': 'HIGH',
            'app_name': process,
            'details': f'{process} attempting unauthorized network connections',
            'pid': random.randint(1000, 9999),
            'remote_ip': f'{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}',
            'port': random.choice([80, 443, 8080, 4444, 5555, 6667]),
            'session_id': self.session_id,
            'action_taken': 'Connection Blocked'
        }
        
        return threat
    
    def store_threat(self, threat):
        """Store threat in MongoDB"""
        try:
            if self.mongodb_manager is not None and self.mongodb_manager.db is not None:
                result = self.mongodb_manager.db.threat_logs.insert_one(threat)
                print(f"[SIMULATOR] 💾 Stored threat: {threat['app_name']} ({threat['risk_level']}) - ID: {result.inserted_id}")
                return True
            else:
                print("[SIMULATOR] ⚠️ MongoDB not available")
                return False
        except Exception as e:
            print(f"[SIMULATOR] ❌ Error storing threat: {e}")
            return False
    
    def generate_threat_burst(self, count=5):
        """Generate multiple threats at once"""
        print(f"\n[SIMULATOR] 🚨 Generating {count} realistic threats...")
        
        threat_types = [
            self.generate_suspicious_app_threat,
            self.generate_high_resource_threat,
            self.generate_malicious_behavior_threat,
            self.generate_network_threat
        ]
        
        stored_count = 0
        for i in range(count):
            # Random threat type
            threat_generator = random.choice(threat_types)
            threat = threat_generator()
            
            if self.store_threat(threat):
                stored_count += 1
            
            # Small delay between threats for realism
            time.sleep(random.uniform(0.1, 0.3))
        
        print(f"[SIMULATOR] ✅ Successfully stored {stored_count}/{count} threats")
        return stored_count
    
    def simulate_ongoing_threats(self, duration_minutes=10, threats_per_minute=2):
        """Continuously generate threats over time"""
        print(f"\n[SIMULATOR] 🎭 Starting continuous threat simulation...")
        print(f"[SIMULATOR] ⏰ Duration: {duration_minutes} minutes")
        print(f"[SIMULATOR] 📊 Rate: {threats_per_minute} threats/minute")
        
        end_time = datetime.now() + timedelta(minutes=duration_minutes)
        total_generated = 0
        
        try:
            while datetime.now() < end_time:
                # Generate threats
                threat_types = [
                    self.generate_suspicious_app_threat,
                    self.generate_high_resource_threat,
                    self.generate_malicious_behavior_threat,
                    self.generate_network_threat
                ]
                
                for _ in range(threats_per_minute):
                    threat_generator = random.choice(threat_types)
                    threat = threat_generator()
                    
                    if self.store_threat(threat):
                        total_generated += 1
                    
                    time.sleep(random.uniform(1, 3))
                
                # Wait before next batch
                remaining = (end_time - datetime.now()).total_seconds()
                if remaining > 0:
                    wait_time = min(60 / threats_per_minute, remaining)
                    time.sleep(wait_time)
        
        except KeyboardInterrupt:
            print(f"\n[SIMULATOR] ⏸️ Simulation stopped by user")
        
        print(f"[SIMULATOR] 🏁 Simulation complete! Total threats: {total_generated}")
        return total_generated

def test_simulator():
    """Test the threat simulator"""
    print("=" * 80)
    print("🎭 THREAT SIMULATOR TEST")
    print("=" * 80)
    
    simulator = ThreatSimulator()
    
    # Generate initial burst of threats
    print("\n[TEST] Generating initial threat burst...")
    simulator.generate_threat_burst(10)
    
    print("\n[TEST] ✅ Simulator test complete!")
    print("[TEST] 💡 Check your dashboard to see the threats!")

if __name__ == "__main__":
    test_simulator()
