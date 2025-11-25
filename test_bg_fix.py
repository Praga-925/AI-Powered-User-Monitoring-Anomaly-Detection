#!/usr/bin/env python3
"""
Quick MongoDB Background Processes Fix Test
"""

def test_bg_processes():
    print("🔧 Testing MongoDB Background Processes Storage...")
    
    try:
        import psutil
        import json
        from datetime import datetime
        
        # Create test data structure
        processes = []
        count = 0
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status']):
            try:
                proc_info = proc.info
                if proc_info['status'] == 'running' and count < 5:  # Limit to 5 for testing
                    process_data = {
                        'pid': int(proc_info['pid']) if proc_info['pid'] is not None else 0,
                        'name': str(proc_info['name']) if proc_info['name'] is not None else 'Unknown',
                        'cpu_percent': float(proc_info['cpu_percent']) if proc_info['cpu_percent'] is not None else 0.0,
                        'memory_percent': float(proc_info['memory_percent']) if proc_info['memory_percent'] is not None else 0.0,
                        'status': str(proc_info['status']) if proc_info['status'] is not None else 'unknown'
                    }
                    processes.append(process_data)
                    count += 1
            except Exception:
                continue
        
        bg_data = {
            'timestamp': datetime.now().isoformat(),
            'total_processes': len(processes),
            'running_processes': processes,
            'high_cpu_processes': [p for p in processes if p.get('cpu_percent', 0) > 10],
            'high_memory_processes': [p for p in processes if p.get('memory_percent', 0) > 5]
        }
        
        # Test JSON serialization
        json_str = json.dumps(bg_data)
        print("✅ Background processes data is JSON serializable")
        print(f"📊 Processes found: {len(processes)}")
        
        # Test MongoDB storage
        try:
            from mongodb_manager import get_mongodb_manager
            manager = get_mongodb_manager()
            
            if manager.is_connected():
                print("✅ MongoDB connected")
                
                # Store using the processes list (fixed approach)
                success = manager.store_background_processes(processes)
                if success:
                    print("✅ Background processes stored successfully!")
                    return True
                else:
                    print("❌ Failed to store background processes")
                    return False
            else:
                print("❌ MongoDB not connected")
                return False
                
        except Exception as e:
            print(f"❌ MongoDB error: {e}")
            return False
    
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_bg_processes()
    if success:
        print("\n🎉 Background processes MongoDB storage is working!")
        print("✅ The 'unhashable type: slice' error should be resolved")
    else:
        print("\n❌ Still having issues with background processes storage")
