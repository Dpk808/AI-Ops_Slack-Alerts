import requests
import json
from datetime import datetime
import os

# Load environment variables from .env file(s)
def load_env():
    """Load environment variables from common .env locations.

    Search order:
    1) Current working directory: .env
    2) Repository root: .env
    3) Repository root: config/environments/.env
    """
    try:
        script_dir = os.path.dirname(__file__)
        ai_ops_dir = os.path.abspath(os.path.join(script_dir, ".."))
        repo_root = os.path.abspath(os.path.join(ai_ops_dir, ".."))

        candidate_paths = [
            os.path.join(os.getcwd(), '.env'),
            os.path.join(repo_root, '.env'),
            os.path.join(repo_root, 'config', 'environments', '.env')
        ]

        for env_path in candidate_paths:
            try:
                with open(env_path, 'r') as f:
                    for line in f:
                        if line.strip() and not line.lstrip().startswith('#'):
                            key, value = line.strip().split('=', 1)
                            os.environ[key] = value
                # Stop at the first .env we successfully load
                break
            except FileNotFoundError:
                continue
    except Exception:
        # Fail silently if anything unexpected occurs; downstream code will print guidance
        pass

# Load environment variables
load_env()

# Configuration - Set your Slack webhook URL here
SLACK_WEBHOOK = os.getenv('SLACK_WEBHOOK_URL', "https://hooks.slack.com/services/your/webhook/url")

# Alert severity levels
SEVERITY_COLORS = {
    'critical': '#FF0000',  # Red
    'warning': '#FFA500',   # Orange
    'info': '#00FF00',      # Green
    'anomaly': '#FF69B4'    # Pink
}

def send_slack_alert(message, severity='info', title=None, fields=None):
    """
    Send a formatted alert to Slack.
    
    Args:
        message (str): Main alert message
        severity (str): Alert severity (critical, warning, info, anomaly)
        title (str): Optional alert title
        fields (list): Optional list of field dictionaries with 'title' and 'value' keys
    """
    if SLACK_WEBHOOK == "https://hooks.slack.com/services/your/webhook/url":
        print("⚠️  Slack webhook not configured. Set SLACK_WEBHOOK_URL environment variable.")
        print(f"Would send alert: {message}")
        return False
    
    color = SEVERITY_COLORS.get(severity, '#00FF00')
    
    # Create Slack attachment
    attachment = {
        "color": color,
        "title": title or f"AI-Ops Alert - {severity.upper()}",
        "text": message,
        "footer": "AI-Ops Monitoring System",
        "ts": int(datetime.now().timestamp())
    }
    
    # Add fields if provided
    if fields:
        attachment["fields"] = fields
    
    payload = {
        "attachments": [attachment]
    }
    
    try:
        response = requests.post(SLACK_WEBHOOK, json=payload, timeout=10)
        response.raise_for_status()
        print(f"✅ Slack alert sent successfully: {message}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to send Slack alert: {e}")
        return False

def send_anomaly_alert(anomaly_data, log_content):
    """Send alert for detected log anomalies."""
    fields = [
        {"title": "Anomaly Features", "value": str(anomaly_data), "short": False},
        {"title": "Log Content", "value": log_content, "short": False},
        {"title": "Timestamp", "value": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "short": True}
    ]
    
    message = f"🚨 **Log Anomaly Detected!**\nThe AI system has identified unusual log patterns that may indicate a problem."
    
    return send_slack_alert(
        message=message,
        severity='anomaly',
        title="AI Anomaly Detection Alert",
        fields=fields
    )

def send_forecast_alert(forecast_data, trend_analysis):
    """Send alert for metric forecasting results."""
    fields = [
        {"title": "Current Average", "value": f"{forecast_data.get('current_avg', 'N/A'):.2f}%", "short": True},
        {"title": "Forecasted Average", "value": f"{forecast_data.get('forecast_avg', 'N/A'):.2f}%", "short": True},
        {"title": "Trend", "value": trend_analysis, "short": True},
        {"title": "Forecast Periods", "value": str(forecast_data.get('periods', 'N/A')), "short": True}
    ]
    
    message = f"📊 **Metric Forecast Alert**\nThe AI system has analyzed system metrics and provided predictions for the next period."
    
    return send_slack_alert(
        message=message,
        severity='info',
        title="AI Metric Forecasting Alert",
        fields=fields
    )

def send_system_alert(component, status, details=None):
    """Send alert for system component status changes."""
    severity = 'critical' if status == 'down' else 'warning' if status == 'degraded' else 'info'
    
    fields = [
        {"title": "Component", "value": component, "short": True},
        {"title": "Status", "value": status.upper(), "short": True},
        {"title": "Timestamp", "value": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "short": True}
    ]
    
    if details:
        fields.append({"title": "Details", "value": details, "short": False})
    
    message = f"🔧 **System Alert**\nComponent '{component}' status changed to {status.upper()}"
    
    return send_slack_alert(
        message=message,
        severity=severity,
        title="System Component Alert",
        fields=fields
    )

def send_test_alert():
    """Send a test alert to verify Slack integration."""
    fields = [
        {"title": "Test Type", "value": "Integration Test", "short": True},
        {"title": "Status", "value": "Success", "short": True},
        {"title": "Timestamp", "value": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "short": True}
    ]
    
    message = "🧪 **Test Alert**\nThis is a test message to verify that Slack notifications are working correctly."
    
    return send_slack_alert(
        message=message,
        severity='info',
        title="AI-Ops Test Alert",
        fields=fields
    )

if __name__ == "__main__":
    print("🔔 Testing Slack Alert System...")
    print("=" * 50)
    
    # Test basic alert
    send_test_alert()
    
    # Test anomaly alert
    test_anomaly = {
        'length': 86,
        'spaces': 9,
        'errors': 1,
        'warnings': 0,
        'info': 0,
        'critical': 0,
        'words': 10
    }
    send_anomaly_alert(test_anomaly, "2025-09-14T17:30:12Z ERROR: Authentication failed for user admin")
    
    # Test forecast alert
    test_forecast = {
        'current_avg': 52.8,
        'forecast_avg': 53.2,
        'periods': 12
    }
    send_forecast_alert(test_forecast, "increasing (+0.8%)")
    
    print("=" * 50)
    print("✅ Test alerts sent! Check your Slack channel.")
