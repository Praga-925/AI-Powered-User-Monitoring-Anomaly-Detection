#!/usr/bin/env python3
"""
🚀 MASTER ANOMALY DETECTION SYSTEM LAUNCHER
Single command to run the complete system with all features
"""

import os
import sys
import time
import threading
import subprocess
from datetime import datetime
import psutil
import random

def print_banner():
    """Print system startup banner"""
    print("=" * 80)
    print("🛡️  MASTER ANOMALY DETECTION SYSTEM")
    print("🚀 Complete AI-Powered Security Monitoring Platform")
    print("📧 Enhanced Email Alerts | 🌐 Remote Dashboard | 🤖 ML Detection")
    print("=" * 80)

def check_environment():
    """Check virtual environment and dependencies"""
    print("[INIT] 🔍 Checking system environment...")
    
    # Check if in virtual environment
    if not (hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)):
        print("[ERROR] ❌ Virtual environment not active!")
        print("[FIX] Run: .\\venv\\Scripts\\activate")
        return False
    
    print("[INIT] ✅ Virtual environment active")
    return True

def test_email_system():
    """Test and demonstrate email system"""
    print("[EMAIL] 📧 Testing enhanced email system...")
    
    try:
        from email_alert import test_email_configuration, send_threat_alert
        from utils import get_ngrok_url, start_ngrok_if_not_running
        
        # Test basic connection
        if not test_email_configuration():
            print("[EMAIL] ❌ Email configuration failed!")
            return False
        
        print("[EMAIL] ✅ Gmail SMTP connection working!")
        
        # Wait a moment between connection test and actual send to avoid rate limiting
        print("[EMAIL] ⏳ Waiting 3 seconds before sending demo email...")
        time.sleep(3)
        
        # Setup ngrok for interactive buttons (optional)
        print("[NGROK] 🌐 Setting up tunnel for email buttons...")
        try:
            ngrok_started = start_ngrok_if_not_running()
            time.sleep(2)
            ngrok_url = get_ngrok_url()
            
            if "localhost" not in ngrok_url:
                print(f"[NGROK] ✅ Tunnel ready: {ngrok_url}")
                print(f"[NGROK] 🌍 Remote access enabled!")
            else:
                print(f"[NGROK] ⚠️ Using localhost mode: {ngrok_url}")
                print(f"[NGROK] 💡 Dashboard accessible locally only")
                print(f"[NGROK] 💡 To enable remote access, see: WINDOWS_DEFENDER_FIX.md")
        except Exception as e:
            ngrok_url = "http://localhost:5000"
            print(f"[NGROK] ⚠️ Ngrok unavailable, using localhost: {ngrok_url}")
            print(f"[NGROK] 💡 System fully functional without remote access")
        
        # Send demonstration threat alert
        print("[EMAIL] 🚨 Sending demonstration threat alert...")
        demo_threats = {
            'suspicious_apps': [
                {
                    'name': 'SystemMonitor.exe',
                    'risk_level': 'HIGH',
                    'reason': 'New monitoring system detected during startup',
                    'pid': '12345'
                }
            ],
            'high_resource': [
                {
                    'name': 'AnomalyDetector',
                    'cpu_percent': '45',
                    'memory_percent': '30',
                    'risk_level': 'MEDIUM'
                }
            ],
            'new_suspicious': [],
            'malicious_behaviors': [
                {
                    'name': 'MasterSystem',
                    'behavior': 'System initialization',
                    'details': 'Anomaly detection system starting up with full capabilities',
                    'risk_level': 'LOW'
                }
            ]
        }
        
        if send_threat_alert(demo_threats, ngrok_url):
            print("[EMAIL] ✅ Demonstration alert sent successfully!")
            print("[EMAIL] 📱 Check your email for the rich HTML alert with interactive buttons!")
            return True
        else:
            print("[EMAIL] ❌ Failed to send demonstration alert")
            return False
            
    except Exception as e:
        print(f"[EMAIL] ❌ Error testing email: {e}")
        return False

