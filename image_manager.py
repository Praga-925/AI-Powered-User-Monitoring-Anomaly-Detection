#!/usr/bin/env python3
"""
Enhanced Image Manager for Anomaly Detection System
Displays captured security images and storage statistics
"""

import os
import json
import base64
from datetime import datetime
from pymongo import MongoClient
import cv2
import numpy as np

class SecurityImageManager:
    def __init__(self, config_file='config/prelogin_config.json'):
        self.config = self.load_config(config_file)
        self.local_dir = 'prelogin_captures'
        self.mongo_client = None
        self.collection = None
        self.setup_database()
    
    def load_config(self, config_file):
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ Error loading config: {e}")
            return {}
    
    def setup_database(self):
        try:
            mongo_uri = self.config.get('mongodb', {}).get('connection_string', '')
            if mongo_uri:
                self.mongo_client = MongoClient(mongo_uri)
                db_name = self.config.get('mongodb', {}).get('database_name', 'prelogin_security')
                collection_name = self.config.get('mongodb', {}).get('collection_name', 'failed_attempts')
                self.collection = self.mongo_client[db_name][collection_name]
                print("✅ Connected to MongoDB Atlas")
            else:
                print("⚠️ MongoDB URI not configured")
        except Exception as e:
            print(f"❌ MongoDB connection error: {e}")
    
    def get_local_images(self):
        """Get all local security images"""
        images = []
        if os.path.exists(self.local_dir):
            for file in os.listdir(self.local_dir):
                if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                    file_path = os.path.join(self.local_dir, file)
                    file_stats = os.stat(file_path)
                    images.append({
                        'filename': file,
                        'path': file_path,
                        'size': file_stats.st_size,
                        'created': datetime.fromtimestamp(file_stats.st_ctime),
                        'modified': datetime.fromtimestamp(file_stats.st_mtime)
                    })
        return sorted(images, key=lambda x: x['created'], reverse=True)
    
    def get_cloud_images(self):
        """Get images from MongoDB Atlas"""
        images = []
        if self.collection is not None:
            try:
                documents = self.collection.find({
                    'captured_image_data': {'$exists': True}
                }).sort('timestamp', -1)
                
                for doc in documents:
                    images.append({
                        'id': str(doc['_id']),
                        'timestamp': doc.get('timestamp'),
                        'username': doc.get('username', 'Unknown'),
                        'image_size': len(doc.get('captured_image_data', '')),
                        'event_id': doc.get('event_id'),
                        'computer_name': doc.get('computer_name')
                    })
            except Exception as e:
                print(f"❌ Error fetching cloud images: {e}")
        
        return images
    
    def display_image_from_cloud(self, doc_id):
        """Display image from MongoDB"""
        if self.collection is None:
            print("❌ No database connection")
            return
        
        try:
            doc = self.collection.find_one({'_id': doc_id})
            if doc and 'captured_image_data' in doc:
                # Decode base64 image
                image_data = base64.b64decode(doc['captured_image_data'])
                
                # Convert to numpy array
                nparr = np.frombuffer(image_data, np.uint8)
                img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                if img is not None:
                    # Display image
                    window_name = f"Security Capture - {doc.get('username', 'Unknown')} - {doc.get('timestamp', '')}"
                    cv2.imshow(window_name, img)
                    print(f"📸 Displaying image. Press any key to close...")
                    cv2.waitKey(0)
                    cv2.destroyAllWindows()
                else:
                    print("❌ Failed to decode image")
            else:
                print("❌ Image not found in database")
        except Exception as e:
            print(f"❌ Error displaying image: {e}")
    
    def display_local_image(self, image_path):
        """Display local image"""
        try:
            img = cv2.imread(image_path)
            if img is not None:
                window_name = f"Security Capture - {os.path.basename(image_path)}"
                cv2.imshow(window_name, img)
                print(f"📸 Displaying {os.path.basename(image_path)}. Press any key to close...")
                cv2.waitKey(0)
                cv2.destroyAllWindows()
            else:
                print(f"❌ Failed to load image: {image_path}")
        except Exception as e:
            print(f"❌ Error displaying image: {e}")
    
    def print_statistics(self):
        """Print storage statistics"""
        local_images = self.get_local_images()
        cloud_images = self.get_cloud_images()
        
        print("\n" + "="*60)
        print("📊 SECURITY IMAGE STORAGE STATISTICS")
        print("="*60)
        
        # Local storage stats
        print(f"\n📁 LOCAL STORAGE ({self.local_dir}):")
        if local_images:
            total_size = sum(img['size'] for img in local_images)
            print(f"   📸 Images: {len(local_images)}")
            print(f"   💾 Total size: {total_size/1024:.1f} KB")
            print(f"   📅 Latest: {local_images[0]['created'].strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"   📅 Oldest: {local_images[-1]['created'].strftime('%Y-%m-%d %H:%M:%S')}")
        else:
            print("   ❌ No local images found")
        
        # Cloud storage stats
        print(f"\n☁️ CLOUD STORAGE (MongoDB Atlas):")
        if cloud_images:
            total_cloud_size = sum(img['image_size'] for img in cloud_images)
            print(f"   📸 Images: {len(cloud_images)}")
            print(f"   💾 Total size: {total_cloud_size/1024:.1f} KB")
            if cloud_images[0]['timestamp']:
                print(f"   📅 Latest: {cloud_images[0]['timestamp']}")
        else:
            print("   ❌ No cloud images found or connection failed")
        
        print("\n" + "="*60)
    
    def interactive_viewer(self):
        """Interactive image viewer"""
        while True:
            print("\n🖼️ SECURITY IMAGE VIEWER")
            print("=" * 40)
            print("1. View local images")
            print("2. View cloud images")  
            print("3. Show statistics")
            print("4. Exit")
            
            choice = input("\nSelect option (1-4): ").strip()
            
            if choice == '1':
                self.view_local_images()
            elif choice == '2':
                self.view_cloud_images()
            elif choice == '3':
                self.print_statistics()
            elif choice == '4':
                print("👋 Goodbye!")
                break
            else:
                print("❌ Invalid choice. Please try again.")
    
    def view_local_images(self):
        """View local images interactively"""
        local_images = self.get_local_images()
        
        if not local_images:
            print("❌ No local images found")
            return
        
        print(f"\n📁 LOCAL IMAGES ({len(local_images)} found):")
        for i, img in enumerate(local_images, 1):
            size_kb = img['size'] / 1024
            print(f"{i:2d}. {img['filename']} ({size_kb:.1f} KB) - {img['created'].strftime('%Y-%m-%d %H:%M:%S')}")
        
        try:
            choice = input(f"\nSelect image to view (1-{len(local_images)}) or 'back': ").strip()
            if choice.lower() == 'back':
                return
            
            index = int(choice) - 1
            if 0 <= index < len(local_images):
                self.display_local_image(local_images[index]['path'])
            else:
                print("❌ Invalid selection")
        except ValueError:
            print("❌ Invalid input")
    
    def view_cloud_images(self):
        """View cloud images interactively"""
        cloud_images = self.get_cloud_images()
        
        if not cloud_images:
            print("❌ No cloud images found")
            return
        
        print(f"\n☁️ CLOUD IMAGES ({len(cloud_images)} found):")
        for i, img in enumerate(cloud_images, 1):
            size_kb = img['image_size'] / 1024
            timestamp = img['timestamp'] or 'Unknown time'
            print(f"{i:2d}. User: {img['username']} ({size_kb:.1f} KB) - {timestamp}")
        
        try:
            choice = input(f"\nSelect image to view (1-{len(cloud_images)}) or 'back': ").strip()
            if choice.lower() == 'back':
                return
            
            index = int(choice) - 1
            if 0 <= index < len(cloud_images):
                from bson import ObjectId
                doc_id = ObjectId(cloud_images[index]['id'])
                self.display_image_from_cloud(doc_id)
            else:
                print("❌ Invalid selection")
        except (ValueError, Exception) as e:
            print(f"❌ Error: {e}")

def main():
    """Main function"""
    import sys
    
    manager = SecurityImageManager()
    
    if len(sys.argv) > 1:
        if sys.argv[1] == 'stats':
            manager.print_statistics()
        elif sys.argv[1] == 'local':
            manager.view_local_images()
        elif sys.argv[1] == 'cloud':
            manager.view_cloud_images()
        else:
            print("Usage: python image_manager.py [stats|local|cloud]")
    else:
        # Interactive mode
        manager.interactive_viewer()

if __name__ == "__main__":
    main()
