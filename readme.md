## AI-Ops Project Description

This project watches application logs and metrics, uses simple AI/ML to detect unusual patterns and forecast trends, sends alerts to Slack, and visualizes everything in Grafana.

### What it does (in plain words)
- Detects weird stuff in logs and metrics.
- Sends alerts to your Slack channel.
- Shows live graphs and dashboards in Grafana.

### End-to-end flow you can run
1) Set up a local Kubernetes with Colima.
2) Install monitoring tools: Prometheus, Loki, Grafana (via Helm).
3) Deploy the sample app with `infrastructure/applications/nginx-deployment.yaml`.
4) Run the Python demo which triggers alerts, executes checks, and pushes logs/metrics.
5) Open Grafana and use the provided dashboards to see data.
6) Check Slack for alerts sent by the demo.

### Prerequisites
- macOS with Homebrew
- Python 3.9+
- Colima, kubectl, Helm

### 1) Start Colima with Kubernetes
```bash
colima start --cpu 4 --memory 6 --disk 20 --kubernetes
```

### 2) Install Prometheus, Loki, Grafana
```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo add grafana https://grafana.github.io/helm-charts
helm repo update

# Prometheus
helm install prometheus prometheus-community/kube-prometheus-stack \
  -f infrastructure/monitoring/prometheus/prometheus-values.yaml

# Loki
helm install loki grafana/loki-stack \
  -f infrastructure/monitoring/loki/loki-values.yaml

# Grafana
helm install grafana grafana/grafana \
  -f infrastructure/monitoring/grafana/grafana-values.yaml
```

![image alt](https://github.com/Dpk808/AI-Ops_Slack-Alerts/blob/main/screenshots/B.1_Kubectl_Commands.png) 


### 3) Deploy the sample app
```bash
kubectl apply -f infrastructure/applications/nginx-deployment.yaml
```

### 4) Configure Slack alerts (one-time)
Create a Slack Incoming Webhook and set it in `.env` at the repo root:
```bash
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/REPLACE/ME/WITH_REAL
ALERT_ANOMALIES=true
ALERT_FORECASTS=true
ALERT_SYSTEM_STATUS=true
```

### 5) Run the AI-Ops Python demo
Install Python dependencies and run the demo that sends logs/metrics and triggers alerts.
```bash
pip3 install -r ai-ops/requirements.txt
python3 ai-ops/monitoring/demo.py
```

![image alt](https://github.com/Dpk808/AI-Ops_Slack-Alerts/blob/main/screenshots/B.3_Ruuning_the_script.png) 


Behind the scenes, the demo calls scripts in `ai-ops/core/` and `ai-ops/utils/` to simulate anomalies, forecasts, and system checks, which then send Slack alerts via `ai-ops/core/alerting.py`.

### 6) View dashboards in Grafana
Port-forward services for local access:
```bash
kubectl port-forward service/loki 3100:3100 &
kubectl port-forward service/prometheus-server 9090:80 &
kubectl port-forward service/grafana 3000:80 &
kubectl port-forward service/nginx-test-service 8080:80 &
```
![image alt](https://github.com/Dpk808/AI-Ops_Slack-Alerts/blob/main/screenshots/B.2_PortForwarding.png) 

Open Grafana at http://localhost:3000 (admin/admin). Import the provided dashboards:
- `dashboards/aiops-dashboard.json`
- `dashboards/simple-aiops-dashboard.json`

You’ll see logs and metrics from the app, including any activity happening inside the pod(s).

![image alt](https://github.com/Dpk808/AI-Ops_Slack-Alerts/blob/main/screenshots/B.32_AIOps_Dashboard.png) 


### Slack alerts
With a valid `SLACK_WEBHOOK_URL`, you’ll receive alerts in Slack whenever anomalies, forecasts, or status changes occur. This ensures any activity in the pod is both visible in Grafana and notified in Slack.

![image alt](https://github.com/Dpk808/AI-Ops_Slack-Alerts/blob/main/screenshots/B.4_SlackMessage1.png) 



![image alt](https://github.com/Dpk808/AI-Ops_Slack-Alerts/blob/main/screenshots/B.4-SlackMessage2.png) 


### Quick verification
Send a test alert to confirm Slack integration works:
```bash
python3 ai-ops/core/alerting.py
```


If you see the test messages in Slack, you’re good to go.


