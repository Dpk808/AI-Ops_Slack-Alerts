#!/usr/bin/env python3
"""
Test script to verify the AI-Ops system is working
"""

import requests
import json
import time
from datetime import datetime, timedelta

def test_prometheus():
    """Test Prometheus connectivity and available metrics"""
    print("Testing Prometheus...")
    try:
        # Test basic connectivity
        response = requests.get("http://localhost:9090/api/v1/query?query=up", timeout=10)
        response.raise_for_status()
        data = response.json()
        
        print(f"✅ Prometheus is accessible")
        print(f"   Available targets: {len(data['data']['result'])}")
        
        # Show working targets
        working_targets = [r for r in data['data']['result'] if r['value'][1] == '1']
        print(f"   Working targets: {len(working_targets)}")
        for target in working_targets:
            job = target['metric'].get('job', 'unknown')
            instance = target['metric'].get('instance', 'unknown')
            print(f"   - {job}: {instance}")
        
        return True
    except Exception as e:
        print(f"❌ Prometheus test failed: {e}")
        return False

def test_loki():
    """Test Loki connectivity and log collection"""
    print("\nTesting Loki...")
    try:
        # Test basic connectivity
        response = requests.get("http://localhost:3100/loki/api/v1/labels", timeout=10)
        response.raise_for_status()
        data = response.json()
        
        print(f"✅ Loki is accessible")
        print(f"   Available labels: {len(data['data'])}")
        print(f"   Labels: {', '.join(data['data'][:10])}{'...' if len(data['data']) > 10 else ''}")
        
        # Test log query
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=1)
        
        params = {
            "query": "{job=\"default/promtail\"}",
            "limit": 10,
            "start": str(int(start_time.timestamp() * 1e9)),
            "end": str(int(end_time.timestamp() * 1e9))
        }
        
        response = requests.get("http://localhost:3100/loki/api/v1/query_range", params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        log_streams = data.get('data', {}).get('result', [])
        print(f"   Log streams found: {len(log_streams)}")
        
        if log_streams:
            total_logs = sum(len(stream.get('values', [])) for stream in log_streams)
            print(f"   Total log entries: {total_logs}")
            
            # Show sample logs
            for i, stream in enumerate(log_streams[:2]):
                values = stream.get('values', [])
                if values:
                    print(f"   Sample log from stream {i+1}: {values[0][1][:100]}...")
        
        return True
    except Exception as e:
        print(f"❌ Loki test failed: {e}")
        return False

def test_grafana():
    """Test Grafana connectivity"""
    print("\nTesting Grafana...")
    try:
        response = requests.get("http://localhost:3000/api/health", timeout=10)
        response.raise_for_status()
        data = response.json()
        
        print(f"✅ Grafana is accessible")
        print(f"   Status: {data.get('database', 'unknown')}")
        return True
    except Exception as e:
        print(f"❌ Grafana test failed: {e}")
        return False

def generate_test_data():
    """Generate some test data for demonstration"""
    print("\nGenerating test data...")
    
    # Generate some HTTP traffic to create logs
    try:
        for i in range(5):
            response = requests.get("http://localhost:8080", timeout=5)
            print(f"   Generated request {i+1}: {response.status_code}")
            time.sleep(1)
    except Exception as e:
        print(f"   Could not generate HTTP traffic: {e}")
    
    # Wait for logs to be collected
    print("   Waiting for logs to be collected...")
    time.sleep(5)

def main():
    """Main test function"""
    print("AI-Ops System Test")
    print("=" * 50)
    
    # Test all components
    prometheus_ok = test_prometheus()
    loki_ok = test_loki()
    grafana_ok = test_grafana()
    
    # Generate test data
    generate_test_data()
    
    # Re-test Loki after generating data
    if loki_ok:
        print("\nRe-testing Loki after generating data...")
        test_loki()
    
    # Summary
    print("\n" + "=" * 50)
    print("System Status Summary:")
    print(f"Prometheus: {'✅ Working' if prometheus_ok else '❌ Failed'}")
    print(f"Loki:       {'✅ Working' if loki_ok else '❌ Failed'}")
    print(f"Grafana:    {'✅ Working' if grafana_ok else '❌ Failed'}")
    
    if all([prometheus_ok, loki_ok, grafana_ok]):
        print("\n🎉 All systems are operational!")
        print("\nNext steps:")
        print("1. Access Grafana at http://localhost:3000 (admin/admin)")
        print("2. Run: python3 log_anomaly.py")
        print("3. Run: python3 metric_forecast.py")
    else:
        print("\n⚠️  Some systems need attention")

if __name__ == "__main__":
    main()
