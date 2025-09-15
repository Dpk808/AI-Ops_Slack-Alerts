import requests
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
import time
import json
from datetime import datetime, timedelta
from alerting import send_anomaly_alert

# Configuration
LOKI_URL = "http://localhost:3100/loki/api/v1/query_range"
LOKI_QUERY = '{app="nginx-test"}'  # Nginx pod label
CONTAMINATION = 0.1  # Expected proportion of anomalies
RANDOM_STATE = 42

def fetch_logs():
    """Fetch logs from Loki with improved error handling and time range."""
    # Set time range to last 1 hour
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(hours=1)
    
    params = {
        "query": LOKI_QUERY,
        "limit": 1000,
        "start": str(int(start_time.timestamp() * 1e9)),  # nanoseconds
        "end": str(int(end_time.timestamp() * 1e9))  # nanoseconds
    }
    
    print(f"Fetching logs from Loki...")
    print(f"Query: {LOKI_QUERY}")
    print(f"Time range: {start_time} to {end_time}")
    
    try:
        r = requests.get(LOKI_URL, params=params, timeout=30)
        r.raise_for_status()
        print(f"Loki response status: {r.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"Error fetching logs from Loki: {e}")
        print(f"URL: {LOKI_URL}")
        print(f"Params: {params}")
        return []

    try:
        data = r.json()
        results = data.get('data', {}).get('result', [])
        print(f"Found {len(results)} log streams")
    except json.JSONDecodeError as e:
        print(f"Error parsing Loki response: {e}")
        print(f"Response: {r.text[:500]}...")
        return []

    logs = []
    for res in results:
        values = res.get('values', [])
        print(f"Stream {res.get('stream', {})} has {len(values)} entries")
        for line in values:
            # line is a list: [timestamp, log_line]
            logs.append(line[1])
    
    print(f"Total log entries collected: {len(logs)}")
    return logs

def detect_anomalies(logs):
    """Detect anomalous log entries using IsolationForest."""
    if not logs:
        print("No logs fetched. Please check Loki query or endpoint.")
        return

    print(f"\nAnalyzing {len(logs)} log entries for anomalies...")
    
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
            log_str.count('DEBUG'),  # Debug count
            len(log_str.split()) if log_str else 0,  # Actual word count
        ])
    
    df = pd.DataFrame(features, columns=[
        'length', 'spaces', 'errors', 'warnings', 'info', 'debug', 'words'
    ])
    
    print(f"Feature matrix shape: {df.shape}")
    print(f"Feature statistics:")
    print(df.describe())

    if df.empty or len(df) < 2:
        print("Not enough data for anomaly detection (need at least 2 samples).")
        return

    # Fit IsolationForest
    print(f"\nTraining IsolationForest with contamination={CONTAMINATION}")
    model = IsolationForest(
        contamination=CONTAMINATION, 
        random_state=RANDOM_STATE,
        n_estimators=100
    )
    
    try:
        df['anomaly'] = model.fit_predict(df)
        df['log_content'] = logs
    except Exception as e:
        print(f"Error during anomaly detection: {e}")
        return

    # Analyze results
    anomalies = df[df['anomaly'] == -1]
    normal = df[df['anomaly'] == 1]
    
    print(f"\nAnomaly Detection Results:")
    print(f"Total samples: {len(df)}")
    print(f"Normal samples: {len(normal)}")
    print(f"Anomalous samples: {len(anomalies)}")
    print(f"Anomaly rate: {len(anomalies)/len(df)*100:.2f}%")
    
    if len(anomalies) > 0:
        print(f"\nDetected {len(anomalies)} anomalies:")
        print("=" * 80)
        for idx, row in anomalies.iterrows():
            print(f"Anomaly #{idx}:")
            print(f"  Features: {row[['length', 'spaces', 'errors', 'warnings', 'info', 'debug', 'words']].to_dict()}")
            print(f"  Content: {row['log_content'][:200]}{'...' if len(row['log_content']) > 200 else ''}")
            print("-" * 80)
    else:
        print("No anomalies detected in the current log set.")

def main():
    """Main function to run log anomaly detection."""
    print("AI-Ops Log Anomaly Detection")
    print("=" * 50)
    
    # Wait a bit for logs to accumulate
    print("Waiting for logs to accumulate...")
    time.sleep(10)
    
    logs = fetch_logs()
    if logs:
        detect_anomalies(logs)
    else:
        print("No logs available. Make sure:")
        print("1. Loki is running and accessible")
        print("2. Nginx pods are generating logs")
        print("3. Promtail is collecting logs")

if __name__ == "__main__":
    main()
