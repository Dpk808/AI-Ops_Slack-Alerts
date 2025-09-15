#!/usr/bin/env python3
"""
Slack Integration Setup Script for AI-Ops Project
This script helps you configure Slack notifications for your AI-Ops monitoring system.
"""

import os
import sys
import requests
from datetime import datetime

def print_banner():
    print("🔔 Slack Integration Setup for AI-Ops")
    print("=" * 50)

def get_slack_webhook():
    """Get Slack webhook URL from user input."""
    print("\n📋 Step 1: Get your Slack Webhook URL")
    print("-" * 40)
    print("1. Go to your Slack workspace (e.g., yourcompany.slack.com)")
    print("2. Navigate to: Apps → Incoming Webhooks")
    print("3. Click: 'Add to Slack'")
    print("4. Choose a channel (e.g., #aiops-alerts, #monitoring)")
    print("5. Copy the webhook URL")
    print("\nThe webhook URL looks like:")
    print("https://hooks.slack.com/services/T00000000/B00000000/XXXXXXXXXXXXXXXXXXXXXXXX")
    
    webhook_url = input("\n🔗 Paste your Slack webhook URL here: ").strip()
    
    if not webhook_url.startswith("https://hooks.slack.com/services/"):
        print("❌ Invalid webhook URL format. Please try again.")
        return None
    
    return webhook_url

def test_slack_connection(webhook_url):
    """Test the Slack webhook connection."""
    print("\n🧪 Step 2: Testing Slack Connection")
    print("-" * 40)
    
    test_payload = {
        "attachments": [{
            "color": "#00FF00",
            "title": "AI-Ops Test Alert",
            "text": "🧪 **Test Alert**\nThis is a test message to verify that Slack notifications are working correctly.",
            "footer": "AI-Ops Monitoring System",
            "ts": int(datetime.now().timestamp()),
            "fields": [
                {"title": "Test Type", "value": "Connection Test", "short": True},
                {"title": "Status", "value": "Success", "short": True},
                {"title": "Timestamp", "value": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "short": True}
            ]
        }]
    }
    
    try:
        response = requests.post(webhook_url, json=test_payload, timeout=10)
        response.raise_for_status()
        print("✅ Slack connection test successful!")
        print("📱 Check your Slack channel for the test message.")
        return True
    except requests.exceptions.RequestException as e:
        print(f"❌ Slack connection test failed: {e}")
        return False

def create_env_file(webhook_url):
    """Create .env file with Slack configuration."""
    print("\n📝 Step 3: Creating Environment Configuration")
    print("-" * 40)
    
    env_content = f"""# AI-Ops Slack Configuration
SLACK_WEBHOOK_URL={webhook_url}

# Optional: Set alert preferences
ALERT_ANOMALIES=true
ALERT_FORECASTS=true
ALERT_SYSTEM_STATUS=true
"""
    
    try:
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✅ Created .env file with Slack configuration")
        return True
    except Exception as e:
        print(f"❌ Failed to create .env file: {e}")
        return False

def update_ai_scripts():
    """Update AI scripts to use environment variables."""
    print("\n🔧 Step 4: Updating AI Scripts")
    print("-" * 40)
    
    # Update log_anomaly.py to include alerting
    log_anomaly_path = "python-aiops/log_anomaly.py"
    
    try:
        with open(log_anomaly_path, 'r') as f:
            content = f.read()
        
        # Add alerting import and integration
        if "from alerting import send_anomaly_alert" not in content:
            # Add import after other imports
            import_line = "from datetime import datetime, timedelta"
            new_import = "from datetime import datetime, timedelta\nfrom alerting import send_anomaly_alert"
            content = content.replace(import_line, new_import)
            
            # Add alerting call after anomaly detection
            if "print(f'🚨 Detected {len(anomalies)} anomalies:')" in content:
                alert_code = """
    # Send Slack alerts for anomalies
    for i, anomaly_idx in enumerate(anomalies):
        anomaly_data = df.iloc[anomaly_idx].to_dict()
        log_content = logs[anomaly_idx]
        send_anomaly_alert(anomaly_data, log_content)
        print(f"📱 Slack alert sent for anomaly #{i+1}")
"""
                content = content.replace("print(f'🚨 Detected {len(anomalies)} anomalies:')", 
                                       "print(f'🚨 Detected {len(anomalies)} anomalies:')\n" + alert_code)
        
        with open(log_anomaly_path, 'w') as f:
            f.write(content)
        
        print("✅ Updated log_anomaly.py with Slack integration")
    except Exception as e:
        print(f"⚠️  Could not update log_anomaly.py: {e}")
    
    # Update metric_forecast.py to include alerting
    metric_forecast_path = "python-aiops/metric_forecast.py"
    
    try:
        with open(metric_forecast_path, 'r') as f:
            content = f.read()
        
        # Add alerting import and integration
        if "from alerting import send_forecast_alert" not in content:
            # Add import after other imports
            import_line = "from datetime import datetime, timedelta"
            new_import = "from datetime import datetime, timedelta\nfrom alerting import send_forecast_alert"
            content = content.replace(import_line, new_import)
            
            # Add alerting call after forecast
            if "print(f'Trend: {trend_analysis}')" in content:
                alert_code = """
    # Send Slack alert for forecast
    forecast_data = {
        'current_avg': current_avg,
        'forecast_avg': forecast_avg,
        'periods': FORECAST_PERIODS
    }
    send_forecast_alert(forecast_data, trend_analysis)
    print("📱 Slack alert sent for metric forecast")
"""
                content = content.replace("print(f'Trend: {trend_analysis}')", 
                                       "print(f'Trend: {trend_analysis}')\n" + alert_code)
        
        with open(metric_forecast_path, 'w') as f:
            f.write(content)
        
        print("✅ Updated metric_forecast.py with Slack integration")
    except Exception as e:
        print(f"⚠️  Could not update metric_forecast.py: {e}")

