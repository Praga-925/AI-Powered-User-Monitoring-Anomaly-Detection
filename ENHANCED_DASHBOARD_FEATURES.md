# Enhanced Anomaly Detection Dashboard

## 🚀 New Features Overview

The Flask `/dashboard` route has been significantly enhanced with comprehensive user behavior timeline analysis, interactive visualizations, and advanced filtering capabilities.

## 📊 Enhanced Dashboard Components

### 1. **User Activity Timeline** (New Section)
- **Location**: New "User Timeline" tab in sidebar navigation
- **Features**:
  - Timeline visualization of application usage patterns
  - Risk level highlighting (High/Medium/Low) with color-coded indicators
  - Interactive filtering by time range (1 hour to 1 week)
  - Risk-based filtering (All, High Risk Only, Medium & High Risk)
  - Application usage frequency analysis
  - Unique process ID tracking

### 2. **Enhanced Analytics Section**
- **App Usage Frequency Chart**: Bar chart showing top 15 most used applications with risk-level color coding
- **CPU Spikes Analysis**: Line chart tracking CPU and memory usage over time with spike threshold indicators
- **Process Analysis Scatter Plot**: CPU vs Thread Count correlation with risk assessment
- **Interactive Filters**: Time range and risk level filtering for all charts

### 3. **Advanced API Endpoints**

#### `/api/user-behavior?hours=N`
- Analyzes user behavior patterns from `user_behavior_logs.json`
- Returns application usage statistics with risk assessments
- Supports time-based filtering

#### `/api/app-frequency?hours=N`
- Provides data for app usage frequency visualization
- Returns top 15 applications with usage counts and risk levels
- Used for bar chart generation

#### `/api/cpu-spikes?hours=N`
- Analyzes CPU and memory usage spikes
- Identifies performance anomalies (>80% CPU, >90% memory)
- Returns spike events with top process information

#### `/api/process-analysis`
- Correlates CPU usage with thread count for process analysis
- Performs risk assessment based on resource consumption patterns
- Provides scatter plot data for visualization

#### `/api/export/json`
- Exports complete user behavior logs as JSON file
- Generates timestamped download files
- Complements existing CSV export functionality

## 🎨 User Interface Enhancements

### Visual Improvements
- **Color-coded Risk Indicators**: 
  - 🔴 Red: High Risk applications
  - 🟠 Orange: Medium Risk applications  
  - 🟢 Green: Low Risk applications
- **Timeline Interface**: Clean, card-based timeline with risk badges
- **Enhanced Navigation**: New sidebar tab for User Timeline
- **Responsive Charts**: All visualizations adapt to screen size
- **Interactive Tooltips**: Detailed information on hover

### Filtering System
- **Time Range Filters**: 1 hour, 6 hours, 24 hours, 1 week
- **Risk Level Filters**: All, High Only, Medium & High, specific levels
- **Real-time Updates**: Auto-refresh every 30 seconds
- **Manual Refresh**: Dedicated refresh buttons for each section

## 🔍 Risk Assessment Algorithm

### High Risk Applications
- System tools: `cmd.exe`, `powershell.exe`, `regedit.exe`, `taskmgr.exe`, `netstat.exe`
- Applications with suspicious keywords: hack, crack, keylog, trojan, virus, malware
- Processes with unusual resource consumption patterns

### Medium Risk Applications  
- Applications with excessive usage frequency (>100 instances)
- Processes with high CPU usage (>25%) or thread count (>50)
- Unknown executables with moderate resource usage

### Low Risk Applications
- Standard system processes and applications
- Legitimate software with normal usage patterns
- Applications with low resource consumption

## 📈 Interactive Visualizations

### 1. App Usage Frequency Chart
- **Type**: Horizontal Bar Chart
- **Data**: Top 15 most used applications
- **Color Coding**: Risk level based
- **Interactivity**: Hover tooltips with usage count and risk level

