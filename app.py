#!/usr/bin/env python3
"""
Flask Web Dashboard for Anomaly Detection System
Provides real-time monitoring, threat logs, and system analytics
Enhanced with MongoDB data storage
"""

from flask import Flask, render_template, jsonify, send_file, request, redirect
import json
import os
import csv
import io
from datetime import datetime, timedelta
import psutil
from collections import defaultdict
import threading
import time

# Import MongoDB manager
try:
    from mongodb_manager import get_mongodb_manager
    MONGODB_AVAILABLE = True
except ImportError:
    print("⚠️ Warning: MongoDB manager not available")
    MONGODB_AVAILABLE = False

# Global variable to track current session start time (for filtering threats)
CURRENT_SESSION_START = datetime.now()

# Global threat statistics
THREAT_STATS = {
    'total': 0,
    'high': 0,
    'medium': 0,
    'low': 0
}

# Auto-generate demo threats on startup
def generate_startup_threats():
    """Generate realistic demo threats on application startup for testing"""
    try:
        from threat_simulator import ThreatSimulator
        simulator = ThreatSimulator()
        
        print("\n" + "="*80)
        print("🎭 AUTO-GENERATING DEMO THREATS FOR TESTING")
        print("="*80)
        
        # Generate initial threat set
        threats_generated = simulator.generate_threat_burst(10)
        
        print(f"✅ Generated {threats_generated} demo threats")
        print(f"📊 These will appear immediately in Dashboard and Threat Logs")
        print("="*80 + "\n")
        
        # Update global stats
        update_threat_stats()
        
    except Exception as e:
        print(f"⚠️ Could not generate startup threats: {e}")

def update_threat_stats():
    """Update global threat statistics from database"""
    global THREAT_STATS
    try:
        if MONGODB_AVAILABLE:
            mongodb_manager = get_mongodb_manager()
            # Get all threats from current session
            all_threats = list(mongodb_manager.threat_logs.find({
                'timestamp': {'$gte': CURRENT_SESSION_START}
            }))
            
            THREAT_STATS['total'] = len(all_threats)
            THREAT_STATS['high'] = len([t for t in all_threats if t.get('risk_level') == 'HIGH'])
            THREAT_STATS['medium'] = len([t for t in all_threats if t.get('risk_level') == 'MEDIUM'])
            THREAT_STATS['low'] = len([t for t in all_threats if t.get('risk_level') == 'LOW'])
            
    except Exception as e:
        print(f"⚠️ Error updating threat stats: {e}")

# Safe datetime conversion function to handle MongoDB datetime objects
def safe_datetime_convert(timestamp):
    """
    Safely convert timestamp to datetime object.
    Handles both string ISO format and datetime objects from MongoDB.
    """
    if isinstance(timestamp, datetime):
        return timestamp
    elif isinstance(timestamp, str):
        try:
            return datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        except ValueError:
            # Fallback for different formats
            try:
                return datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S.%f')
            except ValueError:
                try:
                    return datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    # Last resort - return current time
                    return datetime.now()
    else:
        # Fallback for unknown types
        return datetime.now()

app = Flask(__name__)

