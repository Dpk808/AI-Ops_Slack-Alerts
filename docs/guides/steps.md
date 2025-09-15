# AI-Ops Project Demo Guide

## 🎯 Demo Overview
This guide will help you demonstrate your fully functional AI-Ops platform that combines Kubernetes monitoring with AI-powered anomaly detection and forecasting.

## 📋 Prerequisites Check
Before starting the demo, ensure all services are running:

```bash
# Check if all port forwards are active
ps aux | grep "kubectl port-forward"

# Expected output should show:
# - loki:3100
# - prometheus-server:9090  
# - grafana:3000
# - nginx-test-service:8080
```

## 🚀 Demo Steps

### Step 1: System Health Check
**Duration: 2 minutes**

```bash
cd python-aiops

# Run system connectivity test
python3 test_system.py
```

**Expected Output:**
- ✅ Prometheus: 2 working targets
- ✅ Loki: 9 available labels  
- ✅ Grafana: accessible

**Demo Points:**
- Show that all monitoring components are healthy
- Explain the architecture: Kubernetes → Prometheus/Loki → Grafana

---

### Step 2: Generate Test Data
**Duration: 1 minute**

```bash
# Generate HTTP traffic to create logs
echo "Generating test traffic..."
for i in {1..15}; do 
    curl -s http://localhost:8080 > /dev/null
    echo "Request $i completed"
    sleep 0.3
done

# Generate some 404 errors for variety
for i in {1..5}; do 
    curl -s http://localhost:8080/nonexistent > /dev/null
    echo "404 Request $i completed"
    sleep 0.3
done
```

**Demo Points:**
- Show real HTTP requests being made
- Explain how this generates logs for analysis
- Mention that this simulates real application traffic

---

### Step 3: AI-Powered Log Anomaly Detection
**Duration: 3 minutes**

```bash
# Run the comprehensive AI demo
python3 demo.py
```

**Expected Output:**
- System connectivity test results
- Log anomaly detection with 4 detected anomalies
- Metric forecasting with 12-period predictions
- Trend analysis showing increasing/decreasing patterns

**Demo Points:**
- **Anomaly Detection**: Show how AI identifies unusual log patterns
- **Feature Engineering**: Explain the 7 features used (length, errors, warnings, etc.)
- **Machine Learning**: IsolationForest algorithm for unsupervised learning
- **Real Results**: Show actual anomalous logs detected

**Key Anomalies to Highlight:**
- Authentication failures
- System overload warnings
- Critical errors
- Unusual traffic patterns

---

### Step 4: Metric Forecasting Demo
**Duration: 2 minutes**

```bash
# Run metric forecasting specifically
python3 metric_forecast.py
```

**Expected Output:**
- Historical data points (16+ data points)
- Prophet model training success
- 12-period forecast with confidence intervals
- Trend analysis (increasing/decreasing)

**Demo Points:**
- **Time Series Analysis**: Prophet algorithm for forecasting
- **Confidence Intervals**: Show uncertainty bounds
- **Trend Analysis**: Explain what the predictions mean
- **Proactive Operations**: How this helps prevent outages

---

### Step 5: Grafana Dashboard Access
**Duration: 5 minutes**

**Open Grafana:**
1. Navigate to: http://localhost:3000
2. Login: `admin` / `admin`

**Dashboard Exploration:**

**A. System Overview:**
- Go to "Dashboards" → "AIOps Dashboard"
- Show real-time metrics
- Explain the monitoring panels

**B. Log Analysis:**
- Go to "Explore" → Select "Loki"
- Try these queries:
  ```
  {job="default/promtail"}
  {container="nginx"}
  {app="nginx-test"}
  ```
- Show log streams and entries
- Demonstrate log filtering and search

**C. Metrics Query:**
- Go to "Explore" → Select "Prometheus"
- Try these queries:
  ```
  up{job="kubernetes-pods"}
  up{job="prometheus"}
  ```
- Show metric visualization

