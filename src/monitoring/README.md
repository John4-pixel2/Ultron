# Monitoring System

Real-time monitoring for Feedback API and Dashboard performance.

## Components

### 1. Feedback Monitor (`feedback_monitor.py`)
Monitors the Feedback API health and performance:
- API response time tracking
- Error rate calculation
- Active user monitoring
- Feedback submission tracking
- Alert generation

### 2. Dashboard Monitor (`dashboard_monitor.py`)
Monitors Streamlit dashboard health:
- Dashboard availability checks
- Response time measurement
- System resource monitoring (CPU, memory)
- Health status assessment

### 3. Monitoring Dashboard (`monitoring_dashboard.py`)
Streamlit dashboard for visualizing monitoring data:
- Real-time system health overview
- Performance analytics charts
- Alert management interface
- Historical data visualization

## Usage

### Start Feedback Monitoring
```bash
# Collect current status
python3 src/monitoring/feedback_monitor.py status

# Start continuous monitoring
python3 src/monitoring/feedback_monitor.py
```

### Check Dashboard Health
```bash
# Single health check
python3 src/monitoring/dashboard_monitor.py check

# Start continuous monitoring
python3 src/monitoring/dashboard_monitor.py
```

### Run Monitoring Dashboard
```bash
streamlit run src/monitoring/monitoring_dashboard.py
```

## Features

### Real-time Metrics
- API response time monitoring
- Error rate tracking
- Active user counting
- System resource usage
- Dashboard availability

### Alert System
- Configurable thresholds
- Multiple severity levels
- Alert history tracking
- Alert acknowledgment

### Performance Analytics
- Historical trend analysis
- Performance charts
- Health status visualization
- System health scoring

## Configuration

### Monitoring Thresholds
```python
thresholds = {
    'api_response_time': 2.0,  # seconds
    'error_rate': 0.05,  # 5%
    'max_error_rate': 0.15,  # 15% critical
    'min_active_users': 1,
    'feedback_stale_hours': 24
}
```

### Dashboard URLs
Monitors multiple Streamlit dashboard ports:
- http://localhost:8501 (default)
- http://localhost:8502
- http://localhost:8503
- http://localhost:8504 (Modern Master Sommelier)

## Data Storage

### Metrics History
- Location: `.mission_data/monitoring_metrics.json`
- Retention: Last 1000 entries
- Format: JSON with timestamps

### Alert Storage
- Location: `.mission_data/monitoring_alerts.json`
- Active alerts only
- Resolution tracking

### Logging
- Location: `.mission_data/feedback_monitor.log`
- Level: INFO
- Rotation: Manual

## Integration

### With Feedback API
- Monitors feedback submission rates
- Tracks error patterns in user feedback
- Analyzes user activity patterns

### With Streamlit Dashboards
- Health checks for all dashboard ports
- Performance monitoring
- Resource usage tracking

## Troubleshooting

### Common Issues
1. **No Data Available**
   - Check if feedback data file exists
   - Verify dashboard URLs are accessible
   - Ensure monitoring permissions

2. **High Response Times**
   - Check system resources
   - Verify dashboard performance
   - Check network connectivity

3. **Alert Flood**
   - Adjust threshold values
   - Check for system issues
   - Review alert patterns

## Development

### Adding New Metrics
1. Extend `MonitoringMetrics` dataclass
2. Implement collection method in monitor
3. Add visualization to dashboard
4. Update alert thresholds

### Custom Alerts
1. Define alert conditions
2. Implement alert generation
3. Add alert handling UI
4. Test alert resolution

## Dependencies

- `psutil` - System resource monitoring
- `requests` - HTTP health checks
- `streamlit` - Dashboard UI
- `plotly` - Chart visualization
- `pandas` - Data processing
