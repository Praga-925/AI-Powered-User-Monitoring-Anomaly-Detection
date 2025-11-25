#!/usr/bin/env python3
"""
Pre-Login Security Monitor Launcher
Simplified launcher for Windows startup integration
Runs the pre-login monitoring system silently in the background
"""

import os
import sys
import time
import subprocess
from datetime import datetime

def main():
    """Main launcher function"""
    # Set up logging
    log_file = os.path.join(os.path.dirname(__file__), "logs", "prelogin_launcher.log")
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    def log_message(message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        try:
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(log_entry)
        except:
            pass  # Silent fail for logging
        
        # Also print to console if not in silent mode
        if "--silent" not in sys.argv:
            print(log_entry.strip())
    
    log_message("🚀 Pre-Login Security Monitor Launcher starting...")
    
    try:
        # Change to script directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        os.chdir(script_dir)
        log_message(f"Working directory: {script_dir}")
        
        # Import and start the pre-login monitor
        from prelogin_monitor import PreLoginSecurityMonitor
        
        log_message("📋 Pre-Login Security Monitor module loaded")
        
        # Create monitor instance
        monitor = PreLoginSecurityMonitor()
        log_message("✅ Monitor instance created")
        
        # Start monitoring
        log_message("🔍 Starting real-time pre-login monitoring...")
        log_message("🎯 Monitoring for unknown user login attempts")
        log_message("📸 Silent webcam capture enabled")
        log_message("📧 Immediate email alerts enabled")
        
        # Start the monitoring (this will block)
        monitor.start_real_time_monitoring()
        
    except KeyboardInterrupt:
        log_message("🛑 Pre-Login Monitor stopped by user")
    except ImportError as e:
        log_message(f"❌ Import error: {e}")
        log_message("💡 Make sure all required packages are installed")
        
        # Fallback: try to install required packages
        try:
            log_message("🔧 Attempting to install required packages...")
            subprocess.run([sys.executable, "-m", "pip", "install", "opencv-python", "pymongo", "requests"], 
                          capture_output=True, timeout=60)
            log_message("✅ Package installation attempted")
        except:
            log_message("⚠️ Package installation failed")
            
    except Exception as e:
        log_message(f"❌ Critical error: {e}")
        log_message("💡 Check configuration and permissions")
        
        # Try to restart after a delay
        if "--no-restart" not in sys.argv:
            log_message("🔄 Attempting restart in 30 seconds...")
            time.sleep(30)
            
            try:
                # Restart this script
                subprocess.Popen([sys.executable, __file__, "--silent", "--no-restart"])
                log_message("🔄 Restart initiated")
            except:
                log_message("❌ Restart failed")
    
    finally:
        log_message("👋 Pre-Login Security Monitor Launcher stopped")

if __name__ == "__main__":
    main()
