# 🔔 Slack Notifications Setup Guide

This guide will help you set up Slack notifications for your AI-Ops monitoring system.

## 🚀 Quick Setup (Recommended)

Run the automated setup script:

```bash
python3 setup_slack.py
```

This will guide you through the entire process step by step.

## 📋 Manual Setup

### Step 1: Create Slack Webhook

1. **Go to your Slack workspace** (e.g., `yourcompany.slack.com`)
2. **Navigate to**: Apps → Incoming Webhooks
3. **Click**: "Add to Slack"
4. **Choose a channel** (e.g., #aiops-alerts, #monitoring)
5. **Copy the webhook URL** (looks like: `https://hooks.slack.com/services/T00000000/B00000000/XXXXXXXXXXXXXXXXXXXXXXXX`)

### Step 2: Configure Environment

Create a `.env` file in your project root:

```bash
# AI-Ops Slack Configuration
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/your/webhook/url

# Optional: Set alert preferences
ALERT_ANOMALIES=true
ALERT_FORECASTS=true
ALERT_SYSTEM_STATUS=true
```

### Step 3: Test Integration

```bash
# Test basic Slack connection
python3 python-aiops/alerting.py

# Run full demo with Slack alerts
python3 slack_demo.py
```

## 🎯 Alert Types

### 1. **Anomaly Detection Alerts** 🚨
- **Triggered when**: AI detects unusual log patterns
- **Color**: Pink
- **Includes**: Anomaly features, log content, timestamp

### 2. **Metric Forecasting Alerts** 📊
- **Triggered when**: AI predicts system performance changes
- **Color**: Green
- **Includes**: Current vs forecasted metrics, trend analysis

### 3. **System Status Alerts** 🔧
- **Triggered when**: System components change status
- **Color**: Red (critical), Orange (warning), Green (info)
- **Includes**: Component name, status, details

### 4. **Test Alerts** 🧪
- **Triggered when**: Testing integration
- **Color**: Green
- **Includes**: Test type, status, timestamp

## 🔧 Configuration Options

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SLACK_WEBHOOK_URL` | Your Slack webhook URL | Required |
| `ALERT_ANOMALIES` | Enable anomaly alerts | `true` |
| `ALERT_FORECASTS` | Enable forecast alerts | `true` |
| `ALERT_SYSTEM_STATUS` | Enable system alerts | `true` |

### Alert Severity Levels

| Severity | Color | Usage |
|----------|-------|-------|
| `critical` | Red | System failures, critical errors |
| `warning` | Orange | Performance issues, degraded status |
| `info` | Green | Normal operations, forecasts |
| `anomaly` | Pink | AI-detected anomalies |

## 🚀 Usage Examples

### Send Custom Alert

```python
from alerting import send_slack_alert

send_slack_alert(
    message="Custom alert message",
    severity="warning",
    title="Custom Alert Title",
    fields=[
        {"title": "Field 1", "value": "Value 1", "short": True},
        {"title": "Field 2", "value": "Value 2", "short": True}
    ]
)
```

### Send Anomaly Alert

```python
from alerting import send_anomaly_alert

anomaly_data = {
    'length': 86,
    'spaces': 9,
    'errors': 1,
    'warnings': 0,
    'info': 0,
    'critical': 0,
    'words': 10
}

send_anomaly_alert(
    anomaly_data, 
    "2025-09-14T17:30:12Z ERROR: Authentication failed"
)
```

### Send Forecast Alert

```python
from alerting import send_forecast_alert

forecast_data = {
    'current_avg': 52.8,
    'forecast_avg': 53.2,
    'periods': 12
}

send_forecast_alert(forecast_data, "increasing (+0.8%)")
```

## 🔍 Troubleshooting

### Common Issues

1. **"Slack webhook not configured"**
   - Check your `.env` file has the correct `SLACK_WEBHOOK_URL`
   - Verify the webhook URL is valid

2. **"Failed to send Slack alert"**
   - Check your internet connection
   - Verify the webhook URL is still active
   - Check Slack workspace permissions

3. **"No alerts received"**
   - Check the Slack channel you configured
   - Verify the webhook is properly installed
   - Check for any error messages in the console

### Testing

```bash
# Test basic functionality
python3 python-aiops/alerting.py

# Test with demo data
python3 slack_demo.py

# Test with real AI analysis
python3 python-aiops/demo.py
```

## 📱 Slack Channel Setup

### Recommended Channel Structure

```
#aiops-alerts          # All AI-Ops alerts
├── #aiops-anomalies   # Anomaly detection alerts
├── #aiops-forecasts   # Metric forecasting alerts
└── #aiops-system      # System status alerts
```

### Channel Notifications

- **@channel** for critical alerts
- **@here** for warnings
- **No mention** for info alerts

## 🎉 Success!

Once configured, your AI-Ops system will automatically send intelligent alerts to Slack whenever:

- 🤖 AI detects log anomalies
- 📊 AI predicts metric trends
- 🔧 System components change status
- 🧪 You run test scenarios

Your monitoring system is now fully integrated with Slack! 🚀
