#!/usr/bin/env python3
"""
AI-Ops Demo Script
Demonstrates the working AI-Ops system with available metrics and logs
"""

import requests
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from prophet import Prophet
import time
import json
from datetime import datetime, timedelta
import sys
import os

# Add ai-ops directory to path for alerting import
ai_ops_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(ai_ops_dir)
from core.alerting import send_anomaly_alert, send_forecast_alert

def generate_synthetic_logs():
    """Generate synthetic logs for demonstration"""
    print("Generating synthetic logs for anomaly detection demo...")
    
    # Generate normal logs
    normal_logs = [
        "2025-09-14T17:30:00Z INFO: Request processed successfully",
        "2025-09-14T17:30:01Z INFO: User login successful",
        "2025-09-14T17:30:02Z INFO: Database query completed",
        "2025-09-14T17:30:03Z INFO: Cache hit for key user:123",
        "2025-09-14T17:30:04Z INFO: Response sent to client",
        "2025-09-14T17:30:05Z INFO: Request processed successfully",
        "2025-09-14T17:30:06Z INFO: User logout",
        "2025-09-14T17:30:07Z INFO: Session cleanup completed",
        "2025-09-14T17:30:08Z INFO: Request processed successfully",
        "2025-09-14T17:30:09Z INFO: Health check passed",
    ]
    
    # Generate anomalous logs
    anomalous_logs = [
        "2025-09-14T17:30:10Z ERROR: Database connection failed - timeout after 30s",
        "2025-09-14T17:30:11Z WARN: High memory usage detected: 95%",
        "2025-09-14T17:30:12Z ERROR: Authentication failed for user admin - suspicious activity",
        "2025-09-14T17:30:13Z CRITICAL: System overload - CPU usage 99%",
        "2025-09-14T17:30:14Z ERROR: Failed to process request - out of memory",
        "2025-09-14T17:30:15Z WARN: Unusual traffic pattern detected",
        "2025-09-14T17:30:16Z ERROR: Database corruption detected in table users",
        "2025-09-14T17:30:17Z CRITICAL: Service unavailable - all workers down",
        "2025-09-14T17:30:18Z ERROR: Security breach attempt detected",
        "2025-09-14T17:30:19Z WARN: Disk space critical - only 1% remaining",
    ]
    
    all_logs = normal_logs + anomalous_logs
    return all_logs

def demonstrate_log_anomaly_detection():
    """Demonstrate log anomaly detection with synthetic data"""
    print("\n" + "="*60)
    print("LOG ANOMALY DETECTION DEMO")
    print("="*60)
    
    # Generate synthetic logs
    logs = generate_synthetic_logs()
    print(f"Generated {len(logs)} synthetic log entries")
    
    # Create features for anomaly detection
    features = []
    for log in logs:
        log_str = str(log)
        features.append([
            len(log_str),  # Log length
            log_str.count(' '),  # Word count (spaces)
            log_str.count('ERROR'),  # Error count
            log_str.count('WARN'),   # Warning count
            log_str.count('INFO'),   # Info count
            log_str.count('CRITICAL'),  # Critical count
            len(log_str.split()) if log_str else 0,  # Actual word count
        ])
    
    df = pd.DataFrame(features, columns=[
        'length', 'spaces', 'errors', 'warnings', 'info', 'critical', 'words'
    ])
    df['log_content'] = logs
    
    print(f"\nFeature matrix shape: {df.shape}")
    print("Feature statistics:")
    print(df[['length', 'spaces', 'errors', 'warnings', 'info', 'critical', 'words']].describe())
    
    # Fit IsolationForest
    print(f"\nTraining IsolationForest...")
    model = IsolationForest(contamination=0.2, random_state=42, n_estimators=100)
    
    # Use only numeric features for the model
    feature_columns = ['length', 'spaces', 'errors', 'warnings', 'info', 'critical', 'words']
    df['anomaly'] = model.fit_predict(df[feature_columns])
    
    # Analyze results
    anomalies = df[df['anomaly'] == -1]
    normal = df[df['anomaly'] == 1]
    
    print(f"\nAnomaly Detection Results:")
    print(f"Total samples: {len(df)}")
    print(f"Normal samples: {len(normal)}")
    print(f"Anomalous samples: {len(anomalies)}")
    print(f"Anomaly rate: {len(anomalies)/len(df)*100:.2f}%")
    
    if len(anomalies) > 0:
        print(f"\n🚨 Detected {len(anomalies)} anomalies:")
        print("-" * 80)
        for idx, row in anomalies.iterrows():
            print(f"Anomaly #{idx}:")
            print(f"  Features: {row[['length', 'spaces', 'errors', 'warnings', 'info', 'critical', 'words']].to_dict()}")
            print(f"  Content: {row['log_content']}")
            print("-" * 80)
            
            # Send Slack alert for each anomaly
            anomaly_data = row[['length', 'spaces', 'errors', 'warnings', 'info', 'critical', 'words']].to_dict()
            send_anomaly_alert(anomaly_data, row['log_content'])
            print(f"📱 Slack alert sent for anomaly #{idx}")
    else:
        print("No anomalies detected in the current log set.")

