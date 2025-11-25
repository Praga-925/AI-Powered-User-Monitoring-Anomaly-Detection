import time
import multiprocessing
import math

def cpu_intensive_task():
    """Simulate high CPU usage"""
    print("Starting CPU-intensive task for testing...")
    start_time = time.time()
    
    # Run for 2 minutes to trigger detection
    while time.time() - start_time < 120:  # 2 minutes
        # CPU-intensive calculation
        for i in range(1000000):
            math.sqrt(i * math.pi)
    
    print("High CPU simulation complete")

def memory_intensive_task():
    """Simulate high memory usage"""
    print("Starting memory-intensive task for testing...")
    
    # Allocate large amounts of memory
    large_data = []
    try:
        for i in range(1000):  # Allocate memory in chunks
            # Each chunk is ~10MB
            chunk = [0] * (10 * 1024 * 1024 // 8)  # 10MB of integers
            large_data.append(chunk)
            time.sleep(0.1)  # Small delay
            
            if i % 100 == 0:
                print(f"Allocated {i * 10}MB of memory...")
                
    except MemoryError:
        print("Memory allocation limit reached")
    
    # Keep memory allocated for a while
    time.sleep(60)  # Hold memory for 1 minute
    print("Memory simulation complete")

if __name__ == "__main__":
    print("=" * 50)
    print("🧪 HIGH RESOURCE USAGE SIMULATOR")
    print("Auto-running both CPU and Memory intensive tasks...")
    print("=" * 50)
    
    # Automatically run both CPU and memory intensive tasks
    import threading
    cpu_thread = threading.Thread(target=cpu_intensive_task)
    memory_thread = threading.Thread(target=memory_intensive_task)
    
    print("🚀 Starting high resource simulation...")
    cpu_thread.start()
    memory_thread.start()
    
    print("⏰ Running for 2 minutes to trigger anomaly detection...")
    cpu_thread.join()
    memory_thread.join()
    
    print("✅ High resource simulation complete!")
