#!/usr/bin/env python3
"""
Daily Usage Summary Generator
Collects and summarizes daily system usage, activity, and security data
"""

import psutil
import json
import os
from datetime import datetime, timedelta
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

class DailySummaryGenerator:
    def __init__(self):
        self.mongodb_manager = None
        if MONGODB_AVAILABLE:
            try:
                self.mongodb_manager = get_mongodb_manager()
                if self.mongodb_manager.is_connected():
                    print("[DAILY-SUMMARY] ✅ MongoDB connected")
                else:
                    print("[DAILY-SUMMARY] ⚠️ MongoDB connection failed")
            except Exception as e:
                print(f"[DAILY-SUMMARY] ⚠️ MongoDB initialization failed: {e}")
        
        self.last_summary_date = None
        self.start_daily_summary_scheduler()
    
    def collect_daily_data(self, target_date=None):
        """Collect all daily data for summary"""
        if target_date is None:
            target_date = datetime.now().date()
        
        target_date_str = target_date.strftime('%Y-%m-%d')
        print(f"[DAILY-SUMMARY] 📊 Collecting data for {target_date_str}")
        
        summary_data = {
            'date': target_date_str,
            'generated_at': datetime.now().isoformat(),
            'system_usage': self.collect_system_usage_data(target_date),
            'app_usage': self.collect_app_usage_data(target_date),
            'security_events': self.collect_security_events_data(target_date),
            'login_activity': self.collect_login_activity_data(target_date),
            'captured_images': self.collect_captured_images_data(target_date),
            'device_info': self.collect_device_info_data(),
            'daily_stats': self.calculate_daily_stats(target_date)
        }
        
        return summary_data
    
    def collect_system_usage_data(self, target_date):
        """Collect system performance data for the day"""
        try:
            if not self.mongodb_manager or not self.mongodb_manager.is_connected():
                return self.collect_system_usage_from_files(target_date)
            
            # Get system metrics from MongoDB
            start_time = datetime.combine(target_date, datetime.min.time())
            end_time = start_time + timedelta(days=1)
            
            collection = self.mongodb_manager.db['system_metrics']
            cursor = collection.find({
                'timestamp': {
                    '$gte': start_time.isoformat(),
                    '$lt': end_time.isoformat()
                }
            })
            
            metrics = list(cursor)
            
            if not metrics:
                return self.collect_system_usage_from_files(target_date)
            
            # Calculate statistics
            cpu_values = [m.get('cpu_percent', 0) for m in metrics]
            memory_values = [m.get('memory_percent', 0) for m in metrics]
            disk_values = [m.get('disk_percent', 0) for m in metrics]
            
            return {
                'total_measurements': len(metrics),
                'cpu_stats': {
                    'average': sum(cpu_values) / len(cpu_values) if cpu_values else 0,
                    'max': max(cpu_values) if cpu_values else 0,
                    'min': min(cpu_values) if cpu_values else 0
                },
                'memory_stats': {
                    'average': sum(memory_values) / len(memory_values) if memory_values else 0,
                    'max': max(memory_values) if memory_values else 0,
                    'min': min(memory_values) if memory_values else 0
                },
                'disk_stats': {
                    'average': sum(disk_values) / len(disk_values) if disk_values else 0,
                    'max': max(disk_values) if disk_values else 0,
                    'min': min(disk_values) if disk_values else 0
                },
                'peak_usage_times': self.find_peak_usage_times(metrics)
            }
            
        except Exception as e:
            print(f"[DAILY-SUMMARY] ❌ Error collecting system usage: {e}")
            return self.collect_system_usage_from_files(target_date)
    
    def collect_system_usage_from_files(self, target_date):
        """Fallback method to collect system usage from local files"""
        try:
            # Get current system info as fallback
            cpu = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            return {
                'total_measurements': 1,
                'cpu_stats': {'average': cpu, 'max': cpu, 'min': cpu},
                'memory_stats': {'average': memory.percent, 'max': memory.percent, 'min': memory.percent},
                'disk_stats': {'average': disk.percent, 'max': disk.percent, 'min': disk.percent},
                'source': 'current_snapshot'
            }
        except Exception as e:
            print(f"[DAILY-SUMMARY] ❌ Error collecting system usage from files: {e}")
            return {}
    
    def collect_app_usage_data(self, target_date):
        """Collect application usage data for the day"""
        try:
            if not self.mongodb_manager or not self.mongodb_manager.is_connected():
                return self.collect_app_usage_from_files(target_date)
            
            # Get app usage from MongoDB
            start_time = datetime.combine(target_date, datetime.min.time())
            end_time = start_time + timedelta(days=1)
            
            collection = self.mongodb_manager.db['app_usage']
            cursor = collection.find({
                'timestamp': {
                    '$gte': start_time.isoformat(),
                    '$lt': end_time.isoformat()
                }
            })
            
            app_usage = defaultdict(lambda: {'count': 0, 'total_cpu': 0, 'total_memory': 0})
            
            for record in cursor:
                app_name = record.get('app_name', 'Unknown')
                app_usage[app_name]['count'] += 1
                app_usage[app_name]['total_cpu'] += record.get('cpu_percent', 0)
                app_usage[app_name]['total_memory'] += record.get('memory_percent', 0)
            
            # Convert to summary format
            app_summary = []
            for app_name, stats in app_usage.items():
                app_summary.append({
                    'app_name': app_name,
                    'usage_count': stats['count'],
                    'avg_cpu': stats['total_cpu'] / stats['count'] if stats['count'] > 0 else 0,
                    'avg_memory': stats['total_memory'] / stats['count'] if stats['count'] > 0 else 0
                })
            
            # Sort by usage count
            app_summary.sort(key=lambda x: x['usage_count'], reverse=True)
            
            return {
                'total_apps': len(app_summary),
                'most_used_apps': app_summary[:10],  # Top 10
                'all_apps': app_summary
            }
            
        except Exception as e:
            print(f"[DAILY-SUMMARY] ❌ Error collecting app usage: {e}")
            return self.collect_app_usage_from_files(target_date)
    
    def collect_app_usage_from_files(self, target_date):
        """Fallback method to collect app usage from local files"""
        try:
            # Get currently running apps as fallback
            current_apps = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    proc_info = proc.info
                    if proc_info['name']:
                        current_apps.append({
                            'app_name': proc_info['name'],
                            'usage_count': 1,
                            'avg_cpu': proc_info['cpu_percent'] or 0,
                            'avg_memory': proc_info['memory_percent'] or 0
                        })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            return {
                'total_apps': len(current_apps),
                'most_used_apps': current_apps[:10],
                'source': 'current_snapshot'
            }
        except Exception as e:
            print(f"[DAILY-SUMMARY] ❌ Error collecting app usage from files: {e}")
            return {}
    
    def collect_security_events_data(self, target_date):
        """Collect security events for the day"""
        try:
            if not self.mongodb_manager or not self.mongodb_manager.is_connected():
                return {}
            
            # Get threat logs from MongoDB
            start_time = datetime.combine(target_date, datetime.min.time())
            end_time = start_time + timedelta(days=1)
            
            collection = self.mongodb_manager.db['threat_logs']
            cursor = collection.find({
                'timestamp': {
                    '$gte': start_time.isoformat(),
                    '$lt': end_time.isoformat()
                }
            })
            
            threats = list(cursor)
            
            # Categorize threats
            threat_summary = {
                'total_threats': len(threats),
                'high_risk': len([t for t in threats if t.get('risk_level') == 'HIGH']),
                'medium_risk': len([t for t in threats if t.get('risk_level') == 'MEDIUM']),
                'low_risk': len([t for t in threats if t.get('risk_level') == 'LOW']),
                'threat_types': defaultdict(int)
            }
            
            for threat in threats:
                threat_type = threat.get('threat_type', 'Unknown')
                threat_summary['threat_types'][threat_type] += 1
            
            return threat_summary
            
        except Exception as e:
            print(f"[DAILY-SUMMARY] ❌ Error collecting security events: {e}")
            return {}
    
    def collect_login_activity_data(self, target_date):
        """Collect login activity for the day"""
        try:
            if not self.mongodb_manager or not self.mongodb_manager.is_connected():
                return {}
            
            # Get login attempts from MongoDB
            start_time = datetime.combine(target_date, datetime.min.time())
            end_time = start_time + timedelta(days=1)
            
            collection = self.mongodb_manager.db['login_attempts']
            cursor = collection.find({
                'timestamp': {
                    '$gte': start_time.isoformat(),
                    '$lt': end_time.isoformat()
                }
            })
            
            login_attempts = list(cursor)
            
            return {
                'total_attempts': len(login_attempts),
                'successful_logins': len([l for l in login_attempts if l.get('success', False)]),
                'failed_attempts': len([l for l in login_attempts if not l.get('success', True)]),
                'login_times': [l.get('timestamp') for l in login_attempts]
            }
            
        except Exception as e:
            print(f"[DAILY-SUMMARY] ❌ Error collecting login activity: {e}")
            return {}
    
    def collect_captured_images_data(self, target_date):
        """Collect captured images data for the day"""
        try:
            if not self.mongodb_manager or not self.mongodb_manager.is_connected():
                return self.collect_captured_images_from_files(target_date)
            
            # Get captured images from MongoDB
            start_time = datetime.combine(target_date, datetime.min.time())
            end_time = start_time + timedelta(days=1)
            
            collection = self.mongodb_manager.db['captured_images']
            cursor = collection.find({
                'timestamp': {
                    '$gte': start_time.isoformat(),
                    '$lt': end_time.isoformat()
                }
            })
            
            images = list(cursor)
            
            # Also check pre-login captures
            prelogin_collection = self.mongodb_manager.db['prelogin_captures']
            prelogin_cursor = prelogin_collection.find({
                'timestamp': {
                    '$gte': start_time.isoformat(),
                    '$lt': end_time.isoformat()
                }
            })
            
            prelogin_captures = list(prelogin_cursor)
            
            return {
                'total_images': len(images),
                'prelogin_captures': len(prelogin_captures),
                'total_captures': len(images) + len(prelogin_captures),
                'capture_reasons': defaultdict(int),
                'image_details': images[:5]  # Latest 5 images
            }
            
        except Exception as e:
            print(f"[DAILY-SUMMARY] ❌ Error collecting captured images: {e}")
            return self.collect_captured_images_from_files(target_date)
    
    def collect_captured_images_from_files(self, target_date):
        """Fallback method to collect captured images from local files"""
        try:
            captures_dir = "captures"
            if not os.path.exists(captures_dir):
                return {'total_images': 0, 'source': 'no_captures_directory'}
            
            # Count files in captures directory
            image_files = [f for f in os.listdir(captures_dir) 
                          if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
            
            return {
                'total_images': len(image_files),
                'source': 'local_files'
            }
        except Exception as e:
            print(f"[DAILY-SUMMARY] ❌ Error collecting captured images from files: {e}")
            return {}
    
    def collect_device_info_data(self):
        """Collect current device information"""
        try:
            import platform
            import socket
            
            return {
                'hostname': socket.gethostname(),
                'platform': platform.platform(),
                'processor': platform.processor(),
                'architecture': platform.architecture()[0],
                'python_version': platform.python_version(),
                'boot_time': datetime.fromtimestamp(psutil.boot_time()).isoformat(),
                'uptime_hours': (datetime.now() - datetime.fromtimestamp(psutil.boot_time())).total_seconds() / 3600
            }
        except Exception as e:
            print(f"[DAILY-SUMMARY] ❌ Error collecting device info: {e}")
            return {}
    
    def calculate_daily_stats(self, target_date):
        """Calculate overall daily statistics"""
        try:
            return {
                'active_monitoring_time': 24,  # Assume 24 hour monitoring
                'summary_generated_at': datetime.now().isoformat(),
                'date_processed': target_date.strftime('%Y-%m-%d'),
                'monitoring_status': 'active'
            }
        except Exception as e:
            print(f"[DAILY-SUMMARY] ❌ Error calculating daily stats: {e}")
            return {}
    
    def find_peak_usage_times(self, metrics):
        """Find times of peak system usage"""
        try:
            peak_times = []
            for metric in metrics:
                cpu = metric.get('cpu_percent', 0)
                memory = metric.get('memory_percent', 0)
                
                if cpu > 80 or memory > 85:  # High usage threshold
                    peak_times.append({
                        'timestamp': metric.get('timestamp'),
                        'cpu': cpu,
                        'memory': memory
                    })
            
            return peak_times[:10]  # Top 10 peak times
        except Exception as e:
            print(f"[DAILY-SUMMARY] ❌ Error finding peak usage times: {e}")
            return []
    
    def store_daily_summary(self, summary_data):
        """Store daily summary in MongoDB"""
        try:
            if self.mongodb_manager and self.mongodb_manager.is_connected():
                success = self.mongodb_manager.store_daily_summary(summary_data)
                if success:
                    print(f"[DAILY-SUMMARY] ✅ Daily summary stored in MongoDB for {summary_data['date']}")
                    return True
                else:
                    print(f"[DAILY-SUMMARY] ❌ Failed to store daily summary in MongoDB")
            
            # Fallback: store in local file
            filename = f"data/daily_summary_{summary_data['date']}.json"
            os.makedirs("data", exist_ok=True)
            
            with open(filename, 'w') as f:
                json.dump(summary_data, f, indent=2)
            
            print(f"[DAILY-SUMMARY] ✅ Daily summary saved to {filename}")
            return True
            
        except Exception as e:
            print(f"[DAILY-SUMMARY] ❌ Error storing daily summary: {e}")
            return False
    
    def generate_daily_summary(self, target_date=None):
        """Generate and store daily summary"""
        if target_date is None:
            target_date = (datetime.now() - timedelta(days=1)).date()  # Previous day
        
        print(f"[DAILY-SUMMARY] 📊 Generating daily summary for {target_date}")
        
        try:
            # Collect all data
            summary_data = self.collect_daily_data(target_date)
            
            # Store the summary
            success = self.store_daily_summary(summary_data)
            
            if success:
                print(f"[DAILY-SUMMARY] ✅ Daily summary generated successfully for {target_date}")
                return summary_data
            else:
                print(f"[DAILY-SUMMARY] ❌ Failed to generate daily summary for {target_date}")
                return None
                
        except Exception as e:
            print(f"[DAILY-SUMMARY] ❌ Error generating daily summary: {e}")
            return None
    
    def start_daily_summary_scheduler(self):
        """Start background scheduler for daily summaries"""
        def daily_scheduler():
            while True:
                try:
                    now = datetime.now()
                    target_time = now.replace(hour=1, minute=0, second=0, microsecond=0)  # 1 AM
                    
                    # If past 1 AM today, schedule for tomorrow
                    if now > target_time:
                        target_time += timedelta(days=1)
                    
                    sleep_seconds = (target_time - now).total_seconds()
                    print(f"[DAILY-SUMMARY] ⏰ Next daily summary scheduled for {target_time}")
                    
                    time.sleep(sleep_seconds)
                    
                    # Generate summary for previous day
                    yesterday = (datetime.now() - timedelta(days=1)).date()
                    self.generate_daily_summary(yesterday)
                    
                except Exception as e:
                    print(f"[DAILY-SUMMARY] ❌ Error in daily scheduler: {e}")
                    time.sleep(3600)  # Sleep 1 hour on error
        
        # Start scheduler in background thread
        scheduler_thread = threading.Thread(target=daily_scheduler, daemon=True)
        scheduler_thread.start()
        print("[DAILY-SUMMARY] ⏰ Daily summary scheduler started")

# Global instance
daily_summary_generator = None

def get_daily_summary_generator():
    """Get global daily summary generator instance"""
    global daily_summary_generator
    if daily_summary_generator is None:
        daily_summary_generator = DailySummaryGenerator()
    return daily_summary_generator

if __name__ == "__main__":
    # Generate summary for yesterday when run directly
    generator = get_daily_summary_generator()
    yesterday = (datetime.now() - timedelta(days=1)).date()
    summary = generator.generate_daily_summary(yesterday)
    
    if summary:
        print(f"\n[DAILY-SUMMARY] 📋 Summary generated successfully")
        print(f"[DAILY-SUMMARY] 📊 Apps monitored: {summary.get('app_usage', {}).get('total_apps', 0)}")
        print(f"[DAILY-SUMMARY] 🔒 Security events: {summary.get('security_events', {}).get('total_threats', 0)}")
        print(f"[DAILY-SUMMARY] 📷 Images captured: {summary.get('captured_images', {}).get('total_captures', 0)}")
    else:
        print(f"\n[DAILY-SUMMARY] ❌ Failed to generate summary")
