#!/usr/bin/env python3
"""
Check logs in Loki and demonstrate log analysis
"""

import requests
import json
from datetime import datetime, timedelta

def check_loki_logs():
    """Check what logs are available in Loki"""
    print("Checking Loki for available logs...")
    
    # First, let's check what labels are available
    try:
        response = requests.get("http://localhost:3100/loki/api/v1/labels", timeout=10)
        response.raise_for_status()
        data = response.json()
        print(f"✅ Available labels: {', '.join(data['data'])}")
    except Exception as e:
        print(f"❌ Error getting labels: {e}")
        return
    
    # Try different queries to find logs
    queries = [
        "{job=\"default/promtail\"}",
        "{container=\"nginx\"}",
        "{app=\"nginx-test\"}",
        "{}"  # All logs
    ]
    
    for query in queries:
        print(f"\nTrying query: {query}")
        try:
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(hours=2)
            
            params = {
                "query": query,
                "limit": 10,
                "start": str(int(start_time.timestamp() * 1e9)),
                "end": str(int(end_time.timestamp() * 1e9))
            }
            
            response = requests.get("http://localhost:3100/loki/api/v1/query_range", params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            results = data.get('data', {}).get('result', [])
            print(f"  Found {len(results)} log streams")
            
            if results:
                total_logs = sum(len(stream.get('values', [])) for stream in results)
                print(f"  Total log entries: {total_logs}")
                
                # Show sample logs
                for i, stream in enumerate(results[:2]):
                    values = stream.get('values', [])
                    if values:
                        print(f"  Sample from stream {i+1}: {values[0][1][:100]}...")
                break
                
        except Exception as e:
            print(f"  Error with query: {e}")

def demonstrate_grafana_access():
    """Show how to access Grafana dashboards"""
    print("\n" + "="*60)
    print("GRAFANA DASHBOARD ACCESS")
    print("="*60)
    
    print("🌐 Access Grafana at: http://localhost:3000")
    print("👤 Username: admin")
    print("🔑 Password: admin")
    
    print("\n📊 Available Dashboards:")
    print("1. AIOps Dashboard - Pre-configured monitoring")
    print("2. Kubernetes Cluster Monitoring - Cluster metrics")
    print("3. Loki Logs - Log analysis and querying")
    
    print("\n🔍 How to Query Logs in Grafana:")
    print("1. Go to 'Explore' in the left menu")
    print("2. Select 'Loki' as data source")
    print("3. Try these queries:")
    print("   - {job=\"default/promtail\"} - All collected logs")
    print("   - {container=\"nginx\"} - Nginx logs only")
    print("   - {app=\"nginx-test\"} - Application logs")
    print("   - {level=\"error\"} - Error logs only")
    
    print("\n📈 How to View Metrics:")
    print("1. Go to 'Dashboards' in the left menu")
    print("2. Select 'AIOps Dashboard'")
    print("3. View real-time metrics and logs")
    print("4. Use 'Explore' to create custom queries")

def generate_more_logs():
    """Generate more diverse logs for analysis"""
    print("\n" + "="*60)
    print("GENERATING TEST LOGS")
    print("="*60)
    
    import subprocess
    import time
    
    print("Generating various types of logs...")
    
    # Generate normal traffic
    for i in range(10):
        subprocess.run(["curl", "-s", "http://localhost:8080"], capture_output=True)
        print(f"  Generated normal request {i+1}")
        time.sleep(0.5)
    
    # Generate some error-like requests
    for i in range(5):
        subprocess.run(["curl", "-s", "http://localhost:8080/nonexistent"], capture_output=True)
        print(f"  Generated 404 request {i+1}")
        time.sleep(0.5)
    
    print("✅ Test logs generated!")

def main():
    """Main function"""
    print("🔍 AI-Ops Log and Dashboard Check")
    print("="*60)
    
    # Check logs
    check_loki_logs()
    
    # Show Grafana access
    demonstrate_grafana_access()
    
    # Generate test logs
    generate_more_logs()
    
    print("\n" + "="*60)
    print("🎯 NEXT STEPS:")
    print("="*60)
    print("1. Open Grafana: http://localhost:3000 (admin/admin)")
    print("2. Go to 'Explore' → Select 'Loki' → Query logs")
    print("3. Go to 'Dashboards' → View pre-configured dashboards")
    print("4. Run: python3 demo.py (for AI analysis demo)")
    print("5. Run: python3 metric_forecast.py (for forecasting)")

if __name__ == "__main__":
    main()
