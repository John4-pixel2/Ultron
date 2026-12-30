# Token Alert System Guide

## Overview

The Cost Tracking Service now includes an alert system that will inform you when:
1. **Token usage becomes critical** (approaching monthly limit)
2. **Costs exceed threshold** (when using paid models)
3. **Special models are required** (when agents need premium models)

## Setup

### 1. Configure Alerts in Your Application

```python
from src.ai.cost_tracking_service import get_cost_tracking_service

# Get the cost tracking service
cost_tracker = get_cost_tracking_service()

# Define your alert callback function
def alert_callback(message: str, alert_data: dict):
    """Custom callback for alerts"""
    print(f"🚨 ALERT: {message}")
    print(f"Details: {alert_data}")
    
    # You can also send notifications via:
    # - Email
    # - Slack/Telegram
    # - Dashboard
    # - Logging system

# Configure alerts
cost_tracker.configure_alerts(
    token_threshold=0.8,  # Alert at 80% of monthly limit
    cost_threshold=10.0,   # Alert when monthly cost exceeds $10
    alert_callback=alert_callback
)

# Set monthly token limit (default: 6M for Groq free tier)
cost_tracker.set_monthly_token_limit(6000000)  # 6M tokens
```

### 2. Request Special Models

When an agent needs a special model (e.g., Nex-N2-Pro for complex tasks):

```python
# Request special model
request = cost_tracker.request_special_model(
    model="nex-n2-pro",
    reason="ArchitectAgent requires agentic thinking for complex strategic planning",
    priority="high"
)

print(f"Request ID: {request['timestamp']}")
print(f"Status: {request['status']}")
```

### 3. Monitor Current Usage

```python
# Get current month usage
usage = cost_tracker.get_current_month_usage()

print(f"Month: {usage['month']}")
print(f"Tokens Used: {usage['total_tokens']:,}")
print(f"Tokens Remaining: {usage['remaining_tokens']:,}")
print(f"Usage Ratio: {usage['usage_ratio']:.1%}")
print(f"Status: {usage['status']}")  # ok, warning, or critical
```

### 4. Check Alerts and Special Requests

```python
# Get all triggered alerts
alerts = cost_tracker.get_alerts()
for alert in alerts:
    print(f"{alert['type']}: {alert['severity']} at {alert['timestamp']}")

# Get all special model requests
requests = cost_tracker.get_special_model_requests()
for req in requests:
    print(f"{req['model']} - {req['reason']} (priority: {req['priority']})")
```

## Alert Levels

### Token Usage Alerts

| Usage Ratio | Severity | Action |
|-------------|----------|--------|
| <  | 80% | OK | Normal operation |
| 80% - 89% | Warning | Monitor closely, consider optimization |
| 90% - 99% | Critical | Immediate action required, switch to free models |
| ≥ 100% | Critical | Limit exceeded, stop non-essential tasks |

### Cost Alerts

| Cost | Severity | Action |
|------|----------|--------|
| < $10 | OK | Normal operation |
| $10 - $50 | Warning | Review usage, optimize |
| > $50 | Critical | Significant cost, review strategy |

### Special Model Requests

| Priority | When to Use | Example Models |
|----------|-------------|---------------|
| Low | Optional enhancement | GPT-4o for vision tasks |
| Medium | Important but not critical | Nemotron 120B for analysis |
| High | Critical for success | Nex-N2-Pro for architect |

## Integration with Swarm Orchestrator

### Automatic Alert Setup

Add this to your orchestrator initialization:

```python
from src.ai.cost_tracking_service import get_cost_tracking_service

def orchestrator_alert_callback(message: str, alert_data: dict):
    """Alert callback for orchestrator"""
    # Log to orchestrator
    logger.warning(f"🚨 ORCHESTRATOR ALERT: {message}")
    
    # Store in orchestrator state
    orchestrator_state['alerts'].append(alert_data)
    
    # Could trigger automatic actions:
    # - Switch to cheaper models
    # - Pause non-critical tasks
    # - Notify user

# Configure alerts
cost_tracker = get_cost_tracking_service()
cost_tracker.configure_alerts(
    token_threshold=0.8,
    cost_threshold=10.0,
    alert_callback=orchestrator_alert_callback
)
cost_tracker.set_monthly_token_limit(6000000)
```

### Agent-Special Model Integration

Agents can request special models when needed:

