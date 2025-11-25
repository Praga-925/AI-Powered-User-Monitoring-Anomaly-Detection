import time
import json
import psutil
import os
import threading
from datetime import datetime, timedelta
from utils import get_running_apps
from email_alert import send_alert

# Import MongoDB manager
try:
    from mongodb_manager import get_mongodb_manager
    MONGODB_AVAILABLE = True
except ImportError:
    print("⚠️ Warning: MongoDB manager not available")
    MONGODB_AVAILABLE = False

class AnomalyMonitor:
    def __init__(self):
        self.baseline_apps = set()
        self.learning_period = 2  # minutes to learn normal behavior
        self.learning_complete = False
        self.baseline_file = "data/baseline_behavior.json"
        
        # Ensure data directory exists
        if not os.path.exists("data"):
            os.makedirs("data")
        
        # Initialize MongoDB manager
        self.mongodb_manager = None
        if MONGODB_AVAILABLE:
            try:
                self.mongodb_manager = get_mongodb_manager()
                if self.mongodb_manager.is_connected():
                    print("[MONITOR] ✅ MongoDB connected for data storage")
                    # Start monitoring session
                    session_id = self.mongodb_manager.start_monitoring_session({
                        'component': 'anomaly_monitor',
                        'description': 'Main anomaly detection monitoring session'
                    })
                    print(f"[MONITOR] 📊 Started monitoring session: {session_id}")
                else:
                    print("[MONITOR] ⚠️ MongoDB connection failed, using file storage")
            except Exception as e:
                print(f"[MONITOR] ⚠️ MongoDB initialization failed: {e}")
        
        # Load existing baseline if available
        self.load_baseline()
    
    def save_baseline(self):
        """Save the learned baseline to file"""
        try:
            baseline_data = {
                "apps": list(self.baseline_apps),
                "learned_at": datetime.now().isoformat(),
                "learning_complete": self.learning_complete
            }
            with open(self.baseline_file, 'w') as f:
                json.dump(baseline_data, f, indent=2)
            print(f"[BASELINE] Saved baseline with {len(self.baseline_apps)} applications")
        except Exception as e:
            print(f"[ERROR] Failed to save baseline: {e}")
    
    def load_baseline(self):
        """Load existing baseline from file"""
        try:
            if os.path.exists(self.baseline_file):
                with open(self.baseline_file, 'r') as f:
                    baseline_data = json.load(f)
                
                self.baseline_apps = set(baseline_data.get("apps", []))
                self.learning_complete = baseline_data.get("learning_complete", False)
                learned_at = baseline_data.get("learned_at", "Unknown")
                
                if self.learning_complete and len(self.baseline_apps) > 0:
                    print(f"[BASELINE] ✅ Loaded existing baseline from {learned_at}")
                    print(f"[BASELINE] Monitoring {len(self.baseline_apps)} known applications")
                    return True
                else:
                    print("[BASELINE] Existing baseline incomplete, will re-learn")
            else:
                print("[BASELINE] No existing baseline found, will learn from scratch")
        except Exception as e:
            print(f"[ERROR] Failed to load baseline: {e}")
        
        return False
    
    def reset_baseline(self):
        """Reset the baseline and force re-learning"""
        try:
            if os.path.exists(self.baseline_file):
                os.remove(self.baseline_file)
            self.baseline_apps = set()
            self.learning_complete = False
            print("[BASELINE] Reset complete, will re-learn behavior")
        except Exception as e:
            print(f"[ERROR] Failed to reset baseline: {e}")
    
    def store_data_mongodb(self, data_type: str, data: dict) -> bool:
        """Store data in MongoDB if available"""
        if not self.mongodb_manager or not self.mongodb_manager.is_connected():
            return False
        
        try:
            if data_type == 'threat_log':
                return self.mongodb_manager.store_threat_log(data)
            elif data_type == 'user_activity':
                return self.mongodb_manager.store_user_activity(data)
            elif data_type == 'app_usage':
                return self.mongodb_manager.store_app_usage(data)
            elif data_type == 'captured_image':
                return self.mongodb_manager.store_captured_image(data)
            else:
                print(f"[MONITOR] ⚠️ Unknown data type for MongoDB: {data_type}")
                return False
        except Exception as e:
            print(f"[MONITOR] ❌ Failed to store {data_type} in MongoDB: {e}")
            return False

    def capture_behavior_snapshot(self):
        """Capture current system behavior and store in MongoDB"""
        snapshot = {
            "timestamp": datetime.now().isoformat(),
            "apps": get_running_apps()
        }
        
        # Store in file (legacy)
        with open("data/user_behavior_logs.json", "a") as f:
            f.write(json.dumps(snapshot) + "\n")
        
        # Store user activity in MongoDB
        user_activity_data = {
            'timestamp': datetime.now().isoformat(),
            'activity_type': 'behavior_snapshot',
            'apps_running': len(snapshot['apps']),
            'app_details': snapshot['apps'],
            'session_info': {
                'learning_complete': self.learning_complete,
                'baseline_apps_count': len(self.baseline_apps)
            }
        }
        
        if self.store_data_mongodb('user_activity', user_activity_data):
            print(f"[MONITOR] 💾 Stored behavior snapshot in MongoDB")
        
        # Store app usage data
        for app in snapshot['apps']:
            if 'name' in app:
                app_usage_data = {
                    'timestamp': datetime.now().isoformat(),
                    'app_name': app['name'],
                    'pid': app.get('pid'),
                    'cpu_percent': app.get('cpu_percent', 0),
                    'memory_percent': app.get('memory_percent', 0),
                    'status': app.get('status', 'running'),
                    'session_type': 'monitoring'
                }
                self.store_data_mongodb('app_usage', app_usage_data)
        
        return snapshot
    
    def learn_baseline_behavior(self):
        """Learn normal user behavior during the first few minutes"""
        print(f"[LEARNING] Starting to learn normal behavior for {self.learning_period} minutes...")
        start_time = datetime.now()
        
        while (datetime.now() - start_time).seconds < (self.learning_period * 60):
            snapshot = self.capture_behavior_snapshot()
            current_apps = set([app['name'] for app in snapshot['apps'] if 'name' in app])
            self.baseline_apps.update(current_apps)
            
            # Show progress
            elapsed = (datetime.now() - start_time).seconds
            remaining = (self.learning_period * 60) - elapsed
            print(f"[LEARNING] Progress: {elapsed//60}:{elapsed%60:02d} / {self.learning_period}:00 - Found {len(self.baseline_apps)} apps")
            
            time.sleep(30)  # Check every 30 seconds during learning
        
        self.learning_complete = True
        self.save_baseline()  # Save the learned baseline
        print(f"[LEARNING] ✅ Complete! Baseline includes {len(self.baseline_apps)} applications")
        print("[MONITORING] Now monitoring for anomalies...")
    
    def detect_anomaly(self, current_apps):
        """Detect if current behavior is anomalous - focus on real threats only"""
        if not self.learning_complete:
            return False, None
        
        current_app_names = set([app['name'] for app in current_apps if 'name' in app])
        
        # Whitelist of legitimate system processes to avoid false positives
        system_whitelist = {
            'shellexperiencehost.exe', 'explorer.exe', 'dwm.exe', 'winlogon.exe',
            'csrss.exe', 'wininit.exe', 'services.exe', 'lsass.exe', 'svchost.exe',
            'sihost.exe', 'taskhostw.exe', 'runtimebroker.exe', 'searchhost.exe',
            'startmenuexperiencehost.exe', 'textinputhost.exe', 'ctfmon.exe',
            'fontdrvhost.exe', 'conhost.exe', 'dllhost.exe', 'audiodg.exe',
            'wincomppkgs.exe', 'applicationframehost.exe', 'systemsettings.exe',
            'microsoftedge.exe', 'chrome.exe', 'firefox.exe', 'notepad.exe',
            'calculator.exe', 'mspaint.exe', 'code.exe', 'python.exe', 'pythonw.exe',
            'cmd.exe', 'powershell.exe', 'taskmgr.exe', 'regedit.exe'
        }
        
        threat_details = {
            'suspicious_apps': [],
            'high_resource_apps': [],
            'unusual_network_apps': [],
            'new_suspicious_apps': [],
            'malicious_behaviors': []
        }
        
        # 1. Check for highly suspicious applications (real malware indicators)
        high_risk_keywords = [
            'keylog', 'trojan', 'virus', 'malware', 'backdoor', 'rootkit', 
            'spyware', 'rat', 'stealer', 'injector', 'loader', 'crypter',
            'miner', 'coinminer', 'ransomware', 'worm', 'adware'
        ]
        
        medium_risk_keywords = [
            'hack', 'crack', 'exploit', 'bypass', 'cheat', 'trainer', 
            'mod', 'payload', 'shell', 'reverse', 'metasploit', 'mimikatz'
        ]
        
        for app in current_apps:
            if 'name' in app:
                app_name = app['name']
                app_name_lower = app_name.lower()
                
                # Skip whitelisted system processes
                if app_name_lower in system_whitelist:
                    continue
                
                # Check for high-risk indicators
                for keyword in high_risk_keywords:
                    if keyword in app_name_lower:
                        threat_details['suspicious_apps'].append({
                            'name': app_name,
                            'risk': 'HIGH',
                            'reason': f'Contains malware keyword: {keyword}',
                            'pid': app.get('pid', 'Unknown')
                        })
                
                # Check for medium-risk indicators
                for keyword in medium_risk_keywords:
                    if keyword in app_name_lower:
                        threat_details['suspicious_apps'].append({
                            'name': app_name,
                            'risk': 'MEDIUM',
                            'reason': f'Contains suspicious keyword: {keyword}',
                            'pid': app.get('pid', 'Unknown')
                        })
        
        # 2. Check for extremely high resource usage (potential crypto miners or malware)
        for app in current_apps:
            if 'name' in app:
                try:
                    app_name = app['name']
                    app_name_lower = app_name.lower()
                    
                    # Skip system processes
                    if app_name_lower in system_whitelist:
                        continue
                        
                    proc = psutil.Process(app['pid'])
                    cpu_percent = proc.cpu_percent()
                    memory_percent = proc.memory_percent()
                    
                    # Very high thresholds for real threats only
                    if cpu_percent > 90 or memory_percent > 80:
                        threat_details['high_resource_apps'].append({
                            'name': app_name,
                            'cpu': f"{cpu_percent:.1f}%",
                            'memory': f"{memory_percent:.1f}%",
                            'pid': app.get('pid', 'Unknown'),
                            'risk': 'HIGH' if cpu_percent > 95 or memory_percent > 90 else 'MEDIUM'
                        })
                        
                except:
                    pass
        
        # 3. Check for unusual new applications (only if many suspicious ones appear)
        new_apps = current_app_names - self.baseline_apps
        filtered_new_apps = {app for app in new_apps if app.lower() not in system_whitelist}
        
        # Only flag if there are many new suspicious apps at once
        if len(filtered_new_apps) > 10:
            suspicious_new = []
            for app_name in list(filtered_new_apps)[:20]:  # Check first 20
                app_name_lower = app_name.lower()
                
                # Check if new app has suspicious patterns
                suspicious_patterns = [
                    '.tmp', '.temp', 'temp_', 'tmp_', 'svchost', 'winlogon', 
                    'csrss', 'lsass', 'system32', 'syswow64'
                ]
                
                for pattern in suspicious_patterns:
                    if pattern in app_name_lower and app_name_lower not in system_whitelist:
                        suspicious_new.append({
                            'name': app_name,
                            'reason': f'Suspicious pattern: {pattern}',
                            'risk': 'MEDIUM'
                        })
                        break
            
            if suspicious_new:
                threat_details['new_suspicious_apps'] = suspicious_new
        
        # 4. Check for process injection or hiding techniques
        for app in current_apps:
            if 'name' in app:
                try:
                    app_name = app['name']
                    proc = psutil.Process(app['pid'])
                    
                    # Check for suspicious process behaviors
                    if hasattr(proc, 'num_threads') and proc.num_threads() > 100:
                        threat_details['malicious_behaviors'].append({
                            'name': app_name,
                            'behavior': 'Excessive threads',
                            'details': f'{proc.num_threads()} threads',
                            'risk': 'MEDIUM'
                        })
                        
                except:
                    pass
        
        # Determine if this is a real threat
        total_threats = (
            len(threat_details['suspicious_apps']) +
            len(threat_details['high_resource_apps']) +
            len(threat_details['new_suspicious_apps']) +
            len(threat_details['malicious_behaviors'])
        )
        
        if total_threats > 0:
            print(f"[THREAT DETECTED] {total_threats} security threats found!")
            for app in threat_details['suspicious_apps']:
                print(f"[THREAT] Suspicious app: {app['name']} - {app['reason']}")
            for app in threat_details['high_resource_apps']:
                print(f"[THREAT] High resource usage: {app['name']} (CPU: {app['cpu']}, Memory: {app['memory']})")
            return True, threat_details
        
        return False, None
    
    def send_anomaly_alert(self, threat_details):
        """Send email alert for detected anomaly with detailed threat information"""
        print("[ALERT] 🚨 Sending security threat detection email...")
        try:
            # Check monitoring state before sending alert
            from monitoring_state_manager import monitoring_state
            
            # Determine alert type based on threat details
            alert_type = self._determine_alert_type(threat_details)
            
            # Check if we should send this alert
            if not monitoring_state.should_send_alert(alert_type, threat_details):
                print(f"[ALERT] 📊 Alert suppressed - logging for comprehensive report instead")
                # Still log to dashboard
                self.log_threat_to_dashboard(threat_details)
                return
            
            # Get ngrok URL for email action buttons
            ngrok_url = None
            try:
                from utils import get_ngrok_url
                ngrok_url = get_ngrok_url()
                print(f"[ALERT] 🌐 Using ngrok URL: {ngrok_url}")
            except Exception as e:
                print(f"[ALERT] ⚠️ Could not get ngrok URL: {e}")
            
            from email_alert import send_threat_alert
            send_threat_alert(threat_details, ngrok_url=ngrok_url)
            
            # Also log to dashboard system
            self.log_threat_to_dashboard(threat_details)
            
            print("[ALERT] ✅ Threat alert email sent successfully!")
            
        except ImportError:
            # Fallback if monitoring state manager not available
            # Get ngrok URL for email action buttons
            ngrok_url = None
            try:
                from utils import get_ngrok_url
                ngrok_url = get_ngrok_url()
                print(f"[ALERT] 🌐 Using ngrok URL: {ngrok_url}")
            except Exception as e:
                print(f"[ALERT] ⚠️ Could not get ngrok URL: {e}")
            
            from email_alert import send_threat_alert
            send_threat_alert(threat_details, ngrok_url=ngrok_url)
            self.log_threat_to_dashboard(threat_details)
            print("[ALERT] ✅ Threat alert email sent successfully (fallback mode)")
            
        except Exception as e:
            print(f"[ERROR] Failed to send alert email: {e}")
    
    def _determine_alert_type(self, threat_details):
        """Determine the type of alert based on threat details"""
        if threat_details.get('malicious_behaviors'):
            return "malicious_behavior"
        elif threat_details.get('new_suspicious_apps'):
            return "new_suspicious_apps"
        elif threat_details.get('suspicious_apps'):
            return "suspicious_apps"
        elif threat_details.get('high_resource_apps'):
            return "high_resource_usage"
        else:
            return "general_threat"
    
    def log_threat_to_dashboard(self, threat_details):
        """Log threat to dashboard system and MongoDB"""
        try:
            threat_log_file = "data/threat_logs.json"
            threat_entry = {
                'timestamp': datetime.now().isoformat(),
                'threats': threat_details,
                'system_snapshot': {
                    'timestamp': datetime.now().isoformat(),
                    'total_processes': len(psutil.pids()),
                    'cpu_percent': psutil.cpu_percent(),
                    'memory_percent': psutil.virtual_memory().percent
                }
            }
            
            # Append to threat logs file (legacy)
            with open(threat_log_file, 'a') as f:
                f.write(json.dumps(threat_entry) + '\n')
            
            # Store individual threats in MongoDB
            for threat_type, threat_list in threat_details.items():
                if isinstance(threat_list, list):
                    for threat in threat_list:
                        if isinstance(threat, dict):
                            threat_log_data = {
                                'timestamp': datetime.now().isoformat(),
                                'threat_type': threat_type,
                                'app_name': threat.get('name', 'Unknown'),
                                'pid': threat.get('pid', 'N/A'),
                                'risk_level': threat.get('risk', 'Unknown'),
                                'description': threat.get('reason', threat.get('behavior', 'Unknown')),
                                'details': threat.get('details', ''),
                                'system_snapshot': threat_entry['system_snapshot']
                            }
                            
                            if self.store_data_mongodb('threat_log', threat_log_data):
                                print(f"[MONITOR] 💾 Stored {threat_type} threat in MongoDB: {threat.get('name', 'Unknown')}")
            
            print(f"[DASHBOARD] Threat logged to dashboard system and MongoDB")
            
        except Exception as e:
            print(f"[ERROR] Failed to log threat to dashboard: {e}")
    
    def monitor(self):
        """Main monitoring loop"""
        print("=" * 60)
        print("🛡️  ANOMALY DETECTION MONITOR")
        print("=" * 60)
        
        # Check if we need to learn or if we can use existing baseline
        if not self.learning_complete:
            # Start learning in a separate thread
            learning_thread = threading.Thread(target=self.learn_baseline_behavior)
            learning_thread.daemon = True
            learning_thread.start()
        else:
            print(f"[MONITORING] Using existing baseline with {len(self.baseline_apps)} applications")
            print("[MONITORING] Monitoring for anomalies...")
        
        # Main monitoring loop
        while True:
            try:
                snapshot = self.capture_behavior_snapshot()
                
                if self.learning_complete:
                    is_threat, threat_details = self.detect_anomaly(snapshot['apps'])
                    if is_threat:
                        self.send_anomaly_alert(threat_details)
                    else:
                        # Periodic status update
                        current_time = datetime.now()
                        if current_time.second == 0:  # Every minute on the minute
                            print(f"[MONITORING] ✅ System secure - {current_time.strftime('%H:%M:%S')}")
                
                time.sleep(60)  # Check every minute
                
            except KeyboardInterrupt:
                print("\n[MONITORING] 🛑 Stopped by user")
                break
            except Exception as e:
                print(f"[ERROR] Monitoring error: {e}")
                time.sleep(60)

def monitor():
    """Legacy function for backward compatibility"""
    anomaly_monitor = AnomalyMonitor()
    anomaly_monitor.monitor()

if __name__ == "__main__":
    # Command line options
    import sys
    if len(sys.argv) > 1:
        if sys.argv[1] == "--reset-baseline":
            monitor = AnomalyMonitor()
            monitor.reset_baseline()
            print("Baseline reset. Run without arguments to start monitoring.")
            exit(0)
    
    monitor()