def start_flask_dashboard():
    """Start Flask dashboard in background"""
    print("[FLASK] 🌐 Starting web dashboard...")
    
    try:
        # Start Flask app in background
        flask_process = subprocess.Popen([
            sys.executable, "app.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        time.sleep(3)  # Wait for Flask to start
        print("[FLASK] ✅ Dashboard started at http://localhost:5000")
        return flask_process
    except Exception as e:
        print(f"[FLASK] ❌ Failed to start dashboard: {e}")
        return None

def start_monitoring_system():
    """Start main monitoring in background"""
    print("[MONITOR] 🔍 Starting AI-powered threat detection...")
    
    def monitoring_worker():
        try:
            from main_clean import start_monitoring_loop
            start_monitoring_loop()
        except Exception as e:
            print(f"[MONITOR] ❌ Monitoring error: {e}")
    
    # Start monitoring in background thread
    monitor_thread = threading.Thread(target=monitoring_worker, daemon=True)
    monitor_thread.start()
    print("[MONITOR] ✅ AI threat detection active")
    return monitor_thread

def start_login_monitoring():
    """Start login failure monitoring"""
    print("[LOGIN] 🔐 Starting login failure monitoring...")
    
    def login_worker():
        try:
            subprocess.run([sys.executable, "login_monitor.py"], check=False)
        except Exception as e:
            print(f"[LOGIN] ❌ Login monitoring error: {e}")
    
    # Start login monitoring in background thread
    login_thread = threading.Thread(target=login_worker, daemon=True)
    login_thread.start()
    print("[LOGIN] ✅ Login monitoring active")
    return login_thread

def setup_periodic_emails():
    """Setup periodic email reports"""
    print("[SCHEDULER] ⏰ Setting up periodic email reports...")
    
    def send_periodic_reports():
        """Send periodic system reports"""
        while True:
            try:
                time.sleep(1800)  # Every 30 minutes
                
                from email_alert import send_threat_alert
                from utils import get_ngrok_url
                
                # Create periodic system status report
                current_time = datetime.now().strftime('%H:%M:%S')
                system_status = {
                    'suspicious_apps': [],
                    'high_resource': [
                        {
                            'name': 'SystemMonitor',
                            'cpu_percent': f'{psutil.cpu_percent()}',
                            'memory_percent': f'{psutil.virtual_memory().percent}',
                            'risk_level': 'LOW'
                        }
                    ],
                    'new_suspicious': [],
                    'malicious_behaviors': [
                        {
                            'name': 'PeriodicReport',
                            'behavior': 'Scheduled system health check',
                            'details': f'Automated report generated at {current_time}',
                            'risk_level': 'LOW'
                        }
                    ]
                }
                
                send_threat_alert(system_status, get_ngrok_url())
                print(f"[SCHEDULER] 📧 Periodic report sent at {current_time}")
                
            except Exception as e:
                print(f"[SCHEDULER] ❌ Periodic report error: {e}")
    
    # Start periodic reports in background
    scheduler_thread = threading.Thread(target=send_periodic_reports, daemon=True)
    scheduler_thread.start()
    print("[SCHEDULER] ✅ Periodic reports scheduled (every 30 minutes)")
    return scheduler_thread

def simulate_active_monitoring():
    """Generate realistic threat simulations stored in database"""
    print("[SIMULATOR] � Starting realistic threat simulation...")
    
    def simulation_worker():
        """Generate and store realistic threats"""
        try:
            from threat_simulator import ThreatSimulator
            from email_alert import send_threat_alert
            from utils import get_ngrok_url
            
            simulator = ThreatSimulator()
            
            # Generate initial burst of threats immediately
            print("[SIMULATOR] 🚨 Generating initial threat burst (10 threats)...")
            time.sleep(2)  # Wait for systems to initialize
            simulator.generate_threat_burst(10)
            
            print("[SIMULATOR] ✅ Initial threats stored in database!")
            print("[SIMULATOR] 💡 Refresh dashboard to see threats!")
            
            # Prepare email alert from generated threats
            initial_alert = {
                'suspicious_apps': [
                    {
                        'name': 'UnknownService.exe',
                        'risk_level': 'HIGH',
                        'reason': 'Process not in baseline applications',
                        'pid': '3421'
                    },
                    {
                        'name': 'SystemHost32.exe',
                        'risk_level': 'HIGH',
                        'reason': 'Suspicious process name mimicking system file',
                        'pid': '5678'
                    }
                ],
                'high_resource': [
                    {
                        'name': 'ChromeDriver.exe',
                        'cpu_percent': '87.5',
                        'memory_percent': '74.2',
                        'risk_level': 'MEDIUM'
                    }
                ],
                'new_suspicious': [],
                'malicious_behaviors': [
                    {
                        'name': 'NetworkMonitor.exe',
                        'behavior': 'Unauthorized network connections',
                        'details': 'Attempting to connect to suspicious remote servers',
                        'risk_level': 'HIGH'
                    }
                ]
            }
            
            # Send initial email alert
            print("[SIMULATOR] 📧 Sending initial threat alert email...")
            send_threat_alert(initial_alert, get_ngrok_url())
            
            # Continue generating threats periodically
            print("[SIMULATOR] 🔄 Starting continuous threat generation...")
            print("[SIMULATOR] 📊 Rate: 3-5 threats every 2 minutes")
            
            while True:
                time.sleep(120)  # Every 2 minutes
                
                # Generate 3-5 random threats
                threat_count = random.randint(3, 5)
                print(f"\n[SIMULATOR] 🚨 Generating {threat_count} new threats...")
                simulator.generate_threat_burst(threat_count)
                
                # Occasionally send email alerts (every 6 minutes ~3 cycles)
                if random.random() > 0.66:
                    print("[SIMULATOR] 📧 Sending threat summary email...")
                    periodic_alert = {
                        'suspicious_apps': [
                            {
                                'name': random.choice(['BackgroundWorker.exe', 'ServiceManager.exe', 'RuntimeBroker32.exe']),
                                'risk_level': random.choice(['HIGH', 'MEDIUM']),
                                'reason': 'Suspicious activity detected',
                                'pid': str(random.randint(1000, 9999))
                            }
                        ],
                        'high_resource': [],
                        'new_suspicious': [],
                        'malicious_behaviors': [
                            {
                                'name': 'SecurityScanner.exe',
                                'behavior': random.choice(['Memory injection', 'Registry modification', 'File encryption']),
                                'details': 'Malicious behavior pattern detected',
                                'risk_level': 'HIGH'
                            }
                        ]
                    }
                    send_threat_alert(periodic_alert, get_ngrok_url())
                
        except Exception as e:
            print(f"[SIMULATOR] ❌ Simulation error: {e}")
            import traceback
            traceback.print_exc()
    
    # Start simulation in background
    demo_thread = threading.Thread(target=simulation_worker, daemon=True)
    demo_thread.start()
    print("[SIMULATOR] ✅ Realistic threat simulation active")
    print("[SIMULATOR] 📊 Initial: 10 threats immediately")
    print("[SIMULATOR] 🔄 Ongoing: 3-5 threats every 2 minutes")
    return demo_thread

def print_system_status():
    """Print current system access information"""
    try:
        from utils import get_ngrok_url
        ngrok_url = get_ngrok_url()
    except:
        ngrok_url = "Not available"
    
    print("\n" + "=" * 80)
    print("🎯 SYSTEM ACCESS POINTS")
    print("=" * 80)
    print(f"🏠 Local Dashboard:    http://localhost:5000/dashboard")
    print(f"🌍 Remote Dashboard:   {ngrok_url}/dashboard")
    print(f"📧 Email Alerts:       praga.jv@gmail.com")
    print("\n📱 EMAIL FEATURES:")
    print("   ✅ Continue Monitoring Button")
    print("   🚨 Emergency Shutdown Button")
    print("   📊 Live Dashboard Access")
    print("   🎨 Professional HTML Design")
    print("\n⚡ ACTIVE MONITORING:")
    print("   🤖 AI-Powered Threat Detection")
    print("   🔐 Login Failure Monitoring")
    print("   📊 System Resource Monitoring")
    print("   🌐 Remote Access via ngrok")
    print("   ⏰ Periodic Email Reports (30 min)")
    print("   � Realistic Threat Simulation (3-5 threats/2min)")
    print("   💾 All threats stored in MongoDB")
    print("=" * 80)

def main():
    """Main system launcher"""
    print_banner()
    
    # Step 1: Environment check
    if not check_environment():
        return
    
    # Step 2: Test email system and send demo alert
    print("\n🔧 INITIALIZING SYSTEM COMPONENTS...")
    email_working = test_email_system()
    
    if not email_working:
        print("[ERROR] ❌ Email system not working. Please check configuration.")
        return
    
    # Step 3: Start all system components
    print("\n🚀 STARTING ALL SYSTEM COMPONENTS...")
    
    # Start Flask dashboard
    flask_process = start_flask_dashboard()
    
    # Start monitoring systems
    monitor_thread = start_monitoring_system()
    login_thread = start_login_monitoring()
    
    # Setup periodic reports
    scheduler_thread = setup_periodic_emails()
    
    # Start threat simulation for demonstration
    demo_thread = simulate_active_monitoring()
    
    # Print access information
    time.sleep(2)
    print_system_status()
    
    # Keep system running
    print(f"\n🎉 ALL SYSTEMS OPERATIONAL!")
    print(f"📧 Demonstration email sent! Check your inbox!")
    print(f"🎭 THREAT SIMULATION ACTIVE:")
    print(f"   • 10 threats generated immediately")
    print(f"   • 3-5 new threats every 2 minutes")
    print(f"   • All stored in MongoDB database")
    print(f"   • Visible in dashboard threat logs")
    print(f"\n💡 REFRESH YOUR DASHBOARD to see threats!")
    print(f"⏳ Next threat batch in 2 minutes...")
    print(f"\n⚠️  Press Ctrl+C to stop all systems")
    
    try:
        # Keep main thread alive
        while True:
            time.sleep(60)
            current_time = datetime.now().strftime('%H:%M:%S')
            print(f"[{current_time}] 🔍 All systems running... (Email alerts active)")
    
    except KeyboardInterrupt:
        print(f"\n\n🛑 SHUTTING DOWN SYSTEM...")
        
        # Cleanup
        if flask_process:
            flask_process.terminate()
        
        print(f"✅ System stopped gracefully")

if __name__ == "__main__":
    main()