def create_slack_demo():
    """Create a demo script to test Slack notifications."""
    print("\n🎯 Step 5: Creating Slack Demo Script")
    print("-" * 40)
    
    demo_script = """#!/usr/bin/env python3
'''
Slack Notifications Demo for AI-Ops
This script demonstrates all types of Slack alerts available in the AI-Ops system.
'''

import sys
import os
sys.path.append('python-aiops')

from alerting import (
    send_test_alert,
    send_anomaly_alert,
    send_forecast_alert,
    send_system_alert
)

def main():
    print("🔔 AI-Ops Slack Notifications Demo")
    print("=" * 50)
    
    # Test basic alert
    print("\\n1. Testing basic alert...")
    send_test_alert()
    
    # Test anomaly alert
    print("\\n2. Testing anomaly detection alert...")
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
    print("\\n3. Testing metric forecasting alert...")
    test_forecast = {
        'current_avg': 52.8,
        'forecast_avg': 53.2,
        'periods': 12
    }
    send_forecast_alert(test_forecast, "increasing (+0.8%)")
    
    # Test system alert
    print("\\n4. Testing system status alert...")
    send_system_alert("Prometheus", "degraded", "High memory usage detected")
    
    print("\\n" + "=" * 50)
    print("✅ All Slack alerts sent! Check your Slack channel.")
    print("\\n📱 You should see 4 different types of alerts:")
    print("   • Test Alert (Green)")
    print("   • Anomaly Detection Alert (Pink)")
    print("   • Metric Forecast Alert (Green)")
    print("   • System Status Alert (Orange)")

if __name__ == "__main__":
    main()
"""
    
    try:
        with open('slack_demo.py', 'w') as f:
            f.write(demo_script)
        os.chmod('slack_demo.py', 0o755)
        print("✅ Created slack_demo.py")
        return True
    except Exception as e:
        print(f"❌ Failed to create slack_demo.py: {e}")
        return False

def main():
    print_banner()
    
    # Step 1: Get webhook URL
    webhook_url = get_slack_webhook()
    if not webhook_url:
        print("❌ Setup cancelled. Please run the script again with a valid webhook URL.")
        return
    
    # Step 2: Test connection
    if not test_slack_connection(webhook_url):
        print("❌ Setup failed. Please check your webhook URL and try again.")
        return
    
    # Step 3: Create environment file
    if not create_env_file(webhook_url):
        print("❌ Setup failed. Please check file permissions.")
        return
    
    # Step 4: Update AI scripts
    update_ai_scripts()
    
    # Step 5: Create demo script
    create_slack_demo()
    
    print("\n🎉 Slack Integration Setup Complete!")
    print("=" * 50)
    print("✅ Slack webhook configured")
    print("✅ Environment file created")
    print("✅ AI scripts updated with Slack integration")
    print("✅ Demo script created")
    
    print("\n🚀 Next Steps:")
    print("1. Run: python3 slack_demo.py")
    print("2. Check your Slack channel for test alerts")
    print("3. Run: python3 python-aiops/demo.py")
    print("4. Monitor real-time AI alerts in Slack")
    
    print("\n📚 Available Alert Types:")
    print("• 🚨 Anomaly Detection: Unusual log patterns")
    print("• 📊 Metric Forecasting: System performance predictions")
    print("• 🔧 System Status: Component health changes")
    print("• 🧪 Test Alerts: Integration verification")

if __name__ == "__main__":
    main()