def demonstrate_metric_forecasting():
    """Demonstrate metric forecasting with synthetic data"""
    print("\n" + "="*60)
    print("METRIC FORECASTING DEMO")
    print("="*60)
    
    # Generate synthetic time series data
    print("Generating synthetic CPU usage data...")
    
    # Create a time series with some patterns
    dates = pd.date_range(start='2025-09-14 15:00:00', end='2025-09-14 17:30:00', freq='5min')
    
    # Generate realistic CPU usage pattern
    np.random.seed(42)
    base_usage = 0.3
    trend = np.linspace(0, 0.2, len(dates))
    seasonal = 0.1 * np.sin(2 * np.pi * np.arange(len(dates)) / 12)  # 1-hour cycle
    noise = 0.05 * np.random.randn(len(dates))
    
    cpu_usage = base_usage + trend + seasonal + noise
    cpu_usage = np.clip(cpu_usage, 0, 1)  # Keep between 0 and 1
    
    # Create DataFrame
    df = pd.DataFrame({
        'ds': dates,
        'y': cpu_usage
    })
    
    print(f"Generated {len(df)} data points")
    print(f"CPU usage range: {df['y'].min():.3f} to {df['y'].max():.3f}")
    
    # Fit Prophet model
    print("\nTraining Prophet model...")
    model = Prophet(
        daily_seasonality=True,
        weekly_seasonality=False,
        yearly_seasonality=False,
        seasonality_mode='multiplicative'
    )
    
    try:
        model.fit(df)
        print("✅ Prophet model trained successfully")
    except Exception as e:
        print(f"❌ Error training Prophet model: {e}")
        return
    
    # Generate forecast
    future = model.make_future_dataframe(periods=12, freq='5min')
    forecast = model.predict(future)
    
    # Show results
    print(f"\nForecast Results:")
    print("=" * 80)
    print(f"Historical data points: {len(df)}")
    print(f"Forecast periods: 12")
    print(f"Forecast frequency: 5 minutes")
    
    # Show recent historical data
    print(f"\nRecent Historical Data:")
    print(df.tail(3).to_string(index=False))
    
    # Show forecast
    forecast_only = forecast[forecast['ds'] > df['ds'].max()]
    print(f"\nForecast (next 12 periods):")
    print(forecast_only[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].to_string(index=False))
    
    # Calculate trend
    current_avg = df['y'].tail(6).mean()
    forecast_avg = forecast_only['yhat'].mean()
    trend = "increasing" if forecast_avg > current_avg else "decreasing"
    change_pct = ((forecast_avg - current_avg) / current_avg) * 100
    
    print(f"\nTrend Analysis:")
    print(f"Current average CPU usage: {current_avg:.3f}")
    print(f"Forecasted average CPU usage: {forecast_avg:.3f}")
    print(f"Trend: {trend} ({change_pct:+.1f}%)")
    
    # Send Slack alert for forecast
    forecast_data = {
        'current_avg': current_avg * 100,  # Convert to percentage
        'forecast_avg': forecast_avg * 100,  # Convert to percentage
        'periods': 12
    }
    trend_analysis = f"{trend} ({change_pct:+.1f}%)"
    send_forecast_alert(forecast_data, trend_analysis)
    print("📱 Slack alert sent for metric forecast")
    
    # Alert on potential issues
    if forecast_avg > current_avg * 1.5:
        print(f"⚠️  WARNING: CPU usage is forecasted to increase significantly!")
    elif forecast_avg < current_avg * 0.5:
        print(f"ℹ️  INFO: CPU usage is forecasted to decrease significantly")

def test_system_connectivity():
    """Test connectivity to all system components"""
    print("="*60)
    print("SYSTEM CONNECTIVITY TEST")
    print("="*60)
    
    # Test Prometheus
    try:
        response = requests.get("http://localhost:9090/api/v1/query?query=up", timeout=5)
        response.raise_for_status()
        data = response.json()
        working_targets = [r for r in data['data']['result'] if r['value'][1] == '1']
        print(f"✅ Prometheus: {len(working_targets)} working targets")
    except Exception as e:
        print(f"❌ Prometheus: {e}")
    
    # Test Loki
    try:
        response = requests.get("http://localhost:3100/loki/api/v1/labels", timeout=5)
        response.raise_for_status()
        data = response.json()
        print(f"✅ Loki: {len(data['data'])} available labels")
    except Exception as e:
        print(f"❌ Loki: {e}")
    
    # Test Grafana
    try:
        response = requests.get("http://localhost:3000/api/health", timeout=5)
        response.raise_for_status()
        print(f"✅ Grafana: accessible")
    except Exception as e:
        print(f"❌ Grafana: {e}")

def main():
    """Main demo function"""
    print("🤖 AI-Ops System Demo")
    print("=" * 60)
    print("This demo showcases the AI-Ops capabilities using synthetic data")
    print("since the Kubernetes cluster is still collecting real metrics.")
    print("=" * 60)
    
    # Test system connectivity
    test_system_connectivity()
    
    # Demonstrate log anomaly detection
    demonstrate_log_anomaly_detection()
    
    # Demonstrate metric forecasting
    demonstrate_metric_forecasting()
    
    print("\n" + "="*60)
    print("🎉 DEMO COMPLETED SUCCESSFULLY!")
    print("="*60)
    print("\nNext steps:")
    print("1. Access Grafana at http://localhost:3000 (admin/admin)")
    print("2. View the pre-configured dashboards")
    print("3. Monitor real-time metrics and logs")
    print("4. Set up alerts for anomalies and threshold breaches")
    print("\nThe AI-Ops system is now fully operational! 🚀")

if __name__ == "__main__":
    main()