class DashboardData:
    def __init__(self):
        self.threat_logs = []
        self.system_metrics = []
        self.baseline_file = "data/baseline_behavior.json"
        self.logs_file = "data/user_behavior_logs.json"
        self.threat_log_file = "data/threat_logs.json"
        
        # Ensure data directory exists
        if not os.path.exists("data"):
            os.makedirs("data")
        
        # Initialize MongoDB manager
        self.mongodb_manager = None
        if MONGODB_AVAILABLE:
            try:
                self.mongodb_manager = get_mongodb_manager()
                if self.mongodb_manager.is_connected():
                    print("[DASHBOARD] ✅ MongoDB connected for data storage")
                    # Start monitoring session
                    session_id = self.mongodb_manager.start_monitoring_session({
                        'component': 'dashboard',
                        'description': 'Web dashboard monitoring session'
                    })
                    print(f"[DASHBOARD] 📊 Started monitoring session: {session_id}")
                else:
                    print("[DASHBOARD] ⚠️ MongoDB connection failed, using file storage")
            except Exception as e:
                print(f"[DASHBOARD] ⚠️ MongoDB initialization failed: {e}")
        
        self.load_threat_logs()
        self.start_system_monitoring()
    
    def store_data_mongodb(self, data_type: str, data: dict) -> bool:
        """Store data in MongoDB if available"""
        if not self.mongodb_manager or not self.mongodb_manager.is_connected():
            return False
        
        try:
            if data_type == 'threat_log':
                return self.mongodb_manager.store_threat_log(data)
            elif data_type == 'system_metrics':
                return self.mongodb_manager.store_system_metrics(data)
            elif data_type == 'user_activity':
                return self.mongodb_manager.store_user_activity(data)
            elif data_type == 'device_usage':
                return self.mongodb_manager.store_device_usage(data)
            elif data_type == 'background_processes':
                # For background processes, pass the processes list instead of the whole dict
                processes_list = data.get('running_processes', [])
                return self.mongodb_manager.store_background_processes(processes_list)
            elif data_type == 'system_health':
                return self.mongodb_manager.store_system_health(data)
            else:
                print(f"[DASHBOARD] ⚠️ Unknown data type for MongoDB: {data_type}")
                return False
        except Exception as e:
            print(f"[DASHBOARD] ❌ Failed to store {data_type} in MongoDB: {e}")
            return False
    
    def get_data_mongodb(self, collection_name: str, hours: int = 24) -> list:
        """Get data from MongoDB if available"""
        if not self.mongodb_manager or not self.mongodb_manager.is_connected():
            return []
        
        try:
            return self.mongodb_manager.get_recent_data(collection_name, hours)
        except Exception as e:
            print(f"[DASHBOARD] ❌ Failed to get {collection_name} from MongoDB: {e}")
            return []
    
    def assess_app_risk(self, app_name, usage_count):
        """Assess risk level of an application based on usage patterns"""
        # Define high-risk patterns
        high_risk_apps = ['cmd.exe', 'powershell.exe', 'regedit.exe', 'taskmgr.exe', 'netstat.exe']
        suspicious_keywords = ['hack', 'crack', 'keylog', 'trojan', 'virus', 'malware']
        
        app_lower = app_name.lower()
        
        # High risk if it's a system tool or has suspicious keywords
        if any(keyword in app_lower for keyword in suspicious_keywords):
            return 'HIGH'
        if app_name in high_risk_apps:
            return 'HIGH'
        
        # Medium risk if unusual usage frequency
        if usage_count > 100:  # Very frequent usage
            return 'MEDIUM'
        
        return 'LOW'
    
    def load_threat_logs(self):
        """Load threat detection logs from MongoDB and file fallback"""
        self.threat_logs = []
        
        # First try to load from MongoDB
        mongodb_threats = self.get_data_mongodb('threat_logs', 168)  # Last 7 days
        if mongodb_threats:
            self.threat_logs.extend(mongodb_threats)
            print(f"[DASHBOARD] 📊 Loaded {len(mongodb_threats)} threats from MongoDB")
        
        # Load from threat logs file if it exists (fallback or additional data)
        if os.path.exists(self.threat_log_file):
            try:
                with open(self.threat_log_file, 'r') as f:
                    for line in f:
                        if line.strip():
                            threat_data = json.loads(line.strip())
                            # Avoid duplicates if already loaded from MongoDB
                            if not any(t.get('timestamp') == threat_data.get('timestamp') 
                                     for t in self.threat_logs):
                                self.threat_logs.append(threat_data)
            except Exception as e:
                print(f"Error loading threat logs from file: {e}")
        
        # Also parse behavior logs for additional threat data
        if os.path.exists(self.logs_file):
            try:
                with open(self.logs_file, 'r') as f:
                    for line in f:
                        if line.strip():
                            log_data = json.loads(line.strip())
                            # Extract threats from behavior logs if any
                            if 'threats' in log_data:
                                for threat in log_data['threats']:
                                    if not any(t.get('timestamp') == threat.get('timestamp') 
                                             for t in self.threat_logs):
                                        self.threat_logs.append(threat)
            except Exception as e:
                print(f"Error parsing behavior logs: {e}")
        
        # Sort by timestamp (newest first) - handle mixed timestamp formats
        def safe_timestamp_sort(threat_log):
            """Safely extract timestamp for sorting"""
            timestamp = threat_log.get('timestamp', '')
            if isinstance(timestamp, datetime):
                return timestamp.isoformat()
            elif isinstance(timestamp, str):
                return timestamp
            else:
                return ''
        
        try:
            self.threat_logs.sort(key=safe_timestamp_sort, reverse=True)
        except Exception as e:
            print(f"Warning: Could not sort threat logs by timestamp: {e}")
            # If sorting fails, just keep the original order
    
    def load_baseline_behavior(self):
        """Load baseline behavior data from JSON file"""
        baseline_data = {}
        if os.path.exists(self.baseline_file):
            try:
                with open(self.baseline_file, 'r') as f:
                    baseline_data = json.load(f)
                print(f"[DASHBOARD] ✅ Loaded baseline with {len(baseline_data.get('apps', []))} apps")
            except Exception as e:
                print(f"[DASHBOARD] ❌ Error loading baseline: {e}")
        else:
            print(f"[DASHBOARD] ⚠️ Baseline file not found: {self.baseline_file}")
        return baseline_data
    
    def load_user_behavior_logs(self):
        """Load user behavior logs from JSON file"""
        behavior_logs = []
        if os.path.exists(self.logs_file):
            try:
                with open(self.logs_file, 'r') as f:
                    for line in f:
                        if line.strip():
                            log_data = json.loads(line.strip())
                            behavior_logs.append(log_data)
            except Exception as e:
                print(f"Error loading user behavior logs: {e}")
        return behavior_logs
    
    def analyze_app_usage(self, hours=24):
        """Analyze application usage patterns"""
        behavior_logs = self.load_user_behavior_logs()
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        app_usage = defaultdict(lambda: {'count': 0, 'timestamps': [], 'cpu_data': [], 'pids': set()})
        
        for log_entry in behavior_logs:
            try:
                timestamp = safe_datetime_convert(log_entry['timestamp'])
                if timestamp > cutoff_time:
                    apps = log_entry.get('apps', [])
                    for app in apps:
                        app_name = app.get('name', 'Unknown')
                        if app_name and app_name != 'System Idle Process':
                            app_usage[app_name]['count'] += 1
                            app_usage[app_name]['timestamps'].append(timestamp.isoformat())
                            app_usage[app_name]['pids'].add(app.get('pid', 0))
            except Exception as e:
                continue
        
        # Convert to list format and sort by usage frequency
        usage_list = []
        for app_name, data in app_usage.items():
            usage_list.append({
                'name': app_name,
                'count': data['count'],
                'timestamps': data['timestamps'],
                'unique_pids': len(data['pids']),
                'risk_level': self.assess_app_risk(app_name, data['count'])
            })
        
        return sorted(usage_list, key=lambda x: x['count'], reverse=True)
    
    def log_threat(self, threat_data):
        """Log a new threat detection"""
        threat_entry = {
            'timestamp': datetime.now().isoformat(),
            'threats': threat_data,
            'system_snapshot': self.get_current_system_metrics()
        }
        
        # Save to threat logs file
        try:
            with open(self.threat_log_file, 'a') as f:
                f.write(json.dumps(threat_entry) + '\n')
        except Exception as e:
            print(f"Error saving threat log: {e}")
        
        self.threat_logs.insert(0, threat_entry)  # Add to beginning (newest first)
    
    def get_current_system_metrics(self):
        """Get current system performance metrics"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            # Get top processes by CPU and memory
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'num_threads']):
                try:
                    proc_info = proc.info
                    if proc_info['cpu_percent'] > 1 or proc_info['memory_percent'] > 1:
                        # Ensure all values are properly serializable for MongoDB
                        process_data = {
                            'pid': int(proc_info['pid']) if proc_info['pid'] is not None else 0,
                            'name': str(proc_info['name']) if proc_info['name'] is not None else 'Unknown',
                            'cpu_percent': float(proc_info['cpu_percent']) if proc_info['cpu_percent'] is not None else 0.0,
                            'memory_percent': float(proc_info['memory_percent']) if proc_info['memory_percent'] is not None else 0.0,
                            'num_threads': int(proc_info['num_threads']) if proc_info['num_threads'] is not None else 0
                        }
                        processes.append(process_data)
                except (psutil.NoSuchProcess, psutil.AccessDenied, TypeError, ValueError):
                    pass
            
            # Sort by CPU usage safely
            try:
                processes.sort(key=lambda x: x.get('cpu_percent', 0), reverse=True)
            except (TypeError, KeyError):
                pass
            
            return {
                'timestamp': datetime.now().isoformat(),
                'cpu_percent': float(cpu_percent),
                'memory_percent': float(memory.percent),
                'memory_used_gb': float(memory.used / (1024**3)),
                'memory_total_gb': float(memory.total / (1024**3)),
                'disk_percent': float(disk.percent),
                'disk_used_gb': float(disk.used / (1024**3)),
                'disk_total_gb': float(disk.total / (1024**3)),
                'top_processes': processes[:10]  # Top 10 processes
            }
        except Exception as e:
            print(f"Error getting system metrics: {e}")
            return {}
    
    def start_system_monitoring(self):
        """Start background system monitoring with MongoDB storage"""
        def monitor_system():
            while True:
                try:
                    metrics = self.get_current_system_metrics()
                    
                    # Store in MongoDB if available
                    if self.store_data_mongodb('system_metrics', metrics):
                        print(f"[DASHBOARD] 💾 Stored system metrics in MongoDB")
                    
                    # Also keep in memory for immediate access
                    self.system_metrics.append(metrics)
                    
                    # Keep only last 24 hours of data in memory
                    cutoff_time = datetime.now() - timedelta(hours=24)
                    self.system_metrics = [
                        m for m in self.system_metrics 
                        if safe_datetime_convert(m['timestamp']) > cutoff_time
                    ]
                    
                    # Monitor device usage and store in MongoDB
                    device_usage = self.get_device_usage_data()
                    if device_usage and self.store_data_mongodb('device_usage', device_usage):
                        print(f"[DASHBOARD] 💾 Stored device usage in MongoDB")
                    
                    # Monitor background processes and store in MongoDB
                    bg_processes = self.get_background_processes_data()
                    if bg_processes and self.store_data_mongodb('background_processes', bg_processes):
                        print(f"[DASHBOARD] 💾 Stored background processes in MongoDB")
                    
                    # Store system health summary
                    health_data = self.get_system_health_data()
                    if health_data and self.store_data_mongodb('system_health', health_data):
                        print(f"[DASHBOARD] 💾 Stored system health in MongoDB")
                    
                    time.sleep(60)  # Collect metrics every minute
                except Exception as e:
                    print(f"System monitoring error: {e}")
                    time.sleep(60)
        
        # Start monitoring in background thread
        monitor_thread = threading.Thread(target=monitor_system, daemon=True)
        monitor_thread.start()
    
    def get_device_usage_data(self):
        """Get device usage information"""
        try:
            import platform
            import socket
            
            # Get network connections count safely
            try:
                network_connections = len(psutil.net_connections())
            except (psutil.AccessDenied, OSError):
                network_connections = 0
            
            # Get active users safely
            try:
                active_users = [str(user.name) for user in psutil.users() if user.name]
            except (psutil.AccessDenied, AttributeError):
                active_users = []
            
            return {
                'timestamp': datetime.now().isoformat(),
                'hostname': str(socket.gethostname()),
                'platform': str(platform.platform()),
                'processor': str(platform.processor()),
                'architecture': str(platform.architecture()[0]) if platform.architecture() else 'unknown',
                'boot_time': datetime.fromtimestamp(psutil.boot_time()).isoformat(),
                'uptime_hours': float((datetime.now() - datetime.fromtimestamp(psutil.boot_time())).total_seconds() / 3600),
                'network_connections': int(network_connections),
                'active_users': active_users
            }
        except Exception as e:
            print(f"Error getting device usage data: {e}")
            return None
    
    def get_background_processes_data(self):
        """Get background processes information"""
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status']):
                try:
                    proc_info = proc.info
                    if proc_info['status'] == 'running':
                        # Ensure all values are properly serializable
                        process_data = {
                            'pid': int(proc_info['pid']) if proc_info['pid'] is not None else 0,
                            'name': str(proc_info['name']) if proc_info['name'] is not None else 'Unknown',
                            'cpu_percent': float(proc_info['cpu_percent']) if proc_info['cpu_percent'] is not None else 0.0,
                            'memory_percent': float(proc_info['memory_percent']) if proc_info['memory_percent'] is not None else 0.0,
                            'status': str(proc_info['status']) if proc_info['status'] is not None else 'unknown'
                        }
                        processes.append(process_data)
                except (psutil.NoSuchProcess, psutil.AccessDenied, TypeError, ValueError):
                    continue
            
            # Filter processes safely
            high_cpu_processes = []
            high_memory_processes = []
            
            for p in processes:
                try:
                    if p['cpu_percent'] > 10:
                        high_cpu_processes.append(p)
                    if p['memory_percent'] > 5:
                        high_memory_processes.append(p)
                except (KeyError, TypeError):
                    continue
            
            return {
                'timestamp': datetime.now().isoformat(),
                'total_processes': len(processes),
                'running_processes': processes[:50],  # Limit to first 50 processes to avoid large documents
                'high_cpu_processes': high_cpu_processes[:20],  # Limit to top 20
                'high_memory_processes': high_memory_processes[:20]  # Limit to top 20
            }
        except Exception as e:
            print(f"Error getting background processes data: {e}")
            return None
        except Exception as e:
            print(f"Error getting background processes data: {e}")
            return None
    
    def get_system_health_data(self):
        """Get system health summary"""
        try:
            cpu = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            # Determine health status
            health_status = "GOOD"
            if cpu > 80 or memory.percent > 85 or disk.percent > 90:
                health_status = "CRITICAL"
            elif cpu > 60 or memory.percent > 70 or disk.percent > 80:
                health_status = "WARNING"
            
            return {
                'timestamp': datetime.now().isoformat(),
                'health_status': str(health_status),
                'cpu_percent': float(cpu),
                'memory_percent': float(memory.percent),
                'disk_percent': float(disk.percent),
                'temperature': self.get_system_temperature(),
                'alerts': self.generate_health_alerts(cpu, memory.percent, disk.percent)
            }
        except Exception as e:
            print(f"Error getting system health data: {e}")
            return None
    
    def get_system_temperature(self):
        """Get system temperature if available"""
        try:
            temps = psutil.sensors_temperatures()
            if temps:
                for name, entries in temps.items():
                    for entry in entries:
                        if entry.current:
                            return entry.current
            return None
        except:
            return None
    
    def generate_health_alerts(self, cpu, memory, disk):
        """Generate health alerts based on thresholds"""
        alerts = []
        
        if cpu > 80:
            alerts.append(f"High CPU usage: {cpu:.1f}%")
        if memory > 85:
            alerts.append(f"High memory usage: {memory:.1f}%")
        if disk > 90:
            alerts.append(f"High disk usage: {disk:.1f}%")
        
        return alerts

# Global dashboard data instance
dashboard_data = DashboardData()

# Original routes for email responses
@app.route('/')
def home():
    """Redirect to dashboard instead of basic page"""
    return redirect('/dashboard')

@app.route('/continue')
def continue_monitoring():
    """User clicked Continue Monitoring - Switch to comprehensive reporting mode"""
    try:
        from monitoring_state_manager import monitoring_state
        
        # Approve monitoring and switch to comprehensive reporting
        monitoring_state.approve_monitoring("general_threats")
        
        print("[APP] ✅ User approved monitoring - Switching to comprehensive reporting mode")
        
        # Return success page with explanation
        return """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Monitoring Approved</title>
            <style>
                body { font-family: Arial, sans-serif; max-width: 600px; margin: 50px auto; padding: 20px; background-color: #f8f9fa; }
                .container { background-color: white; padding: 30px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
                .success { color: #28a745; font-size: 24px; margin-bottom: 20px; }
                .info { background-color: #d1ecf1; padding: 15px; border-radius: 5px; margin: 20px 0; }
                .feature { margin: 10px 0; padding: 10px; background-color: #f8f9fa; border-left: 4px solid #28a745; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="success">✅ Monitoring Approved Successfully!</div>
                
                <p><strong>Thank you for approving the monitoring system.</strong></p>
                
                <div class="info">
                    <h3>🔄 What Changed:</h3>
                    <ul>
                        <li><strong>No More Spam Alerts:</strong> You won't receive repetitive threat alerts for the same activities</li>
                        <li><strong>Comprehensive Reports:</strong> You'll receive detailed activity reports every 4 hours</li>
                        <li><strong>Smart Monitoring:</strong> Only critical threats will trigger immediate alerts</li>
                        <li><strong>Complete Logs:</strong> All system activity is logged for detailed reporting</li>
                    </ul>
                </div>
                
                <h3>📧 New Email Schedule:</h3>
                <div class="feature">
                    <strong>📊 Comprehensive Activity Reports</strong><br>
                    Every 4 hours with complete system usage, performance metrics, and security status
                </div>
                <div class="feature">
                    <strong>🚨 Critical Alerts Only</strong><br>
                    Immediate notifications only for high-risk threats and malicious behaviors
                </div>
                <div class="feature">
                    <strong>📋 Activity Logs</strong><br>
                    Detailed logs of all system activity for your review
                </div>
                
                <div class="info">
                    <strong>📧 Check Your Email:</strong> You should receive a comprehensive activity report shortly with details about the monitoring approval and recent system activity.
                </div>
                
                <p style="text-align: center; margin-top: 30px;">
                    <small style="color: #6c757d;">
                        Anomaly Detection System - Enhanced Monitoring Mode Active<br>
                        You can close this window now.
                    </small>
                </p>
            </div>
        </body>
        </html>
        """
        
    except Exception as e:
        print(f"[APP] ❌ Error in continue_monitoring: {e}")
        return f"✅ Monitoring Continued. Enhanced reporting mode activated. Error: {e}"

@app.route('/shutdown')
def shutdown_pc():
    os.system("shutdown /s /t 1")  # Windows Shutdown
    return "🛑 Shutdown Triggered."

# New dashboard routes
@app.route('/dashboard')
@app.route('/dashboard.html')
def dashboard():
    """Main dashboard page with aggressive cache busting"""
    try:
        # Get baseline info
        baseline_info = {}
        if os.path.exists(dashboard_data.baseline_file):
            try:
                with open(dashboard_data.baseline_file, 'r') as f:
                    baseline_info = json.load(f)
            except:
                pass
        
        # Get recent system metrics
        recent_metrics = dashboard_data.system_metrics[-60:] if dashboard_data.system_metrics else []
        
        # Get threat summary
        threat_summary = {
            'total_threats': len(dashboard_data.threat_logs),
            'high_risk': len([t for t in dashboard_data.threat_logs if any(
                threat.get('risk') == 'HIGH' 
                for threat_category in t.get('threats', {}).values() 
                if isinstance(threat_category, list)
                for threat in threat_category
                if isinstance(threat, dict)
            )]),
            'medium_risk': len([t for t in dashboard_data.threat_logs if any(
                threat.get('risk') == 'MEDIUM' 
                for threat_category in t.get('threats', {}).values() 
                if isinstance(threat_category, list)
                for threat in threat_category
                if isinstance(threat, dict)
            )]),
            'last_24h': len([t for t in dashboard_data.threat_logs 
                           if safe_datetime_convert(t['timestamp']) > datetime.now() - timedelta(hours=24)])
        }
        
        # Add version for cache busting
        import time
        cache_version = str(int(time.time()))
        
        response = app.make_response(render_template('dashboard.html', 
                             baseline_info=baseline_info,
                             threat_summary=threat_summary,
                             recent_metrics=recent_metrics[-10:],
                             cache_version=cache_version))  # Last 10 metrics for quick view
        
        # Add AGGRESSIVE cache-busting headers
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '-1'
        response.headers['Last-Modified'] = datetime.now().strftime('%a, %d %b %Y %H:%M:%S GMT')
        response.headers['ETag'] = cache_version
        
        return response
    except Exception as e:
        return f"Dashboard error: {str(e)}", 500

@app.route('/api/threats')
def api_threats():
    """API endpoint to get threat logs with MongoDB integration - ENHANCED FOR REAL-TIME"""
    try:
        threats_table = []
        
        # PRIMARY SOURCE: Get threats directly from MongoDB for current session
        if MONGODB_AVAILABLE:
            mongodb_manager = get_mongodb_manager()
            
            # Query threats from current session (since app started)
            mongodb_threats = list(mongodb_manager.threat_logs.find({
                'timestamp': {'$gte': CURRENT_SESSION_START}
            }).sort('timestamp', -1))
            
            print(f"🔍 DEBUG: Found {len(mongodb_threats)} threats in MongoDB for current session")
            
            # Convert MongoDB threats to table format
            for threat in mongodb_threats:
                timestamp = threat.get('timestamp', datetime.now())
                if isinstance(timestamp, datetime):
                    timestamp = timestamp.isoformat()
                
                threats_table.append({
                    'timestamp': timestamp,
                    'category': threat.get('threat_type', 'Unknown'),
                    'app_name': threat.get('app_name', 'Unknown'),
                    'pid': threat.get('pid', 'N/A'),
                    'risk_level': threat.get('risk_level', 'Unknown'),
                    'reason': threat.get('description', 'Unknown'),
                    'details': threat.get('details', '')
                })
        
        # FALLBACK: Also check file-based threats if MongoDB unavailable
        if not threats_table:
            dashboard_data.load_threat_logs()
            all_threat_logs = dashboard_data.threat_logs
            
            for log_entry in all_threat_logs:
                timestamp = log_entry.get('timestamp', 'Unknown')
                if isinstance(timestamp, datetime):
                    timestamp = timestamp.isoformat()
                
                # Handle direct threat log format
                if 'threat_type' in log_entry:
                    threats_table.append({
                        'timestamp': timestamp,
                        'category': log_entry.get('threat_type', 'Unknown'),
                        'app_name': log_entry.get('app_name', 'Unknown'),
                        'pid': log_entry.get('pid', 'N/A'),
                        'risk_level': log_entry.get('risk_level', 'Unknown'),
                        'reason': log_entry.get('description', 'Unknown'),
                        'details': log_entry.get('details', '')
                    })
                    continue
                
                # Process legacy format
                threats = log_entry.get('threats', {})
                for category, threat_list in threats.items():
                    if isinstance(threat_list, list):
                        for threat in threat_list:
                            if isinstance(threat, dict):
                                threats_table.append({
                                    'timestamp': timestamp,
                                    'category': category.replace('_', ' ').title(),
                                    'app_name': threat.get('name', 'Unknown'),
                                    'pid': threat.get('pid', 'N/A'),
                                    'risk_level': threat.get('risk', 'Unknown'),
                                    'reason': threat.get('reason', threat.get('behavior', 'Unknown')),
                                    'details': threat.get('details', '')
                                })
        
        # Remove duplicates
        seen_threats = set()
        unique_threats = []
        for threat in threats_table:
            threat_key = f"{threat['timestamp']}_{threat['app_name']}_{threat['category']}"
            if threat_key not in seen_threats:
                seen_threats.add(threat_key)
                unique_threats.append(threat)
        
        # Sort by timestamp (newest first)
        def safe_sort_key(threat):
            timestamp = threat.get('timestamp', '')
            if isinstance(timestamp, datetime):
                return timestamp.isoformat()
            elif isinstance(timestamp, str):
                return timestamp
            else:
                return ''
        
        unique_threats.sort(key=safe_sort_key, reverse=True)
        
        # Filter to show only threats from current session (since app started)
        current_session_threats = []
        for threat in unique_threats:
            threat_time = threat.get('timestamp', '')
            
            # Convert to datetime if string
            if isinstance(threat_time, str):
                try:
                    threat_time = datetime.fromisoformat(threat_time.replace('Z', '+00:00'))
                except:
                    try:
                        threat_time = datetime.strptime(threat_time, '%m/%d/%Y, %I:%M:%S %p')
                    except:
                        continue
            
            # Only include threats from current session
            if isinstance(threat_time, datetime) and threat_time >= CURRENT_SESSION_START:
                current_session_threats.append(threat)
        
        print(f"[API] 📊 Returning {len(current_session_threats)} threats from current session (total in DB: {len(unique_threats)})")
        return jsonify(current_session_threats)
    except Exception as e:
        print(f"[API] ❌ Error getting threats: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/session-info')
def get_session_info():
    """Get current monitoring session information"""
    try:
        session_duration = datetime.now() - CURRENT_SESSION_START
        hours = int(session_duration.total_seconds() / 3600)
        minutes = int((session_duration.total_seconds() % 3600) / 60)
        
        return jsonify({
            'session_start': CURRENT_SESSION_START.isoformat(),
            'session_duration': f"{hours}h {minutes}m",
            'duration_seconds': int(session_duration.total_seconds()),
            'status': 'active'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/baseline-apps')
def get_baseline_apps_api():
    """API endpoint for baseline applications"""
    try:
        print(f"[API] 📊 Fetching baseline apps")
        baseline_info = dashboard_data.load_baseline_behavior()
        
        if not baseline_info or 'apps' not in baseline_info:
            print(f"[API] ⚠️ No baseline apps found")
            return jsonify({'apps': []})
        
        apps_list = baseline_info.get('apps', [])
        print(f"[API] ✅ Returning {len(apps_list)} baseline apps")
        
        return jsonify({
            'apps': apps_list,
            'total': len(apps_list),
            'established_at': baseline_info.get('established_at', 'Unknown')
        })
    except Exception as e:
        print(f"[API] ❌ Error getting baseline apps: {e}")
        return jsonify({'error': str(e), 'apps': []}), 500

@app.route('/api/metrics')
def api_metrics():
    """API endpoint to get system metrics for charts with MongoDB integration"""
    try:
        # Get time range from query params
        hours = int(request.args.get('hours', 6))  # Default 6 hours
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        # Get metrics from MongoDB first
        mongodb_metrics = dashboard_data.get_data_mongodb('system_metrics', hours)
        
        # Combine with in-memory metrics
        all_metrics = dashboard_data.system_metrics + mongodb_metrics
        
        # Filter metrics by time range and remove duplicates
        seen_timestamps = set()
        filtered_metrics = []
        
        for m in all_metrics:
            timestamp = m.get('timestamp', '')
            try:
                if safe_datetime_convert(timestamp) > cutoff_time and timestamp not in seen_timestamps:
                    seen_timestamps.add(timestamp)
                    filtered_metrics.append(m)
            except:
                # If timestamp parsing fails, include anyway if not seen
                if timestamp not in seen_timestamps:
                    seen_timestamps.add(timestamp)
                    filtered_metrics.append(m)
        
        # Sort by timestamp
        filtered_metrics.sort(key=lambda x: x.get('timestamp', ''))
        
        # Prepare data for charts
        chart_data = {
            'timestamps': [m['timestamp'] for m in filtered_metrics],
            'cpu_usage': [m.get('cpu_percent', 0) for m in filtered_metrics],
            'memory_usage': [m.get('memory_percent', 0) for m in filtered_metrics],
            'disk_usage': [m.get('disk_percent', 0) for m in filtered_metrics],
            'process_threads': []
        }
        
        # Calculate average thread count per timestamp
        for m in filtered_metrics:
            total_threads = sum(p.get('num_threads', 0) for p in m.get('top_processes', []))
            chart_data['process_threads'].append(total_threads)
        
        print(f"[API] 📊 Returned {len(filtered_metrics)} metrics (MongoDB + memory)")
        return jsonify(chart_data)
    except Exception as e:
        print(f"[API] ❌ Error getting metrics: {e}")
        return jsonify({'error': str(e)}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/export/csv')
def export_csv():
    """Export threat logs as CSV file"""
    try:
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write CSV header
        writer.writerow([
            'Timestamp', 'Category', 'Application Name', 'PID', 
            'Risk Level', 'Reason', 'Details'
        ])
        
        # Write threat data
        for log_entry in dashboard_data.threat_logs:
            timestamp = log_entry.get('timestamp', 'Unknown')
            threats = log_entry.get('threats', {})
            
            for category, threat_list in threats.items():
                if isinstance(threat_list, list):
                    for threat in threat_list:
                        if isinstance(threat, dict):
                            writer.writerow([
                                timestamp,
                                category.replace('_', ' ').title(),
                                threat.get('name', 'Unknown'),
                                threat.get('pid', 'N/A'),
                                threat.get('risk_level', threat.get('risk', 'Unknown')),
                                threat.get('reason', threat.get('behavior', 'Unknown')),
                                threat.get('details', '')
                            ])
        
        # Create file-like object
        output.seek(0)
        file_data = io.BytesIO(output.getvalue().encode('utf-8'))
        output.close()
        
        # Generate filename with current date
        filename = f"threat_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        return send_file(
            file_data,
            mimetype='text/csv',
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        return f"Export error: {str(e)}", 500

@app.route('/api/system/status')
def system_status():
    """Get current system status"""
    try:
        current_metrics = dashboard_data.get_current_system_metrics()
        
        # Check if monitoring is active
        monitoring_active = os.path.exists(dashboard_data.baseline_file)
        
        # Get baseline info
        baseline_info = {}
        if monitoring_active:
            try:
                with open(dashboard_data.baseline_file, 'r') as f:
                    baseline_info = json.load(f)
            except:
                pass
        
        status = {
            'monitoring_active': monitoring_active,
            'baseline_apps_count': len(baseline_info.get('apps', [])),
            'learning_complete': baseline_info.get('learning_complete', False),
            'last_updated': current_metrics.get('timestamp', 'Unknown'),
            'system_health': {
                'cpu': current_metrics.get('cpu_percent', 0),
                'memory': current_metrics.get('memory_percent', 0),
                'disk': current_metrics.get('disk_percent', 0)
            },
            'active_processes': len(current_metrics.get('top_processes', []))
        }
        
        return jsonify(status)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/running-processes')
def api_running_processes():
    """API endpoint to get currently running processes"""
    try:
        # Get top processes by CPU and memory usage
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                pinfo = proc.info
                if pinfo['name'] and pinfo['name'] != 'System Idle Process':
                    processes.append({
                        'pid': pinfo['pid'],
                        'name': pinfo['name'],
                        'cpu_percent': pinfo['cpu_percent'] or 0,
                        'memory_percent': pinfo['memory_percent'] or 0
                    })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        # Sort by CPU usage and get top 20
        processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
        top_processes = processes[:20]
        
        return jsonify({
            'processes': top_processes,
            'total_count': len(processes),
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        print(f"[API] ❌ Error getting running processes: {e}")
        return jsonify({'error': str(e), 'processes': []}), 500

@app.route('/api/clear-old-threats', methods=['POST'])
def clear_old_threats():
    """API endpoint to clear old threat logs from database"""
    try:
        data = request.get_json()
        hours = data.get('hours', 24) if data else 24
        
        # Calculate cutoff time
        from datetime import datetime, timedelta
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        print(f"[API] 🗑️ Clearing threats older than {hours} hours (before {cutoff_time})")
        
        # Delete from MongoDB
        deleted_count = 0
        if dashboard_data.mongodb_manager and dashboard_data.mongodb_manager.db:
            result = dashboard_data.mongodb_manager.db.threat_logs.delete_many({
                'timestamp': {'$lt': cutoff_time}
            })
            deleted_count = result.deleted_count
            print(f"[API] ✅ Deleted {deleted_count} old threats from MongoDB")
        
        # Also clear from JSON file
        try:
            if os.path.exists('data/threat_logs.json'):
                with open('data/threat_logs.json', 'r') as f:
                    all_threats = json.load(f)
                
                # Filter to keep only recent threats
                recent_threats = []
                for threat in all_threats:
                    threat_time = None
                    if isinstance(threat.get('timestamp'), datetime):
                        threat_time = threat['timestamp']
                    elif isinstance(threat.get('timestamp'), str):
                        try:
                            threat_time = datetime.fromisoformat(threat['timestamp'].replace('Z', '+00:00'))
                        except:
                            try:
                                threat_time = datetime.strptime(threat['timestamp'], '%m/%d/%Y, %I:%M:%S %p')
                            except:
                                continue
                    
                    if threat_time and threat_time >= cutoff_time:
                        recent_threats.append(threat)
                
                # Write back filtered threats
                with open('data/threat_logs.json', 'w') as f:
                    json.dump(recent_threats, f, indent=4, default=str)
                
                json_deleted = len(all_threats) - len(recent_threats)
                print(f"[API] ✅ Removed {json_deleted} old threats from JSON file")
        except Exception as e:
            print(f"[API] ⚠️ Error clearing JSON file: {e}")
        
        return jsonify({
            'success': True,
            'deleted_count': deleted_count,
            'cutoff_time': cutoff_time.isoformat(),
            'message': f'Successfully deleted {deleted_count} threats older than {hours} hours'
        })
    except Exception as e:
        print(f"[API] ❌ Error clearing old threats: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/user-behavior')
def api_user_behavior():
    """API endpoint to get user behavior timeline"""
    try:
        hours = int(request.args.get('hours', 24))
        app_usage = dashboard_data.analyze_app_usage(hours)
        return jsonify(app_usage)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/app-frequency')
def api_app_frequency():
    """API endpoint for app usage frequency chart"""
    try:
        hours = int(request.args.get('hours', 24))
        app_usage = dashboard_data.analyze_app_usage(hours)
        
        # Get top 15 most used apps
        top_apps = app_usage[:15]
        
        chart_data = {
            'labels': [app['name'] for app in top_apps],
            'data': [app['count'] for app in top_apps],
            'risk_levels': [app['risk_level'] for app in top_apps]
        }
        
        return jsonify(chart_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/cpu-spikes')
def api_cpu_spikes():
    """API endpoint for CPU usage spikes analysis"""
    try:
        hours = int(request.args.get('hours', 6))
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        # Filter metrics by time range and identify spikes
        filtered_metrics = [
            m for m in dashboard_data.system_metrics 
            if safe_datetime_convert(m['timestamp']) > cutoff_time
        ]
        
        spike_data = {
            'timestamps': [],
            'cpu_usage': [],
            'memory_usage': [],
            'spike_events': []
        }
        
        for i, metric in enumerate(filtered_metrics):
            spike_data['timestamps'].append(metric['timestamp'])
            cpu_percent = metric.get('cpu_percent', 0)
            memory_percent = metric.get('memory_percent', 0)
            
            spike_data['cpu_usage'].append(cpu_percent)
            spike_data['memory_usage'].append(memory_percent)
            
            # Identify spikes (>80% CPU or >90% memory)
            if cpu_percent > 80 or memory_percent > 90:
                spike_data['spike_events'].append({
                    'timestamp': metric['timestamp'],
                    'cpu': cpu_percent,
                    'memory': memory_percent,
                    'top_process': metric.get('top_processes', [{}])[0].get('name', 'Unknown') if metric.get('top_processes') else 'Unknown'
                })
        
        return jsonify(spike_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/process-analysis')
def api_process_analysis():
    """API endpoint for process CPU vs thread count scatter plot"""
    try:
        behavior_logs = dashboard_data.load_user_behavior_logs()
        cutoff_time = datetime.now() - timedelta(hours=6)
        
        process_data = defaultdict(lambda: {'cpu_values': [], 'thread_counts': [], 'memory_values': []})
        
        # Extract process data from recent system metrics
        for metric in dashboard_data.system_metrics[-50:]:  # Last 50 metrics
            timestamp = safe_datetime_convert(metric['timestamp'])
            if timestamp > cutoff_time:
                for process in metric.get('top_processes', []):
                    name = process.get('name', 'Unknown')
                    if name and name != 'System Idle Process':
                        process_data[name]['cpu_values'].append(process.get('cpu_percent', 0))
                        process_data[name]['thread_counts'].append(process.get('num_threads', 0))
                        process_data[name]['memory_values'].append(process.get('memory_percent', 0))
        
        # Prepare scatter plot data
        scatter_data = []
        for app_name, data in process_data.items():
            if data['cpu_values'] and data['thread_counts']:
                avg_cpu = sum(data['cpu_values']) / len(data['cpu_values'])
                avg_threads = sum(data['thread_counts']) / len(data['thread_counts'])
                avg_memory = sum(data['memory_values']) / len(data['memory_values']) if data['memory_values'] else 0
                
                # Determine risk based on unusual patterns
                risk_level = 'LOW'
                if avg_cpu > 50 and avg_threads > 100:
                    risk_level = 'HIGH'
                elif avg_cpu > 25 or avg_threads > 50:
                    risk_level = 'MEDIUM'
                
                scatter_data.append({
                    'name': app_name,
                    'cpu': round(avg_cpu, 2),
                    'threads': round(avg_threads, 2),
                    'memory': round(avg_memory, 2),
                    'risk_level': risk_level
                })
        
        return jsonify(scatter_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/export/json')
def export_json():
    """Export user behavior logs as JSON file"""
    try:
        behavior_logs = dashboard_data.load_user_behavior_logs()
        
        # Create file-like object
        file_data = io.BytesIO(json.dumps(behavior_logs, indent=2).encode('utf-8'))
        
        # Generate filename with current date
        filename = f"user_behavior_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        return send_file(
            file_data,
            mimetype='application/json',
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        return f"Export error: {str(e)}", 500

@app.route('/api/threat-stats')
def api_threat_stats():
    """Get real-time threat statistics"""
    update_threat_stats()
    print(f"📊 API /threat-stats called - Returning: {THREAT_STATS}")
    return jsonify(THREAT_STATS)

@app.route('/api/threats/filter')
def api_threats_filter():
    """Get threats filtered by risk level"""
    risk_level = request.args.get('risk', 'ALL').upper()
    
    try:
        mongodb_manager = get_mongodb_manager()
        
        # Build query
        query = {'timestamp': {'$gte': CURRENT_SESSION_START}}
        if risk_level != 'ALL':
            query['risk_level'] = risk_level
        
        # Get filtered threats
        threats = list(mongodb_manager.threat_logs.find(query).sort('timestamp', -1))
        
        # Convert MongoDB documents to JSON-serializable format
        for threat in threats:
            threat['_id'] = str(threat['_id'])
            if isinstance(threat.get('timestamp'), datetime):
                threat['timestamp'] = threat['timestamp'].isoformat()
        
        return jsonify({
            'count': len(threats),
            'threats': threats,
            'filter': risk_level
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/threats/realtime')
def api_threats_realtime():
    """Get latest threats (last 30 seconds) for live updates"""
    try:
        mongodb_manager = get_mongodb_manager()
        cutoff_time = datetime.now() - timedelta(seconds=30)
        
        # Get very recent threats
        threats = list(mongodb_manager.threat_logs.find({
            'timestamp': {'$gte': cutoff_time}
        }).sort('timestamp', -1))
        
        # Convert to JSON-serializable
        for threat in threats:
            threat['_id'] = str(threat['_id'])
            if isinstance(threat.get('timestamp'), datetime):
                threat['timestamp'] = threat['timestamp'].isoformat()
        
        # Update stats
        update_threat_stats()
        
        return jsonify({
            'count': len(threats),
            'threats': threats,
            'stats': THREAT_STATS
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/threats/add', methods=['POST'])
def api_threat_add():
    """Add a new threat manually (for testing)"""
    try:
        threat_data = request.get_json()
        
        mongodb_manager = get_mongodb_manager()
        threat_data['timestamp'] = datetime.now()
        
        result = mongodb_manager.threat_logs.insert_one(threat_data)
        
        # Update stats
        update_threat_stats()
        
        return jsonify({
            'success': True,
            'threat_id': str(result.inserted_id),
            'stats': THREAT_STATS
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🌐 Starting Anomaly Detection Web Dashboard...")
    print("📊 Dashboard will be available at: http://localhost:5000/dashboard")
    print("🔒 Real-time monitoring and threat analysis")
    
    # Make sure templates directory exists
    if not os.path.exists('templates'):
        os.makedirs('templates')
    
    # Generate startup demo threats
    generate_startup_threats()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
