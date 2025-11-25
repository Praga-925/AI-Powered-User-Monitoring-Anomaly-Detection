#!/usr/bin/env python3
"""
Enhanced Monitoring State Manager
Manages monitoring states and prevents spam emails
"""

import os
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional

class MonitoringStateManager:
    """Manages monitoring states to prevent spam emails and provide comprehensive reports"""
    
    def __init__(self):
        self.state_file = "config/monitoring_state.json"
        self.activity_log_file = "logs/activity_log.json"
        
        # Monitoring states
        self.STATES = {
            'ALERT_MODE': 'alert',          # Send immediate alerts
            'MONITORING_APPROVED': 'approved',  # User approved monitoring
            'COMPREHENSIVE_REPORTING': 'reporting'  # Send detailed reports only
        }
        
        # Default settings
        self.alert_cooldown = 3600  # 1 hour between same type alerts
        self.report_interval = 14400  # 4 hours between comprehensive reports
        
        self.load_state()
        
    def load_state(self):
        """Load monitoring state from file"""
        try:
            if os.path.exists(self.state_file):
                with open(self.state_file, 'r') as f:
                    data = json.load(f)
                    self.current_state = data.get('current_state', self.STATES['ALERT_MODE'])
                    self.last_alert_times = data.get('last_alert_times', {})
                    self.last_report_time = data.get('last_report_time', None)
                    self.approved_activities = data.get('approved_activities', [])
                    self.user_preferences = data.get('user_preferences', {})
            else:
                self.current_state = self.STATES['ALERT_MODE']
                self.last_alert_times = {}
                self.last_report_time = None
                self.approved_activities = []
                self.user_preferences = {}
                self.save_state()
        except Exception as e:
            print(f"[STATE] Error loading state: {e}")
            self.reset_state()
    
    def save_state(self):
        """Save monitoring state to file"""
        try:
            os.makedirs(os.path.dirname(self.state_file), exist_ok=True)
            data = {
                'current_state': self.current_state,
                'last_alert_times': self.last_alert_times,
                'last_report_time': self.last_report_time,
                'approved_activities': self.approved_activities,
                'user_preferences': self.user_preferences,
                'last_updated': datetime.now().isoformat()
            }
            with open(self.state_file, 'w') as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f"[STATE] Error saving state: {e}")
    
    def reset_state(self):
        """Reset to default alert mode"""
        self.current_state = self.STATES['ALERT_MODE']
        self.last_alert_times = {}
        self.last_report_time = None
        self.approved_activities = []
        self.user_preferences = {}
        self.save_state()
    
    def approve_monitoring(self, activity_type: str = "general"):
        """User clicked 'Continue Monitoring' - switch to approved monitoring mode"""
        self.current_state = self.STATES['MONITORING_APPROVED']
        
        # Add activity to approved list
        if activity_type not in self.approved_activities:
            self.approved_activities.append(activity_type)
        
        # Set preferences for comprehensive reporting
        self.user_preferences.update({
            'comprehensive_reports': True,
            'immediate_alerts': False,
            'report_frequency': 'every_4_hours',
            'approved_timestamp': datetime.now().isoformat()
        })
        
        self.save_state()
        print(f"[STATE] ✅ Monitoring approved for '{activity_type}' - Switching to comprehensive reporting mode")
        
        # Trigger immediate comprehensive report
        self.send_monitoring_approval_confirmation()
    
    def should_send_alert(self, alert_type: str, threat_details: Dict = None) -> bool:
        """Check if we should send an alert based on current state and cooldown"""
        current_time = datetime.now()
        
        # If in approved monitoring mode, only send alerts for critical threats
        if self.current_state == self.STATES['MONITORING_APPROVED']:
            if threat_details and self.is_critical_threat(threat_details):
                print(f"[STATE] 🚨 Critical threat detected - overriding approved monitoring mode")
                return True
            else:
                print(f"[STATE] 📊 In approved monitoring mode - logging activity for comprehensive report")
                self.log_activity(alert_type, threat_details)
                return False
        
        # Check cooldown for regular alerts
        last_alert = self.last_alert_times.get(alert_type)
        if last_alert:
            last_time = datetime.fromisoformat(last_alert)
            if current_time - last_time < timedelta(seconds=self.alert_cooldown):
                print(f"[STATE] ⏰ Alert cooldown active for '{alert_type}' - skipping")
                return False
        
        # Update last alert time
        self.last_alert_times[alert_type] = current_time.isoformat()
        self.save_state()
        return True
    
    def is_critical_threat(self, threat_details: Dict) -> bool:
        """Determine if a threat is critical enough to override approved monitoring"""
        if not threat_details:
            return False
        
        critical_indicators = [
            # Check for high-risk threats
            any(
                item.get('risk') == 'HIGH' 
                for category in threat_details.values() 
                if isinstance(category, list)
                for item in category
                if isinstance(item, dict)
            ),
            # Check for malicious behaviors
            len(threat_details.get('malicious_behaviors', [])) > 0,
            # Check for multiple new suspicious apps
            len(threat_details.get('new_suspicious_apps', [])) > 3
        ]
        
        return any(critical_indicators)
    
    def log_activity(self, activity_type: str, details: Dict):
        """Log activity for comprehensive reporting"""
        try:
            os.makedirs(os.path.dirname(self.activity_log_file), exist_ok=True)
            
            activity_entry = {
                'timestamp': datetime.now().isoformat(),
                'type': activity_type,
                'details': details,
                'state': self.current_state
            }
            
            # Load existing log
            activity_log = []
            if os.path.exists(self.activity_log_file):
                try:
                    with open(self.activity_log_file, 'r') as f:
                        activity_log = json.load(f)
                except:
                    activity_log = []
            
            # Add new entry
            activity_log.append(activity_entry)
            
            # Keep only last 1000 entries
            if len(activity_log) > 1000:
                activity_log = activity_log[-1000:]
            
            # Save updated log
            with open(self.activity_log_file, 'w') as f:
                json.dump(activity_log, f, indent=2)
                
        except Exception as e:
            print(f"[STATE] Error logging activity: {e}")
    
    def should_send_comprehensive_report(self) -> bool:
        """Check if it's time to send a comprehensive report"""
        if self.current_state != self.STATES['MONITORING_APPROVED']:
            return False
        
        current_time = datetime.now()
        
        if not self.last_report_time:
            return True
        
        last_time = datetime.fromisoformat(self.last_report_time)
        return current_time - last_time >= timedelta(seconds=self.report_interval)
    
    def mark_report_sent(self):
        """Mark that a comprehensive report was sent"""
        self.last_report_time = datetime.now().isoformat()
        self.save_state()
    
    def get_activity_summary(self, hours_back: int = 4) -> Dict:
        """Get activity summary for comprehensive reporting"""
        try:
            if not os.path.exists(self.activity_log_file):
                return {'activities': [], 'summary': {}}
            
            with open(self.activity_log_file, 'r') as f:
                activity_log = json.load(f)
            
            # Filter recent activities
            cutoff_time = datetime.now() - timedelta(hours=hours_back)
            recent_activities = [
                activity for activity in activity_log
                if datetime.fromisoformat(activity['timestamp']) > cutoff_time
            ]
            
            # Generate summary
            summary = {
                'total_activities': len(recent_activities),
                'activity_types': {},
                'time_range': f"Last {hours_back} hours",
                'state': self.current_state
            }
            
            for activity in recent_activities:
                activity_type = activity['type']
                summary['activity_types'][activity_type] = summary['activity_types'].get(activity_type, 0) + 1
            
            return {
                'activities': recent_activities,
                'summary': summary
            }
            
        except Exception as e:
            print(f"[STATE] Error getting activity summary: {e}")
            return {'activities': [], 'summary': {}}
    
    def send_monitoring_approval_confirmation(self):
        """Send immediate confirmation that monitoring has been approved"""
        try:
            from activity_reporter import SystemActivityMonitor
            
            print("[STATE] 📧 Sending monitoring approval confirmation...")
            
            # Create comprehensive activity reporter
            reporter = SystemActivityMonitor()
            
            # Send immediate comprehensive report
            reporter.send_monitoring_approval_report(self.get_activity_summary(24))  # Last 24 hours
            
        except Exception as e:
            print(f"[STATE] Error sending approval confirmation: {e}")
    
    def get_state_info(self) -> Dict:
        """Get current state information"""
        return {
            'current_state': self.current_state,
            'state_description': self.get_state_description(),
            'approved_activities': self.approved_activities,
            'last_report_time': self.last_report_time,
            'user_preferences': self.user_preferences,
            'alert_cooldowns': self.last_alert_times
        }
    
    def get_state_description(self) -> str:
        """Get human-readable state description"""
        descriptions = {
            self.STATES['ALERT_MODE']: "🚨 Alert Mode - Sending immediate alerts for all threats",
            self.STATES['MONITORING_APPROVED']: "✅ Approved Monitoring - Comprehensive reports only",
            self.STATES['COMPREHENSIVE_REPORTING']: "📊 Reporting Mode - Detailed periodic reports"
        }
        return descriptions.get(self.current_state, "Unknown state")

# Global state manager instance
monitoring_state = MonitoringStateManager()

def main():
    """Test the monitoring state manager"""
    print("🛡️ Monitoring State Manager Test")
    print("=" * 40)
    
    # Show current state
    state_info = monitoring_state.get_state_info()
    print(f"Current State: {state_info['state_description']}")
    
    # Test approval
    print("\nTesting monitoring approval...")
    monitoring_state.approve_monitoring("suspicious_apps")
    
    # Test alert checking
    print("\nTesting alert checking...")
    should_alert = monitoring_state.should_send_alert("test_threat", {"suspicious_apps": [{"risk": "LOW"}]})
    print(f"Should send alert: {should_alert}")
    
    # Show updated state
    state_info = monitoring_state.get_state_info()
    print(f"Updated State: {state_info['state_description']}")
    
    print("\n✅ Monitoring State Manager is working!")

if __name__ == "__main__":
    main()
