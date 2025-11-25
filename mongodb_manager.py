#!/usr/bin/env python3
"""
MongoDB Data Manager for Anomaly Detection System
Stores all system data including device usage, background processes, and captured images
Enhanced with configuration management
"""

import os
import json
import base64
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import psutil
import platform
import socket

try:
    from pymongo import MongoClient
    from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
    import gridfs
    MONGODB_AVAILABLE = True
except ImportError:
    print("⚠️ Warning: pymongo not available. MongoDB storage disabled.")
    MONGODB_AVAILABLE = False

# Import configuration
try:
    from mongodb_config import get_mongodb_uri, get_database_name, CONNECTION_TIMEOUT, SERVER_SELECTION_TIMEOUT
except ImportError:
    print("⚠️ Warning: mongodb_config.py not found, using defaults")
    def get_mongodb_uri():
        return "mongodb://localhost:27017/"
    def get_database_name():
        return "anomaly_detection"
    CONNECTION_TIMEOUT = 10000
    SERVER_SELECTION_TIMEOUT = 5000

class MongoDBDataManager:
    """Comprehensive MongoDB data manager for all monitoring data"""
    
    def __init__(self, connection_string: str = None):
        # Use configuration file or provided connection string
        self.connection_string = connection_string or get_mongodb_uri()
        self.database_name = get_database_name()
        self.client = None
        self.db = None
        self.gridfs = None
        self.collections = {}
        
        # Collection names
        self.collection_names = {
            'system_metrics': 'system_metrics',
            'device_usage': 'device_usage',
            'background_processes': 'background_processes',
            'threat_logs': 'threat_logs',
            'user_activities': 'user_activities',
            'login_attempts': 'login_attempts',
            'captured_images': 'captured_images',
            'app_usage': 'app_usage',
            'system_health': 'system_health',
            'monitoring_sessions': 'monitoring_sessions'
        }
        
        self.connect()
    
    def connect(self):
        """Connect to MongoDB and initialize collections"""
        if not MONGODB_AVAILABLE:
            print("[MONGODB] ❌ PyMongo not available")
            return False
        
        try:
            print(f"[MONGODB] 🔄 Connecting to MongoDB: {self.connection_string}")
            self.client = MongoClient(
                self.connection_string,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=5000
            )
            
            # Test connection
            self.client.admin.command('ping')
            
            # Initialize database
            self.db = self.client.anomaly_detection
            
            # Initialize GridFS for image storage
            self.gridfs = gridfs.GridFS(self.db)
            
            # Initialize collections
            for name, collection_name in self.collection_names.items():
                self.collections[name] = self.db[collection_name]
            
            # Create indexes for better performance
            self.create_indexes()
            
            print("[MONGODB] ✅ Connected successfully!")
            return True
            
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            print(f"[MONGODB] ❌ Connection failed: {e}")
            self.client = None
            return False
        except Exception as e:
            print(f"[MONGODB] ❌ Unexpected error: {e}")
            self.client = None
            return False
    
    def create_indexes(self):
        """Create indexes for better query performance"""
        try:
            # System metrics - index by timestamp
            self.collections['system_metrics'].create_index([('timestamp', -1)])
            
            # Device usage - index by timestamp and device
            self.collections['device_usage'].create_index([('timestamp', -1), ('device_name', 1)])
            
            # Background processes - index by timestamp and process name
            self.collections['background_processes'].create_index([('timestamp', -1), ('process_name', 1)])
            
            # Threat logs - index by timestamp and risk level
            self.collections['threat_logs'].create_index([('timestamp', -1), ('risk_level', 1)])
            
            # User activities - index by timestamp and app name
            self.collections['user_activities'].create_index([('timestamp', -1), ('app_name', 1)])
            
            # Login attempts - index by timestamp and user
            self.collections['login_attempts'].create_index([('timestamp', -1), ('username', 1)])
            
            # App usage - index by timestamp and app name
            self.collections['app_usage'].create_index([('timestamp', -1), ('app_name', 1)])
            
            # System health - index by timestamp
            self.collections['system_health'].create_index([('timestamp', -1)])
            
            print("[MONGODB] ✅ Indexes created successfully")
            
        except Exception as e:
            print(f"[MONGODB] ⚠️ Failed to create indexes: {e}")
    
    # Properties for easy collection access (for backward compatibility)
    @property
    def threat_logs(self):
        """Direct access to threat_logs collection"""
        return self.collections.get('threat_logs')
    
    @property
    def system_metrics(self):
        """Direct access to system_metrics collection"""
        return self.collections.get('system_metrics')
    
    @property
    def device_usage(self):
        """Direct access to device_usage collection"""
        return self.collections.get('device_usage')
    
    @property
    def background_processes(self):
        """Direct access to background_processes collection"""
        return self.collections.get('background_processes')
    
    @property
    def user_activities(self):
        """Direct access to user_activities collection"""
        return self.collections.get('user_activities')
    
    @property
    def login_attempts(self):
        """Direct access to login_attempts collection"""
        return self.collections.get('login_attempts')
    
    @property
    def app_usage(self):
        """Direct access to app_usage collection"""
        return self.collections.get('app_usage')
    
    @property
    def system_health(self):
        """Direct access to system_health collection"""
        return self.collections.get('system_health')
    
    @property
    def monitoring_sessions(self):
        """Direct access to monitoring_sessions collection"""
        return self.collections.get('monitoring_sessions')
    
    def is_connected(self) -> bool:
        """Check if connected to MongoDB"""
        return self.client is not None and self.db is not None
    
    def store_system_metrics(self, metrics: Dict[str, Any]):
        """Store comprehensive system metrics"""
        if not self.is_connected():
            return False
        
        try:
            # Get comprehensive system information
            system_data = {
                'timestamp': datetime.utcnow(),
                'cpu_percent': metrics.get('cpu_percent', psutil.cpu_percent()),
                'memory_percent': metrics.get('memory_percent', psutil.virtual_memory().percent),
                'disk_percent': metrics.get('disk_percent', psutil.disk_usage('/').percent),
                'network_io': dict(psutil.net_io_counters()._asdict()) if hasattr(psutil.net_io_counters(), '_asdict') else {},
                'disk_io': dict(psutil.disk_io_counters()._asdict()) if psutil.disk_io_counters() else {},
                'boot_time': datetime.fromtimestamp(psutil.boot_time()),
                'load_average': os.getloadavg() if hasattr(os, 'getloadavg') else [0, 0, 0],
                'cpu_count': psutil.cpu_count(),
                'total_memory': psutil.virtual_memory().total,
                'available_memory': psutil.virtual_memory().available,
                'swap_usage': dict(psutil.swap_memory()._asdict()),
                'cpu_times': dict(psutil.cpu_times()._asdict()),
                'session_id': metrics.get('session_id', self.get_session_id())
            }
            
            # Add custom metrics if provided
            system_data.update(metrics)
            
            self.collections['system_metrics'].insert_one(system_data)
            return True
            
        except Exception as e:
            print(f"[MONGODB] ❌ Failed to store system metrics: {e}")
            return False
    
    def store_device_usage(self, device_info: Dict[str, Any]):
        """Store device usage information"""
        if not self.is_connected():
            return False
        
        try:
            device_data = {
                'timestamp': datetime.utcnow(),
                'device_name': device_info.get('device_name', socket.gethostname()),
                'platform': platform.platform(),
                'processor': platform.processor(),
                'machine': platform.machine(),
                'architecture': platform.architecture(),
                'system': platform.system(),
                'release': platform.release(),
                'version': platform.version(),
                'uptime_seconds': time.time() - psutil.boot_time(),
                'logged_in_users': [dict(user._asdict()) for user in psutil.users()],
                'network_connections': len(psutil.net_connections()),
                'open_files': len(psutil.Process().open_files()) if hasattr(psutil.Process(), 'open_files') else 0,
                'session_id': device_info.get('session_id', self.get_session_id())
            }
            
            # Add custom device info if provided
            device_data.update(device_info)
            
            self.collections['device_usage'].insert_one(device_data)
            return True
            
        except Exception as e:
            print(f"[MONGODB] ❌ Failed to store device usage: {e}")
            return False
    
    def store_background_processes(self, processes: List[Dict[str, Any]] = None):
        """Store background process information"""
        if not self.is_connected():
            return False
        
        try:
            if processes is None:
                # Get current running processes
                processes = []
                for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status', 'create_time', 'num_threads']):
                    try:
                        processes.append(proc.info)
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        continue
            
            process_data = {
                'timestamp': datetime.utcnow(),
                'total_processes': len(processes),
                'processes': processes[:100],  # Store top 100 processes to avoid huge documents
                'system_load': psutil.cpu_percent(interval=1),
                'memory_usage': psutil.virtual_memory().percent,
                'session_id': self.get_session_id()
            }
            
            self.collections['background_processes'].insert_one(process_data)
            return True
            
        except Exception as e:
            print(f"[MONGODB] ❌ Failed to store background processes: {e}")
            return False
    
    def store_threat_log(self, threat_data: Dict[str, Any]):
        """Store threat detection logs"""
        if not self.is_connected():
            return False
        
        try:
            threat_log = {
                'timestamp': datetime.utcnow(),
                'threat_id': threat_data.get('threat_id', f"threat_{int(datetime.utcnow().timestamp())}"),
                'category': threat_data.get('category', 'Unknown'),
                'app_name': threat_data.get('app_name', 'Unknown'),
                'pid': threat_data.get('pid'),
                'risk_level': threat_data.get('risk_level', 'LOW'),
                'reason': threat_data.get('reason', ''),
                'details': threat_data.get('details', ''),
                'system_state': {
                    'cpu_percent': psutil.cpu_percent(),
                    'memory_percent': psutil.virtual_memory().percent,
                    'active_processes': len(psutil.pids())
                },
                'session_id': threat_data.get('session_id', self.get_session_id())
            }
            
            # Add any additional threat data
            threat_log.update({k: v for k, v in threat_data.items() if k not in threat_log})
            
            self.collections['threat_logs'].insert_one(threat_log)
            return True
            
        except Exception as e:
            print(f"[MONGODB] ❌ Failed to store threat log: {e}")
            return False
    
    def store_user_activity(self, activity_data: Dict[str, Any]):
        """Store user activity information"""
        if not self.is_connected():
            return False
        
        try:
            activity_log = {
                'timestamp': datetime.utcnow(),
                'app_name': activity_data.get('app_name', 'Unknown'),
                'window_title': activity_data.get('window_title', ''),
                'pid': activity_data.get('pid'),
                'cpu_usage': activity_data.get('cpu_usage', 0),
                'memory_usage': activity_data.get('memory_usage', 0),
                'thread_count': activity_data.get('thread_count', 0),
                'duration': activity_data.get('duration', 0),
                'user_action': activity_data.get('user_action', 'app_usage'),
                'session_id': activity_data.get('session_id', self.get_session_id())
            }
            
            # Add any additional activity data
            activity_log.update({k: v for k, v in activity_data.items() if k not in activity_log})
            
            self.collections['user_activities'].insert_one(activity_log)
            return True
            
        except Exception as e:
            print(f"[MONGODB] ❌ Failed to store user activity: {e}")
            return False
    
    def store_login_attempt(self, login_data: Dict[str, Any]):
        """Store login attempt information"""
        if not self.is_connected():
            return False
        
        try:
            login_log = {
                'timestamp': datetime.utcnow(),
                'username': login_data.get('username', 'Unknown'),
                'domain': login_data.get('domain', ''),
                'workstation': login_data.get('workstation', socket.gethostname()),
                'ip_address': login_data.get('ip_address', ''),
                'logon_type': login_data.get('logon_type', ''),
                'sub_status': login_data.get('sub_status', ''),
                'success': login_data.get('success', False),
                'failure_reason': login_data.get('failure_reason', ''),
                'session_id': login_data.get('session_id', self.get_session_id())
            }
            
            # Add any additional login data
            login_log.update({k: v for k, v in login_data.items() if k not in login_log})
            
            self.collections['login_attempts'].insert_one(login_log)
            return True
            
        except Exception as e:
            print(f"[MONGODB] ❌ Failed to store login attempt: {e}")
            return False
    
    def store_prelogin_capture(self, capture_data: dict) -> bool:
        """Store pre-login capture data in MongoDB"""
        try:
            if not self.is_connected():
                return False
            
            # Add metadata
            capture_data.update({
                'stored_at': datetime.now().isoformat(),
                'data_type': 'prelogin_capture',
                'session_id': self.current_session_id
            })
            
            collection = self.db['prelogin_captures']
            result = collection.insert_one(capture_data)
            
            if result.inserted_id:
                print(f"[MONGODB] ✅ Stored pre-login capture: {result.inserted_id}")
                return True
            return False
            
        except Exception as e:
            print(f"[MONGODB] ❌ Failed to store pre-login capture: {e}")
            return False
    
    def store_daily_summary(self, summary_data: dict) -> bool:
        """Store daily usage summary in MongoDB"""
        try:
            if not self.is_connected():
                return False
            
            # Add metadata
            summary_data.update({
                'stored_at': datetime.now().isoformat(),
                'data_type': 'daily_summary',
                'session_id': self.current_session_id
            })
            
            collection = self.db['daily_summaries']
            
            # Use upsert to avoid duplicates for same date
            date_key = summary_data.get('date', datetime.now().strftime('%Y-%m-%d'))
            result = collection.replace_one(
                {'date': date_key}, 
                summary_data, 
                upsert=True
            )
            
            print(f"[MONGODB] ✅ Stored daily summary for {date_key}")
            return True
            
        except Exception as e:
            print(f"[MONGODB] ❌ Failed to store daily summary: {e}")
            return False
        """Store captured image in GridFS with metadata"""
        if not self.is_connected():
            return False
        
        try:
            if not os.path.exists(image_path):
                print(f"[MONGODB] ❌ Image file not found: {image_path}")
                return False
            
            # Prepare metadata
            image_metadata = {
                'timestamp': datetime.utcnow(),
                'filename': os.path.basename(image_path),
                'file_size': os.path.getsize(image_path),
                'capture_type': metadata.get('capture_type', 'security'),
                'trigger_event': metadata.get('trigger_event', 'unknown'),
                'system_state': {
                    'cpu_percent': psutil.cpu_percent(),
                    'memory_percent': psutil.virtual_memory().percent
                },
                'session_id': metadata.get('session_id', self.get_session_id()) if metadata else self.get_session_id()
            }
            
            # Add custom metadata if provided
            if metadata:
                image_metadata.update({k: v for k, v in metadata.items() if k not in image_metadata})
            
            # Store image in GridFS
            with open(image_path, 'rb') as image_file:
                file_id = self.gridfs.put(
                    image_file.read(),
                    filename=os.path.basename(image_path),
                    metadata=image_metadata
                )
            
            # Store image reference in collection
            image_ref = {
                'timestamp': datetime.utcnow(),
                'file_id': file_id,
                'filename': os.path.basename(image_path),
                'file_path': image_path,
                'metadata': image_metadata
            }
            
            self.collections['captured_images'].insert_one(image_ref)
            
            print(f"[MONGODB] ✅ Image stored: {os.path.basename(image_path)} (ID: {file_id})")
            return str(file_id)
            
        except Exception as e:
            print(f"[MONGODB] ❌ Failed to store image: {e}")
            return False
    
    def store_app_usage(self, app_data: Dict[str, Any]):
        """Store application usage statistics"""
        if not self.is_connected():
            return False
        
        try:
            usage_data = {
                'timestamp': datetime.utcnow(),
                'app_name': app_data.get('app_name', 'Unknown'),
                'usage_count': app_data.get('usage_count', 1),
                'total_runtime': app_data.get('total_runtime', 0),
                'cpu_usage_avg': app_data.get('cpu_usage_avg', 0),
                'memory_usage_avg': app_data.get('memory_usage_avg', 0),
                'risk_level': app_data.get('risk_level', 'LOW'),
                'first_seen': app_data.get('first_seen', datetime.utcnow()),
                'last_seen': app_data.get('last_seen', datetime.utcnow()),
                'session_id': app_data.get('session_id', self.get_session_id())
            }
            
            # Add any additional app data
            usage_data.update({k: v for k, v in app_data.items() if k not in usage_data})
            
            self.collections['app_usage'].insert_one(usage_data)
            return True
            
        except Exception as e:
            print(f"[MONGODB] ❌ Failed to store app usage: {e}")
            return False
    
    def store_system_health(self, health_data: Dict[str, Any] = None):
        """Store comprehensive system health information"""
        if not self.is_connected():
            return False
        
        try:
            # Collect comprehensive health data
            health_info = {
                'timestamp': datetime.utcnow(),
                'cpu': {
                    'percent': psutil.cpu_percent(interval=1),
                    'count': psutil.cpu_count(),
                    'times': dict(psutil.cpu_times()._asdict()),
                    'freq': dict(psutil.cpu_freq()._asdict()) if psutil.cpu_freq() else {}
                },
                'memory': {
                    'virtual': dict(psutil.virtual_memory()._asdict()),
                    'swap': dict(psutil.swap_memory()._asdict())
                },
                'disk': {
                    'usage': dict(psutil.disk_usage('/')._asdict()),
                    'io': dict(psutil.disk_io_counters()._asdict()) if psutil.disk_io_counters() else {}
                },
                'network': {
                    'io': dict(psutil.net_io_counters()._asdict()) if hasattr(psutil.net_io_counters(), '_asdict') else {},
                    'connections': len(psutil.net_connections())
                },
                'processes': {
                    'total': len(psutil.pids()),
                    'running': len([p for p in psutil.process_iter() if p.status() == psutil.STATUS_RUNNING]),
                    'sleeping': len([p for p in psutil.process_iter() if p.status() == psutil.STATUS_SLEEPING])
                },
                'system': {
                    'boot_time': datetime.fromtimestamp(psutil.boot_time()),
                    'uptime_seconds': time.time() - psutil.boot_time(),
                    'users': [dict(user._asdict()) for user in psutil.users()]
                },
                'session_id': self.get_session_id()
            }
            
            # Add custom health data if provided
            if health_data:
                health_info.update(health_data)
            
            self.collections['system_health'].insert_one(health_info)
            return True
            
        except Exception as e:
            print(f"[MONGODB] ❌ Failed to store system health: {e}")
            return False
    
    def start_monitoring_session(self, session_data: Dict[str, Any] = None):
        """Start a new monitoring session"""
        if not self.is_connected():
            return None
        
        try:
            session_info = {
                'session_id': self.get_session_id(),
                'start_time': datetime.utcnow(),
                'hostname': socket.gethostname(),
                'platform': platform.platform(),
                'python_version': platform.python_version(),
                'system_info': {
                    'cpu_count': psutil.cpu_count(),
                    'total_memory': psutil.virtual_memory().total,
                    'disk_total': psutil.disk_usage('/').total
                },
                'status': 'active'
            }
            
            # Add custom session data if provided
            if session_data:
                session_info.update(session_data)
            
            self.collections['monitoring_sessions'].insert_one(session_info)
            print(f"[MONGODB] ✅ Monitoring session started: {session_info['session_id']}")
            return session_info['session_id']
            
        except Exception as e:
            print(f"[MONGODB] ❌ Failed to start monitoring session: {e}")
            return None
    
    def end_monitoring_session(self, session_id: str = None):
        """End a monitoring session"""
        if not self.is_connected():
            return False
        
        try:
            session_id = session_id or self.get_session_id()
            
            update_data = {
                'end_time': datetime.utcnow(),
                'status': 'completed'
            }
            
            result = self.collections['monitoring_sessions'].update_one(
                {'session_id': session_id},
                {'$set': update_data}
            )
            
            if result.modified_count > 0:
                print(f"[MONGODB] ✅ Monitoring session ended: {session_id}")
                return True
            else:
                print(f"[MONGODB] ⚠️ Session not found: {session_id}")
                return False
            
        except Exception as e:
            print(f"[MONGODB] ❌ Failed to end monitoring session: {e}")
            return False
    
    def get_session_id(self) -> str:
        """Generate or get current session ID"""
        if not hasattr(self, '_session_id'):
            self._session_id = f"session_{socket.gethostname()}_{int(datetime.utcnow().timestamp())}"
        return self._session_id
    
    def query_data(self, collection_name: str, filter_query: Dict[str, Any] = None, 
                   limit: int = 100, sort_field: str = 'timestamp', sort_order: int = -1) -> List[Dict]:
        """Query data from specified collection"""
        if not self.is_connected():
            return []
        
        try:
            if collection_name not in self.collections:
                print(f"[MONGODB] ❌ Collection not found: {collection_name}")
                return []
            
            filter_query = filter_query or {}
            
            cursor = self.collections[collection_name].find(filter_query).sort(sort_field, sort_order).limit(limit)
            return list(cursor)
            
        except Exception as e:
            print(f"[MONGODB] ❌ Failed to query data: {e}")
            return []
    
    def get_recent_data(self, collection_name: str, hours: int = 24) -> List[Dict]:
        """Get recent data from specified collection"""
        start_time = datetime.utcnow() - timedelta(hours=hours)
        filter_query = {'timestamp': {'$gte': start_time}}
        return self.query_data(collection_name, filter_query)
    
    def get_image_by_id(self, file_id: str) -> Optional[bytes]:
        """Retrieve image from GridFS by file ID"""
        if not self.is_connected():
            return None
        
        try:
            from bson import ObjectId
            file_obj = self.gridfs.get(ObjectId(file_id))
            return file_obj.read()
        except Exception as e:
            print(f"[MONGODB] ❌ Failed to retrieve image: {e}")
            return None
    
    def cleanup_old_data(self, days: int = 30):
        """Clean up old data older than specified days"""
        if not self.is_connected():
            return False
        
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            for collection_name, collection in self.collections.items():
                result = collection.delete_many({'timestamp': {'$lt': cutoff_date}})
                if result.deleted_count > 0:
                    print(f"[MONGODB] 🧹 Cleaned {result.deleted_count} old records from {collection_name}")
            
            # Clean up old images in GridFS
            for grid_file in self.gridfs.find({'uploadDate': {'$lt': cutoff_date}}):
                self.gridfs.delete(grid_file._id)
                print(f"[MONGODB] 🧹 Deleted old image: {grid_file.filename}")
            
            return True
            
        except Exception as e:
            print(f"[MONGODB] ❌ Failed to cleanup old data: {e}")
            return False
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get database statistics"""
        if not self.is_connected():
            return {}
        
        try:
            stats = {}
            
            for name, collection in self.collections.items():
                count = collection.count_documents({})
                stats[name] = {
                    'total_documents': count,
                    'size_bytes': self.db.command('collstats', collection.name).get('size', 0)
                }
            
            # GridFS statistics
            gridfs_files = self.gridfs._GridFS__files.count_documents({})
            gridfs_size = sum([f.length for f in self.gridfs.find()])
            
            stats['gridfs'] = {
                'total_files': gridfs_files,
                'total_size_bytes': gridfs_size
            }
            
            return stats
            
        except Exception as e:
            print(f"[MONGODB] ❌ Failed to get statistics: {e}")
            return {}
    
    def close(self):
        """Close MongoDB connection"""
        if self.client:
            self.client.close()
            print("[MONGODB] 👋 Connection closed")

# Global instance
mongodb_manager = None

def get_mongodb_manager(connection_string: str = None) -> MongoDBDataManager:
    """Get or create MongoDB manager instance"""
    global mongodb_manager
    if mongodb_manager is None:
        mongodb_manager = MongoDBDataManager(connection_string)
    return mongodb_manager
