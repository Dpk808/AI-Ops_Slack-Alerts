#!/usr/bin/env python3
'''
Slack Notifications Demo for AI-Ops
This script demonstrates all types of Slack alerts available in the AI-Ops system.
'''

import sys
import os

# Add ai-ops/core to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../ai-ops/core")))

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
    print("\n1. Testing basic alert...")
    send_test_alert()
    
    # Test anomaly alert
    print("\n2. Testing anomaly detection alert...")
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
    print("\n3. Testing metric forecasting alert...")
    test_forecast = {
        'current_avg': 52.8,
        'forecast_avg': 53.2,
        'periods': 12
    }
    send_forecast_alert(test_forecast, "increasing (+0.8%)")
    
    # Test system alert
    print("\n4. Testing system status alert...")
    send_system_alert("Prometheus", "degraded", "High memory usage detected")
    
    print("\n" + "=" * 50)
    print("✅ All Slack alerts sent! Check your Slack channel.")
    print("\n📱 You should see 4 different types of alerts:")
    print("   • Test Alert (Green)")
    print("   • Anomaly Detection Alert (Pink)")
    print("   • Metric Forecast Alert (Green)")
    print("   • System Status Alert (Orange)")

if __name__ == "__main__":
    main()
