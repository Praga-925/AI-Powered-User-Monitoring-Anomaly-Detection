#!/usr/bin/env python3
"""
Setup Script for Anomaly Detection System with MongoDB
Installs dependencies and configures MongoDB connection
"""

import os
import sys
import subprocess
import platform

def install_requirements():
    """Install Python requirements"""
    print("📦 Installing Python requirements...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Python requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install requirements: {e}")
        return False

def check_mongodb_connection():
    """Test MongoDB connection"""
    print("🍃 Testing MongoDB connection...")
    try:
        from mongodb_config import get_mongodb_uri, get_database_name
        from pymongo import MongoClient
        
        uri = get_mongodb_uri()
        client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        
        # Test connection
        client.admin.command('ping')
        print(f"✅ MongoDB connection successful: {uri}")
        
        # Test database access
        db = client[get_database_name()]
        collections = db.list_collection_names()
        print(f"✅ Database accessible: {get_database_name()}")
        print(f"📊 Collections found: {len(collections)}")
        
        client.close()
        return True
        
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
        print("\n💡 MongoDB Setup Options:")
        print("   1. Install MongoDB locally: https://www.mongodb.com/try/download/community")
        print("   2. Use MongoDB Atlas (Cloud): https://www.mongodb.com/atlas")
        print("   3. Edit mongodb_config.py to set your connection URI")
        return False

def setup_directories():
    """Create necessary directories"""
    print("📁 Setting up directories...")
    directories = ["data", "captures", "logs"]
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✅ Created directory: {directory}")
        else:
            print(f"📁 Directory exists: {directory}")

def configure_mongodb():
    """Interactive MongoDB configuration"""
    print("\n🔧 MongoDB Configuration")
    print("=" * 50)
    
    # Check if user wants to configure MongoDB
    configure = input("Do you want to configure MongoDB now? (y/n): ").lower().strip()
    
    if configure != 'y':
        print("⏭️ Skipping MongoDB configuration")
        return
    
    print("\nSelect your MongoDB setup:")
    print("1. Local MongoDB (mongodb://localhost:27017/)")
    print("2. MongoDB Atlas (Cloud)")
    print("3. Custom URI")
    
    choice = input("Enter your choice (1-3): ").strip()
    
    if choice == "1":
        uri = "mongodb://localhost:27017/"
    elif choice == "2":
        print("\n📋 For MongoDB Atlas:")
        print("1. Go to https://cloud.mongodb.com/")
        print("2. Create a cluster")
        print("3. Get your connection string")
        print("4. Replace <password> with your actual password")
        uri = input("Enter your Atlas URI: ").strip()
    elif choice == "3":
        uri = input("Enter your custom MongoDB URI: ").strip()
    else:
        print("❌ Invalid choice")
        return
    
    # Update configuration file
    try:
        # Read current config
        with open("mongodb_config.py", "r") as f:
            content = f.read()
        
        # Replace the URI line
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if 'MONGODB_URI = "mongodb://localhost:27017/"' in line:
                lines[i] = f'    MONGODB_URI = "{uri}"'
                break
        
        # Write updated config
        with open("mongodb_config.py", "w") as f:
            f.write('\n'.join(lines))
        
        print(f"✅ MongoDB URI updated: {uri}")
        
        # Test the new connection
        check_mongodb_connection()
        
    except Exception as e:
        print(f"❌ Failed to update configuration: {e}")

def main():
    """Main setup function"""
    print("=" * 60)
    print("🛡️  ANOMALY DETECTION SYSTEM SETUP")
    print("=" * 60)
    
    # Check Python version
    if sys.version_info < (3, 7):
        print("❌ Python 3.7 or higher is required")
        sys.exit(1)
    
    print(f"✅ Python {sys.version}")
    print(f"✅ Platform: {platform.platform()}")
    
    # Setup directories
    setup_directories()
    
    # Install requirements
    if not install_requirements():
        print("❌ Setup failed: Could not install requirements")
        sys.exit(1)
    
    # Check MongoDB
    mongodb_available = check_mongodb_connection()
    
    if not mongodb_available:
        configure_mongodb()
    
    print("\n" + "=" * 60)
    print("🎉 SETUP COMPLETE!")
    print("=" * 60)
    print("📝 Next steps:")
    print("   1. Configure your email settings in the scripts")
    print("   2. Run: python app.py (for web dashboard)")
    print("   3. Run: python login_monitor.py (for login monitoring)")
    print("   4. Run: python monitor.py (for behavior monitoring)")
    
    if mongodb_available:
        print("✅ MongoDB is configured and ready")
        print("💾 All data will be stored in MongoDB + local files")
    else:
        print("⚠️ MongoDB not available - using file storage only")
    
    print("\n🌐 Dashboard will be available at: http://localhost:5000/dashboard")

if __name__ == "__main__":
    main()
