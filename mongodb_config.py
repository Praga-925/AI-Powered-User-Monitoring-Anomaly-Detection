#!/usr/bin/env python3
"""
MongoDB Configuration for Anomaly Detection System
Configure your MongoDB connection settings here
"""

import os

# MongoDB Configuration
# You can either set environment variables or modify these values directly

# Option 1: Set environment variable MONGODB_URI
MONGODB_URI = os.getenv('MONGODB_URI', None)

# Option 2: Set your MongoDB URI directly (replace with your actual URI)
if not MONGODB_URI:
    # MongoDB Atlas (Cloud) - Your Connection
    MONGODB_URI = "mongodb+srv://pragatish:Praga123@cluster1.njt5ibd.mongodb.net/?retryWrites=true&w=majority&appName=Cluster1"
    
    # Local MongoDB
    # MONGODB_URI = "mongodb://localhost:27017/"
    
    # MongoDB with authentication
    # MONGODB_URI = "mongodb://<username>:<password>@localhost:27017/<database>"
# Database name
DATABASE_NAME = "anomaly_detection_system"

# Collection names for different data types
COLLECTIONS = {
    'system_metrics': 'system_metrics',
    'device_usage': 'device_usage', 
    'background_processes': 'background_processes',
    'threat_logs': 'threat_logs',
    'user_activities': 'user_activities',
    'login_attempts': 'login_attempts',
    'captured_images': 'captured_images',
    'app_usage': 'app_usage',
    'system_health': 'system_health',
    'monitoring_sessions': 'monitoring_sessions',
    'prelogin_captures': 'prelogin_captures',  # New collection for pre-login data
    'daily_summaries': 'daily_summaries'       # New collection for daily usage summaries
}

# GridFS bucket name for image storage
GRIDFS_BUCKET = 'captured_images_fs'

# Connection settings
CONNECTION_TIMEOUT = 10000  # 10 seconds
SERVER_SELECTION_TIMEOUT = 5000  # 5 seconds

def get_mongodb_uri():
    """Get the MongoDB URI"""
    return MONGODB_URI

def get_database_name():
    """Get the database name"""
    return DATABASE_NAME

def set_mongodb_uri(uri: str):
    """Set a custom MongoDB URI"""
    global MONGODB_URI
    MONGODB_URI = uri
    print(f"[MONGODB-CONFIG] ✅ MongoDB URI updated")

def validate_uri(uri: str = None) -> bool:
    """Validate MongoDB URI format"""
    test_uri = uri or MONGODB_URI
    if not test_uri:
        return False
    
    # Basic validation
    valid_prefixes = ['mongodb://', 'mongodb+srv://']
    return any(test_uri.startswith(prefix) for prefix in valid_prefixes)

# Print configuration status
if __name__ == "__main__":
    print("=" * 60)
    print("🍃 MONGODB CONFIGURATION")
    print("=" * 60)
    print(f"MongoDB URI: {MONGODB_URI}")
    print(f"Database: {DATABASE_NAME}")
    print(f"Valid URI: {validate_uri()}")
    print("=" * 60)
    
    if not validate_uri():
        print("⚠️  WARNING: MongoDB URI is not configured or invalid!")
        print("Please edit mongodb_config.py and set your MongoDB URI")
        print("\nExamples:")
        print("  Local: mongodb://localhost:27017/")
        print("  Atlas: mongodb+srv://<user>:<pass>@<cluster>.mongodb.net/")
        print("  Auth:  mongodb://<user>:<pass>@localhost:27017/<db>")