```python
class ArchitectAgent:
    def create_strategic_plan(self, mission_complexity: str):
        cost_tracker = get_cost_tracking_service()
        
        if mission_complexity == "critical":
            # Request Nex-N2-Pro for critical missions
            cost_tracker.request_special_model(
                model="nex-n2-pro",
                reason=f"Critical strategic planning: {mission_complexity}",
                priority="high"
            )
            # Use Nex-N2-Pro for this task
            return self._use_special_model("nex-n2-pro", mission_complexity)
        else:
            # Use standard model
            return self._use_standard_model(mission_complexity)
```

## Dashboard Integration

### Real-time Monitoring

```python
# In your dashboard/view
from src.ai.cost_tracking_service import get_cost_tracking_service

cost_tracker = get_cost_tracking_service()
usage = cost_tracker.get_current_month_usage()

# Display in dashboard
print(f"""
📊 Token Usage Dashboard
━━━━━━━━━━━━━━━━━━━━━━━━
Month: {usage['month']}
Status: {usage['status'].upper()}
━━━━━━━━━━━━━━━━━━━━━━━━
Tokens Used: {usage['total_tokens']:,}
Tokens Remaining: {usage['remaining_tokens']:,}
Usage Ratio: {usage['usage_ratio']:.1%}
━━━━━━━━━━━━━━━━━━━━━━━━
Cost: ${usage['total_cost']:.2f}
Requests: {usage['usage_count']}
""")
```

### Alert History

```python
alerts = cost_tracker.get_alerts()
print(f"🚨 Total Alerts: {len(alerts)}")

for alert in alerts[-5:]:  # Last 5 alerts
    print(f"- {alert['type']} ({alert['severity']}): {alert['timestamp']}")
```

## Notification Options

### Telegram Bot Integration

```python
import requests

def telegram_alert_callback(message: str, alert_data: dict):
    """Send alerts via Telegram bot"""
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": f"🚨 Master Sommelier Alert:\n\n{message}\n\n{json.dumps(alert_data, indent=2)}"
    }
    
    requests.post(url, json=payload)

cost_tracker.configure_alerts(alert_callback=telegram_alert_callback)
```

### Email Integration

```python
import smtplib
from email.mime.text import MIMEText

def email_alert_callback(message: str, alert_data: dict):
    """Send alerts via email"""
    msg = MIMEText(f"{message}\n\nDetails:\n{json.dumps(alert_data, indent=2)}")
    msg['Subject'] = 'Master Sommelier Alert'
    msg['From'] = 'alerts@mastersommelier.com'
    msg['To'] = 'user@example.com'
    
    with smtplib.SMTP('smtp.example.com') as server:
        server.send_message(msg)

cost_tracker.configure_alerts(alert_callback=email_alert_callback)
```

## Best Practices

### 1. Set Appropriate Thresholds
- **Development**: Higher thresholds (90%)
- **Production**: Lower thresholds (70-80%)
- **Critical Systems**: Very low thresholds (50%)

### 2. Monitor Regularly
- Check usage daily in development
- Check usage hourly in production
- Review special model requests weekly

### 3. Optimize Based on Alerts
- Switch to free models when approaching limit
- Cache responses to reduce token usage
- Use smaller models for simple tasks

### 4. Document Special Model Usage
- Always provide clear reasons for special model requests
- Track which tasks benefit from special models
- Review special model effectiveness regularly

## Example: Complete Setup

```python
# app/main.py
from src.ai.cost_tracking_service import get_cost_tracking_service
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def master_sommelier_alert(message: str, alert_data: dict):
    """Central alert handler for Master Sommelier"""
    logger.warning(f"🚨 ALERT: {message}")
    
    # Log to file
    with open("alerts.log", "a") as f:
        f.write(f"{alert_data['timestamp']}: {message}\n")
    
    # Could add: Telegram, Email, Slack, etc.

# Initialize cost tracking with alerts
cost_tracker = get_cost_tracking_service()
cost_tracker.configure_alerts(
    token_threshold=0.8,  # 80%
    cost_threshold=10.0,   # $10
    alert_callback=master_sommelier_alert
)
cost_tracker.set_monthly_token_limit(6000000)  # Groq free tier

logger.info("✅ Token alert system configured")
```

## Summary

**You will be informed when:**
1. ✅ Token usage reaches 80% of monthly limit (warning)
2. ✅ Token usage reaches 90% of monthly limit (critical)
3. ✅ Monthly costs exceed $10 (configurable)
4. ✅ Any agent requests a special model (with reason and priority)

**Alerts are delivered via:**
- Logger (automatic)
- Custom callback (configurable)
- Alert history (queryable)
- Dashboard (integratable)

**Special model requests include:**
- Model name
- Reason for request
- Priority level
- Timestamp
- Status tracking