**Demo Points:**
- **Real-time Monitoring**: Live dashboards
- **Log Exploration**: Interactive log querying
- **Metric Visualization**: Time-series charts
- **Alerting Capabilities**: Show how alerts can be configured

---

### Step 6: Advanced AI Analysis
**Duration: 3 minutes**

```bash
# Run individual AI components
echo "=== Log Anomaly Detection ==="
python3 log_anomaly.py

echo "=== Metric Forecasting ==="
python3 metric_forecast.py
```

**Demo Points:**
- **Modular Architecture**: Each AI component works independently
- **Production Ready**: Scripts can be scheduled as cron jobs
- **Configurable**: Parameters can be adjusted for different use cases
- **Scalable**: Can handle larger datasets

---

### Step 7: System Architecture Walkthrough
**Duration: 3 minutes**

**Show the complete stack:**

1. **Kubernetes Layer:**
   ```bash
   kubectl get pods
   kubectl get services
   ```

2. **Monitoring Stack:**
   - Prometheus: Metrics collection
   - Loki: Log aggregation
   - Grafana: Visualization

3. **AI Layer:**
   - Python scripts for analysis
   - Machine learning models
   - Automated insights

**Demo Points:**
- **End-to-End Pipeline**: From data collection to AI insights
- **Microservices Architecture**: Each component has a specific role
- **Cloud-Native**: Built for Kubernetes environments
- **Observability**: Complete visibility into system behavior

---

## 🎯 Key Demo Messages

### 1. **Problem Statement**
- Traditional monitoring is reactive
- Need proactive insights
- Manual analysis doesn't scale

### 2. **Solution**
- AI-powered anomaly detection
- Predictive analytics
- Automated insights
- Real-time monitoring

### 3. **Business Value**
- **Prevent Outages**: Early warning system
- **Reduce MTTR**: Faster incident response
- **Cost Savings**: Automated monitoring
- **Scalability**: Handles large-scale deployments

### 4. **Technical Highlights**
- **Machine Learning**: IsolationForest + Prophet
- **Real-time Processing**: Live data analysis
- **Cloud-Native**: Kubernetes integration
- **Open Source**: Prometheus, Loki, Grafana

---

## 🔧 Troubleshooting

### If Services Are Not Accessible:
```bash
# Restart port forwards
kubectl port-forward service/grafana 3000:80 &
kubectl port-forward service/prometheus-server 9090:80 &
kubectl port-forward service/loki 3100:3100 &
kubectl port-forward service/nginx-test-service 8080:80 &
```

### If No Logs Appear:
```bash
# Check Promtail
kubectl logs -l app.kubernetes.io/name=promtail

# Restart Promtail
kubectl delete pod -l app.kubernetes.io/name=promtail
```

### If AI Scripts Fail:
```bash
# Check dependencies
pip3 install -r requirements.txt

# Check Python version
python3 --version
```

---

## 📊 Demo Scripts Summary

| Script | Purpose | Duration | Key Output |
|--------|---------|----------|------------|
| `test_system.py` | Health check | 1 min | System status |
| `demo.py` | Full AI demo | 3 min | Anomalies + Forecasts |
| `log_anomaly.py` | Log analysis | 2 min | Detected anomalies |
| `metric_forecast.py` | Forecasting | 2 min | Future predictions |
| `check_logs.py` | Log verification | 1 min | Log availability |

---

## 🎉 Demo Conclusion

**Wrap-up Points:**
1. **Complete Solution**: End-to-end AI-Ops platform
2. **Production Ready**: Real monitoring + AI intelligence
3. **Scalable**: Handles enterprise workloads
4. **Cost Effective**: Open source + automation
5. **Future Ready**: Extensible architecture

**Next Steps:**
- Deploy to production environment
- Configure custom dashboards
- Set up alerting rules
- Add more AI models
- Integrate with existing tools

---

## 📞 Support

If you encounter any issues during the demo:
1. Check the troubleshooting section above
2. Verify all services are running
3. Check port forwarding status
4. Review logs for errors

**Remember**: This is a fully functional AI-Ops platform that demonstrates the future of intelligent operations! 🚀
