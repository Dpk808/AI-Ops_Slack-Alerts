# AIOps on Colima

This project demonstrates Log Anomaly Detection and Metric Forecasting using Prometheus, Loki, and Grafana on Colima.

## Setup

1. Start Colima with Kubernetes:
   ```bash
   colima start --cpu 4 --memory 6 --disk 20 --kubernetes
   ```

2. Deploy monitoring stack using Helm:
   ```bash
   helm repo add grafana https://grafana.github.io/helm-charts
   helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
   helm repo update

   helm install loki grafana/loki-stack -f k8s/loki/loki-values.yaml
   helm install prometheus prometheus-community/prometheus -f k8s/prometheus/prometheus-values.yaml
   helm install grafana grafana/grafana -f k8s/grafana/grafana-values.yaml
   ```

3. Run Python anomaly detection scripts:
   ```bash
   cd python-aiops
   pip install -r requirements.txt
   python log_anomaly.py
   python metric_forecast.py
   ```
