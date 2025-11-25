#!/usr/bin/env python3
"""
System Activity Monitor
Generates detailed system usage reports and sends them via email
"""

import os
import sys
import json
import time
import psutil
import socket
import platform
import subprocess
from datetime import datetime, timedelta
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from typing import Dict, List, Optional

class SystemActivityMonitor:
    """Monitor and report detailed system activity"""
    
    def __init__(self):
        self.config_file = "config/prelogin_config.json"
        self.load_config()
        self.report_data = {
            'start_time': datetime.now(),
            'applications': [],
            'network_activity': [],
            'system_events': [],
            'performance_data': [],
            'security_events': []
        }
        
    def load_config(self):
        """Load email configuration"""
        try:
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
        except FileNotFoundError:
            # Default config
            self.config = {
                "email": {
                    "sender_email": "praga.jv@gmail.com",
                    "sender_password": "rpdqvzkcyswqzvym",
                    "recipient_email": "praga.jv@gmail.com",
                    "smtp_server": "smtp.gmail.com",
                    "smtp_port": 587
                }
            }
    
    def collect_running_applications(self) -> List[Dict]:
        """Collect information about running applications"""
        apps = []
        try:
            for proc in psutil.process_iter(['pid', 'name', 'create_time', 'memory_info', 'cpu_percent']):
                try:
                    proc_info = proc.info
                    if proc_info['name'] and proc_info['name'] != 'System Idle Process':
                        apps.append({
                            'name': proc_info['name'],
                            'pid': proc_info['pid'],
                            'start_time': datetime.fromtimestamp(proc_info['create_time']).strftime('%H:%M:%S'),
                            'memory_mb': round(proc_info['memory_info'].rss / 1024 / 1024, 1) if proc_info['memory_info'] else 0,
                            'cpu_percent': proc_info['cpu_percent'] or 0
                        })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        except Exception as e:
            print(f"Error collecting applications: {e}")
        
        # Sort by memory usage
        return sorted(apps, key=lambda x: x['memory_mb'], reverse=True)[:20]
    
    def collect_network_activity(self) -> Dict:
        """Collect network activity information"""
        try:
            # Get network connections
            connections = []
            for conn in psutil.net_connections(kind='inet'):
                if conn.status == 'ESTABLISHED' and conn.raddr:
                    connections.append({
                        'local': f"{conn.laddr.ip}:{conn.laddr.port}",
                        'remote': f"{conn.raddr.ip}:{conn.raddr.port}",
                        'status': conn.status
                    })
            
            # Get network I/O stats
            net_io = psutil.net_io_counters()
            
            return {
                'active_connections': connections[:10],
                'bytes_sent': round(net_io.bytes_sent / 1024 / 1024, 2),
                'bytes_received': round(net_io.bytes_recv / 1024 / 1024, 2),
                'packets_sent': net_io.packets_sent,
                'packets_received': net_io.packets_recv
            }
        except Exception as e:
            print(f"Error collecting network activity: {e}")
            return {}
    
    def collect_system_performance(self) -> Dict:
        """Collect system performance metrics"""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            
            # Memory usage
            memory = psutil.virtual_memory()
            
            # Disk usage
            disk = psutil.disk_usage('C:')
            
            # Battery info (if available)
            battery = None
            try:
                battery_info = psutil.sensors_battery()
                if battery_info:
                    battery = {
                        'percent': battery_info.percent,
                        'charging': battery_info.power_plugged,
                        'time_left': battery_info.secsleft if battery_info.secsleft != psutil.POWER_TIME_UNLIMITED else None
                    }
            except:
                pass
            
            # Boot time
            boot_time = datetime.fromtimestamp(psutil.boot_time())
            uptime = datetime.now() - boot_time
            
            return {
                'cpu_percent': cpu_percent,
                'cpu_count': cpu_count,
                'memory_percent': memory.percent,
                'memory_total_gb': round(memory.total / 1024 / 1024 / 1024, 1),
                'memory_used_gb': round(memory.used / 1024 / 1024 / 1024, 1),
                'disk_percent': round((disk.used / disk.total) * 100, 1),
                'disk_total_gb': round(disk.total / 1024 / 1024 / 1024, 1),
                'disk_free_gb': round(disk.free / 1024 / 1024 / 1024, 1),
                'battery': battery,
                'uptime_hours': round(uptime.total_seconds() / 3600, 1),
                'boot_time': boot_time.strftime('%Y-%m-%d %H:%M:%S')
            }
        except Exception as e:
            print(f"Error collecting performance data: {e}")
            return {}
    
    def collect_recent_files(self) -> List[Dict]:
        """Collect information about recently accessed files"""
        recent_files = []
        try:
            # Common recent file locations
            recent_paths = [
                os.path.expanduser("~\\Recent"),
                os.path.expanduser("~\\AppData\\Roaming\\Microsoft\\Windows\\Recent"),
                os.path.expanduser("~\\Documents"),
                os.path.expanduser("~\\Downloads")
            ]
            
            for path in recent_paths:
                if os.path.exists(path):
                    try:
                        for file in os.listdir(path)[:10]:  # Limit to 10 files per directory
                            file_path = os.path.join(path, file)
                            if os.path.isfile(file_path):
                                stat = os.stat(file_path)
                                recent_files.append({
                                    'name': file,
                                    'path': path,
                                    'size_kb': round(stat.st_size / 1024, 1),
                                    'modified': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
                                })
                    except (PermissionError, OSError):
                        continue
        except Exception as e:
            print(f"Error collecting recent files: {e}")
        
        # Sort by modification time
        return sorted(recent_files, key=lambda x: x['modified'], reverse=True)[:15]
    
    def collect_system_info(self) -> Dict:
        """Collect general system information"""
        try:
            # Get Windows version info
            try:
                version_info = platform.win32_ver()
                windows_version = f"{version_info[0]} {version_info[1]} Build {version_info[2]}"
            except:
                windows_version = platform.platform()
            
            # Get user info
            current_user = os.environ.get('USERNAME', 'Unknown')
            domain = os.environ.get('USERDOMAIN', 'Unknown')
            computer_name = socket.gethostname()
            
            # Get IP addresses
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(("8.8.8.8", 80))
                local_ip = s.getsockname()[0]
                s.close()
            except:
                local_ip = "Unknown"
            
            return {
                'computer_name': computer_name,
                'current_user': current_user,
                'domain': domain,
                'windows_version': windows_version,
                'python_version': platform.python_version(),
                'architecture': platform.architecture()[0],
                'processor': platform.processor(),
                'local_ip': local_ip,
                'report_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        except Exception as e:
            print(f"Error collecting system info: {e}")
            return {}
    
    def generate_activity_report(self) -> str:
        """Generate comprehensive HTML activity report"""
        print("📊 Generating comprehensive activity report...")
        
        # Collect all data
        applications = self.collect_running_applications()
        network_activity = self.collect_network_activity()
        performance = self.collect_system_performance()
        recent_files = self.collect_recent_files()
        system_info = self.collect_system_info()
        
        monitoring_duration = datetime.now() - self.report_data['start_time']
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; margin: 0; padding: 20px; background-color: #f5f5f5; }}
                .container {{ max-width: 1000px; margin: 0 auto; background-color: white; border-radius: 10px; overflow: hidden; box-shadow: 0 5px 15px rgba(0,0,0,0.1); }}
                .header {{ background: linear-gradient(135deg, #4e73df, #224abe); color: white; padding: 30px; text-align: center; }}
                .section {{ padding: 25px; border-bottom: 1px solid #e3e6f0; }}
                .section:last-child {{ border-bottom: none; }}
                .section h3 {{ color: #2e59d9; margin-top: 0; border-bottom: 2px solid #e3e6f0; padding-bottom: 10px; }}
                .stats-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin: 15px 0; }}
                .stat-card {{ background: #f8f9fc; border: 1px solid #e3e6f0; border-radius: 8px; padding: 15px; text-align: center; }}
                .stat-number {{ font-size: 24px; font-weight: bold; color: #2e59d9; }}
                .stat-label {{ font-size: 12px; color: #6c757d; margin-top: 5px; }}
                table {{ width: 100%; border-collapse: collapse; margin: 15px 0; }}
                th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #e3e6f0; }}
                th {{ background-color: #f8f9fc; font-weight: bold; color: #2e59d9; }}
                .progress-bar {{ width: 100%; height: 20px; background-color: #e3e6f0; border-radius: 10px; overflow: hidden; }}
                .progress-fill {{ height: 100%; transition: width 0.3s ease; }}
                .low {{ background-color: #1cc88a; }}
                .medium {{ background-color: #f6c23e; }}
                .high {{ background-color: #e74a3b; }}
                .footer {{ text-align: center; color: #6c757d; font-size: 12px; padding: 20px; background-color: #f8f9fc; }}
            </style>
        </head>
        <body>
            <div class="container">
                <!-- Header -->
                <div class="header">
                    <h1>🖥️ System Activity Report</h1>
                    <p>Comprehensive monitoring report for {system_info.get('computer_name', 'Unknown')}</p>
                    <p>Generated: {system_info.get('report_time', 'Unknown')} | Duration: {str(monitoring_duration).split('.')[0]}</p>
                </div>
                
                <!-- System Overview -->
                <div class="section">
                    <h3>💻 System Overview</h3>
                    <div class="stats-grid">
                        <div class="stat-card">
                            <div class="stat-number">{system_info.get('current_user', 'Unknown')}</div>
                            <div class="stat-label">Current User</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{performance.get('uptime_hours', 0)}h</div>
                            <div class="stat-label">System Uptime</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{len(applications)}</div>
                            <div class="stat-label">Running Applications</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{len(network_activity.get('active_connections', []))}</div>
                            <div class="stat-label">Network Connections</div>
                        </div>
                    </div>
                    
                    <table>
                        <tr><th>Property</th><th>Value</th></tr>
                        <tr><td>Computer Name</td><td>{system_info.get('computer_name', 'Unknown')}</td></tr>
                        <tr><td>Windows Version</td><td>{system_info.get('windows_version', 'Unknown')}</td></tr>
                        <tr><td>Processor</td><td>{system_info.get('processor', 'Unknown')}</td></tr>
                        <tr><td>Architecture</td><td>{system_info.get('architecture', 'Unknown')}</td></tr>
                        <tr><td>Domain</td><td>{system_info.get('domain', 'Unknown')}</td></tr>
                        <tr><td>Local IP</td><td>{system_info.get('local_ip', 'Unknown')}</td></tr>
                        <tr><td>Boot Time</td><td>{performance.get('boot_time', 'Unknown')}</td></tr>
                    </table>
                </div>
                
                <!-- Performance Metrics -->
                <div class="section">
                    <h3>📊 Performance Metrics</h3>
                    <div class="stats-grid">
                        <div class="stat-card">
                            <div class="stat-number">{performance.get('cpu_percent', 0)}%</div>
                            <div class="stat-label">CPU Usage</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{performance.get('memory_percent', 0)}%</div>
                            <div class="stat-label">Memory Usage</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{performance.get('disk_percent', 0)}%</div>
                            <div class="stat-label">Disk Usage</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{performance.get('cpu_count', 0)}</div>
                            <div class="stat-label">CPU Cores</div>
                        </div>
                    </div>
                    
                    <!-- CPU Usage Bar -->
                    <p><strong>CPU Usage:</strong></p>
                    <div class="progress-bar">
                        <div class="progress-fill {'high' if performance.get('cpu_percent', 0) > 80 else 'medium' if performance.get('cpu_percent', 0) > 50 else 'low'}" style="width: {performance.get('cpu_percent', 0)}%;"></div>
                    </div>
                    
                    <!-- Memory Usage Bar -->
                    <p><strong>Memory Usage:</strong> {performance.get('memory_used_gb', 0)} GB / {performance.get('memory_total_gb', 0)} GB</p>
                    <div class="progress-bar">
                        <div class="progress-fill {'high' if performance.get('memory_percent', 0) > 80 else 'medium' if performance.get('memory_percent', 0) > 60 else 'low'}" style="width: {performance.get('memory_percent', 0)}%;"></div>
                    </div>
                    
                    <!-- Disk Usage Bar -->
                    <p><strong>Disk Usage:</strong> {performance.get('disk_free_gb', 0)} GB free of {performance.get('disk_total_gb', 0)} GB</p>
                    <div class="progress-bar">
                        <div class="progress-fill {'high' if performance.get('disk_percent', 0) > 90 else 'medium' if performance.get('disk_percent', 0) > 75 else 'low'}" style="width: {performance.get('disk_percent', 0)}%;"></div>
                    </div>
                    
                    {f'''
                    <p><strong>Battery:</strong> {performance['battery']['percent']}% ({'Charging' if performance['battery']['charging'] else 'Not Charging'})</p>
                    <div class="progress-bar">
                        <div class="progress-fill {'high' if performance['battery']['percent'] > 50 else 'medium' if performance['battery']['percent'] > 20 else 'low'}" style="width: {performance['battery']['percent']}%;"></div>
                    </div>
                    ''' if performance.get('battery') else ''}
                </div>
                
                <!-- Running Applications -->
                <div class="section">
                    <h3>🔧 Running Applications (Top 20 by Memory)</h3>
                    <table>
                        <tr><th>Application</th><th>PID</th><th>Start Time</th><th>Memory (MB)</th><th>CPU %</th></tr>
        """
        
        for app in applications:
            html_content += f"""
                        <tr>
                            <td>{app['name']}</td>
                            <td>{app['pid']}</td>
                            <td>{app['start_time']}</td>
                            <td>{app['memory_mb']}</td>
                            <td>{app['cpu_percent']}</td>
                        </tr>
            """
        
        html_content += f"""
                    </table>
                </div>
                
                <!-- Network Activity -->
                <div class="section">
                    <h3>🌐 Network Activity</h3>
                    <div class="stats-grid">
                        <div class="stat-card">
                            <div class="stat-number">{network_activity.get('bytes_sent', 0)} MB</div>
                            <div class="stat-label">Data Sent</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{network_activity.get('bytes_received', 0)} MB</div>
                            <div class="stat-label">Data Received</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{network_activity.get('packets_sent', 0)}</div>
                            <div class="stat-label">Packets Sent</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{network_activity.get('packets_received', 0)}</div>
                            <div class="stat-label">Packets Received</div>
                        </div>
                    </div>
                    
                    <h4>Active Network Connections:</h4>
                    <table>
                        <tr><th>Local Address</th><th>Remote Address</th><th>Status</th></tr>
        """
        
        for conn in network_activity.get('active_connections', []):
            html_content += f"""
                        <tr>
                            <td>{conn['local']}</td>
                            <td>{conn['remote']}</td>
                            <td>{conn['status']}</td>
                        </tr>
            """
        
        html_content += f"""
                    </table>
                </div>
                
                <!-- Recent Files -->
                <div class="section">
                    <h3>📁 Recent File Activity</h3>
                    <table>
                        <tr><th>File Name</th><th>Location</th><th>Size (KB)</th><th>Last Modified</th></tr>
        """
        
        for file in recent_files:
            html_content += f"""
                        <tr>
                            <td>{file['name']}</td>
                            <td>{file['path']}</td>
                            <td>{file['size_kb']}</td>
                            <td>{file['modified']}</td>
                        </tr>
            """
        
        html_content += f"""
                    </table>
                </div>
                
                <!-- Footer -->
                <div class="footer">
                    <p><strong>🛡️ Enhanced Anomaly Detection System - Activity Monitor</strong></p>
                    <p>Report generated automatically by system monitoring service</p>
                    <p>For security alerts and real-time monitoring, check your email notifications</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html_content
    
    def send_activity_report(self):
        """Send the activity report via email"""
        try:
            print("📧 Sending comprehensive activity report...")
            
            html_content = self.generate_activity_report()
            
            # Email configuration
            email_config = self.config["email"]
            
            # Create email
            msg = MIMEMultipart('related')
            msg['From'] = email_config["sender_email"]
            msg['To'] = email_config["recipient_email"]
            msg['Subject'] = f"📊 System Activity Report - {socket.gethostname()} - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            
            # Attach HTML content
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            # Send email
            server = smtplib.SMTP(email_config["smtp_server"], email_config["smtp_port"])
            server.starttls()
            server.login(email_config["sender_email"], email_config["sender_password"])
            server.send_message(msg)
            server.quit()
            
            print("✅ Activity report sent successfully!")
            
        except Exception as e:
            print(f"❌ Failed to send activity report: {e}")
    
    def send_monitoring_approval_report(self, activity_summary: Dict):
        """Send immediate comprehensive report when user approves monitoring"""
        try:
            print("📧 Sending monitoring approval confirmation report...")
            
            # Generate special approval report
            html_content = self.generate_monitoring_approval_report(activity_summary)
            
            # Email configuration
            email_config = self.config["email"]
            
            # Create email
            msg = MIMEMultipart('related')
            msg['From'] = email_config["sender_email"]
            msg['To'] = email_config["recipient_email"]
            msg['Subject'] = f"✅ Monitoring Approved - Enhanced Reporting Active - {socket.gethostname()}"
            
            # Attach HTML content
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            # Send email
            server = smtplib.SMTP(email_config["smtp_server"], email_config["smtp_port"])
            server.starttls()
            server.login(email_config["sender_email"], email_config["sender_password"])
            server.send_message(msg)
            server.quit()
            
            print("✅ Monitoring approval confirmation sent successfully!")
            
        except Exception as e:
            print(f"❌ Failed to send monitoring approval report: {e}")
    
    def generate_monitoring_approval_report(self, activity_summary: Dict) -> str:
        """Generate HTML report for monitoring approval confirmation"""
        system_info = self.collect_system_info()
        performance = self.collect_system_performance()
        
        activities = activity_summary.get('activities', [])
        summary = activity_summary.get('summary', {})
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; margin: 0; padding: 20px; background-color: #f8f9fa; }}
                .container {{ max-width: 800px; margin: 0 auto; background-color: white; border-radius: 10px; overflow: hidden; box-shadow: 0 5px 15px rgba(0,0,0,0.1); }}
                .header {{ background: linear-gradient(135deg, #28a745, #20c997); color: white; padding: 30px; text-align: center; }}
                .section {{ padding: 25px; border-bottom: 1px solid #e3e6f0; }}
                .section:last-child {{ border-bottom: none; }}
                .section h3 {{ color: #28a745; margin-top: 0; border-bottom: 2px solid #e3e6f0; padding-bottom: 10px; }}
                .approval-box {{ background: linear-gradient(135deg, #d4edda, #c3e6cb); border: 1px solid #c3e6cb; border-radius: 8px; padding: 20px; margin: 20px 0; }}
                .feature-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 15px; margin: 20px 0; }}
                .feature-card {{ background: #f8f9fa; border: 1px solid #e3e6f0; border-radius: 8px; padding: 15px; border-left: 4px solid #28a745; }}
                .stats-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 15px; margin: 15px 0; }}
                .stat-card {{ background: #f8f9fc; border: 1px solid #e3e6f0; border-radius: 8px; padding: 15px; text-align: center; }}
                .stat-number {{ font-size: 20px; font-weight: bold; color: #28a745; }}
                .stat-label {{ font-size: 12px; color: #6c757d; margin-top: 5px; }}
                table {{ width: 100%; border-collapse: collapse; margin: 15px 0; }}
                th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #e3e6f0; }}
                th {{ background-color: #f8f9fc; font-weight: bold; color: #28a745; }}
                .footer {{ text-align: center; color: #6c757d; font-size: 12px; padding: 20px; background-color: #f8f9fc; }}
                .activity-item {{ background: #f8f9fa; border-left: 3px solid #28a745; padding: 10px; margin: 5px 0; border-radius: 5px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <!-- Header -->
                <div class="header">
                    <h1>✅ Monitoring Approved Successfully!</h1>
                    <p>Enhanced comprehensive reporting is now active</p>
                    <p>System: {system_info.get('computer_name', 'Unknown')} | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
                
                <!-- Approval Confirmation -->
                <div class="section">
                    <div class="approval-box">
                        <h3 style="color: #155724; margin-top: 0;">🎉 Thank You for Approving Monitoring!</h3>
                        <p><strong>Your monitoring preferences have been updated successfully.</strong></p>
                        <p>From now on, you'll receive comprehensive activity reports instead of frequent individual alerts.</p>
                    </div>
                    
                    <div class="feature-grid">
                        <div class="feature-card">
                            <h4>📧 No More Spam Alerts</h4>
                            <p>Individual threat alerts for normal activities have been disabled. You'll only receive critical security alerts for high-risk threats.</p>
                        </div>
                        <div class="feature-card">
                            <h4>📊 Comprehensive Reports</h4>
                            <p>Detailed activity reports every 4 hours with complete system usage, performance metrics, and security status.</p>
                        </div>
                        <div class="feature-card">
                            <h4>🛡️ Smart Monitoring</h4>
                            <p>Intelligent threat detection continues in the background. Critical threats will still trigger immediate alerts.</p>
                        </div>
                        <div class="feature-card">
                            <h4>📋 Complete Logs</h4>
                            <p>All system activity is logged and included in comprehensive reports for your review.</p>
                        </div>
                    </div>
                </div>
                
                <!-- Recent Activity Summary -->
                <div class="section">
                    <h3>📊 Recent Activity Summary ({summary.get('time_range', 'Last 24 hours')})</h3>
                    
                    <div class="stats-grid">
                        <div class="stat-card">
                            <div class="stat-number">{summary.get('total_activities', 0)}</div>
                            <div class="stat-label">Total Activities</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{len(summary.get('activity_types', {}))}</div>
                            <div class="stat-label">Activity Types</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{performance.get('cpu_percent', 0)}%</div>
                            <div class="stat-label">Current CPU</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">{performance.get('memory_percent', 0)}%</div>
                            <div class="stat-label">Current Memory</div>
                        </div>
                    </div>
                    
                    <h4>Activity Types Breakdown:</h4>
                    <table>
                        <tr><th>Activity Type</th><th>Count</th><th>Status</th></tr>
        """
        
        for activity_type, count in summary.get('activity_types', {}).items():
            html_content += f"""
                        <tr>
                            <td>{activity_type.replace('_', ' ').title()}</td>
                            <td>{count}</td>
                            <td>✅ Now monitored silently</td>
                        </tr>
            """
        
        html_content += f"""
                    </table>
                    
                    <h4>Recent Activities (Last 10):</h4>
        """
        
        recent_activities = activities[-10:] if len(activities) > 10 else activities
        
        for activity in recent_activities:
            activity_time = datetime.fromisoformat(activity['timestamp']).strftime('%H:%M:%S')
            activity_type = activity['type'].replace('_', ' ').title()
            html_content += f"""
                    <div class="activity-item">
                        <strong>{activity_time}</strong> - {activity_type}
                        <span style="color: #6c757d; margin-left: 10px;">✅ Logged for reporting</span>
                    </div>
            """
        
        html_content += f"""
                </div>
                
                <!-- System Status -->
                <div class="section">
                    <h3>💻 Current System Status</h3>
                    <table>
                        <tr><th>Metric</th><th>Current Value</th><th>Status</th></tr>
                        <tr>
                            <td>CPU Usage</td>
                            <td>{performance.get('cpu_percent', 0)}%</td>
                            <td>{'🟢 Normal' if performance.get('cpu_percent', 0) < 70 else '🟡 Moderate' if performance.get('cpu_percent', 0) < 90 else '🔴 High'}</td>
                        </tr>
                        <tr>
                            <td>Memory Usage</td>
                            <td>{performance.get('memory_percent', 0)}%</td>
                            <td>{'🟢 Normal' if performance.get('memory_percent', 0) < 70 else '🟡 Moderate' if performance.get('memory_percent', 0) < 85 else '🔴 High'}</td>
                        </tr>
                        <tr>
                            <td>Disk Usage</td>
                            <td>{performance.get('disk_percent', 0)}%</td>
                            <td>{'🟢 Normal' if performance.get('disk_percent', 0) < 80 else '🟡 Moderate' if performance.get('disk_percent', 0) < 90 else '🔴 High'}</td>
                        </tr>
                        <tr>
                            <td>System Uptime</td>
                            <td>{performance.get('uptime_hours', 0)} hours</td>
                            <td>🟢 Stable</td>
                        </tr>
                        <tr>
                            <td>Monitoring State</td>
                            <td>Enhanced Reporting Mode</td>
                            <td>✅ Active</td>
                        </tr>
                    </table>
                </div>
                
                <!-- What's Next -->
                <div class="section">
                    <h3>🔮 What's Next?</h3>
                    <div class="approval-box">
                        <h4 style="color: #155724; margin-top: 0;">📧 Your New Email Schedule:</h4>
                        <ul>
                            <li><strong>📊 Comprehensive Reports:</strong> Every 4 hours with detailed system activity</li>
                            <li><strong>🚨 Critical Alerts Only:</strong> Immediate notifications for high-risk threats</li>
                            <li><strong>📋 Weekly Summaries:</strong> Detailed weekly system usage reports</li>
                            <li><strong>🛡️ Security Updates:</strong> Important security events and recommendations</li>
                        </ul>
                        <p><strong>Note:</strong> You can always change these preferences by accessing the monitoring dashboard.</p>
                    </div>
                </div>
                
                <!-- Footer -->
                <div class="footer">
                    <p><strong>🛡️ Enhanced Anomaly Detection System - Monitoring Approved</strong></p>
                    <p>Comprehensive reporting mode is now active for {system_info.get('computer_name', 'your system')}</p>
                    <p>Next comprehensive report scheduled in 4 hours</p>
                    <p style="margin-top: 15px; font-size: 10px;">
                        Report ID: APPROVAL-{datetime.now().strftime('%Y%m%d-%H%M%S')}<br>
                        Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                    </p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html_content

def main():
    """Generate and send activity report"""
    monitor = SystemActivityMonitor()
    monitor.send_activity_report()

if __name__ == "__main__":
    main()