### 2. CPU Spikes Analysis
- **Type**: Multi-line Chart
- **Data**: CPU and Memory usage over time
- **Features**: Spike threshold lines, event markers
- **Alerts**: Visual indicators for performance anomalies

### 3. Process Analysis Scatter Plot
- **Type**: Scatter Plot
- **Axes**: CPU Usage vs Thread Count
- **Grouping**: Separated by risk level
- **Tooltips**: Process name and detailed metrics

## 🔄 Dynamic Updates

### Real-time Monitoring
- **Auto-refresh**: Every 30 seconds for active sections
- **Background Updates**: System health metrics
- **Responsive Loading**: Progressive data loading with spinners
- **Error Handling**: Graceful fallbacks for API failures

### Data Synchronization
- **Live GPS Integration**: Real-time location updates in email alerts
- **Behavior Log Parsing**: Continuous analysis of user activity
- **Threat Detection**: Automatic risk assessment and logging
- **System Metrics**: Background collection and storage

## 📁 Export Capabilities

### CSV Export (Enhanced)
- Complete threat logs with timestamps
- Risk level classifications
- Process details and system snapshots
- Downloadable with timestamped filenames

### JSON Export (New)
- Full user behavior logs export
- Raw data format for external analysis
- Timestamped download files
- Complete application usage history

## 🛠️ Technical Implementation

### Backend Enhancements
- **DashboardData Class**: Extended with user behavior analysis methods
- **Risk Assessment**: Intelligent application risk categorization
- **Data Processing**: Efficient parsing of large log files
- **API Optimization**: Cached data and efficient queries

### Frontend Improvements
- **Chart.js Integration**: Multiple chart types with custom configurations
- **Bootstrap 5**: Modern, responsive UI components
- **JavaScript**: Dynamic content loading and real-time updates
- **CSS Animations**: Smooth transitions and visual feedback

## 🎯 Usage Examples

### Viewing High-Risk Applications
1. Navigate to "User Timeline" tab
2. Set Risk Filter to "High Risk Only"
3. Review timeline for red-highlighted applications
4. Click "Details" for specific application analysis

### Analyzing System Performance
1. Go to "Analytics" section
2. Select desired time range (6 hours recommended)
3. Review CPU Spikes chart for performance issues
4. Check scatter plot for process correlations

### Exporting Data
1. Use "Export CSV" for threat analysis
2. Use "Export JSON" for complete behavior logs
3. Files download with timestamp for organization
4. Import into external tools for advanced analysis

## 🔒 Security Features

### Threat Detection
- **Real-time Monitoring**: Continuous background analysis
- **Pattern Recognition**: Unusual application behavior detection
- **Risk Scoring**: Multi-factor risk assessment algorithm
- **Alert System**: Visual and email notifications

### Data Protection
- **Local Storage**: All data stored locally on system
- **No External APIs**: Privacy-focused implementation
- **Secure Export**: Controlled data access and export
- **Live Location**: GPS-based accurate location tracking

## 📋 Testing & Validation

### Test Data Generation
- **test_enhanced_dashboard.py**: Generates sample threat data
- **High-Risk Scenarios**: Tests risk detection algorithms
- **Performance Testing**: Validates chart rendering with large datasets
- **API Testing**: Comprehensive endpoint validation

### Quality Assurance
- **Error Handling**: Graceful degradation for missing data
- **Performance**: Optimized for large log files
- **Cross-browser**: Compatible with modern browsers
- **Responsive**: Works on desktop and tablet devices

---

## 🚀 Getting Started

1. **Start the Dashboard**:
   ```bash
   python app.py
   ```

2. **Access the Interface**:
   - Open: http://localhost:5000/dashboard

3. **Test with Sample Data**:
   ```bash
   python test_enhanced_dashboard.py
   ```

4. **Explore Features**:
   - Check User Timeline for application analysis
   - Review Analytics for system performance
   - Export data for external analysis
   - Monitor real-time updates

The enhanced dashboard provides comprehensive visibility into system behavior, security threats, and performance patterns with an intuitive, professional interface suitable for both security monitoring and system administration.
