import requests
import pandas as pd
import numpy as np
from prophet import Prophet
from datetime import datetime, timedelta
from alerting import send_forecast_alert
import json
import time

# Configuration
PROM_URL = "http://localhost:9090/api/v1/query_range"
PROM_QUERY = 'up{job="kubernetes-pods"}'
FORECAST_PERIODS = 12  # minutes
FORECAST_FREQ = 'T'  # minute frequency

def fetch_metrics():
    """Fetch CPU metrics from Prometheus with improved error handling."""
    # Set time range to last 2 hours for better forecasting
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(hours=2)

    params = {
        "query": PROM_QUERY,
        "start": start_time.isoformat() + "Z",
        "end": end_time.isoformat() + "Z",
        "step": "30"  # 30 seconds
    }

    print(f"Fetching metrics from Prometheus...")
    print(f"Query: {PROM_QUERY}")
    print(f"Time range: {start_time} to {end_time}")

    try:
        r = requests.get(PROM_URL, params=params, timeout=30)
        r.raise_for_status()
        print(f"Prometheus response status: {r.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"Error fetching metrics from Prometheus: {e}")
        print(f"URL: {PROM_URL}")
        print(f"Params: {params}")
        return pd.DataFrame()

    try:
        data = r.json()
        results = data.get('data', {}).get('result', [])
        print(f"Found {len(results)} metric series")
    except json.JSONDecodeError as e:
        print(f"Error parsing Prometheus response: {e}")
        print(f"Response: {r.text[:500]}...")
        return pd.DataFrame()

    if not results:
        print("No metrics returned by Prometheus. Check query or time range.")
        print("Available metrics might be:")
        print("- container_cpu_usage_seconds_total")
        print("- container_memory_usage_bytes")
        print("- nginx_http_requests_total")
        return pd.DataFrame()

    # Aggregate all time series (sum across pods)
    all_values = []
    for result in results:
        values = result.get('values', [])
        print(f"Series {result.get('metric', {})} has {len(values)} data points")
        all_values.extend(values)

    if not all_values:
        print("No values in any time series.")
        return pd.DataFrame()

    # Convert to DataFrame and aggregate by timestamp
    df = pd.DataFrame(all_values, columns=["ds", "y"])
    df['ds'] = pd.to_datetime(df['ds'], unit='s')
    df['y'] = pd.to_numeric(df['y'])
    
    # Group by timestamp and sum values (aggregate across pods)
    df = df.groupby('ds')['y'].sum().reset_index()
    df = df.sort_values('ds').reset_index(drop=True)
    
    print(f"Total data points after aggregation: {len(df)}")
    print(f"Time range: {df['ds'].min()} to {df['ds'].max()}")
    print(f"CPU usage range: {df['y'].min():.4f} to {df['y'].max():.4f}")
    
    return df

def forecast(df):
    """Generate CPU usage forecast using Prophet."""
    if df.empty:
        print("No data to forecast.")
        return

    if len(df) < 10:
        print(f"Not enough data for forecasting (need at least 10 points, got {len(df)})")
        return

    print(f"\nGenerating forecast for {FORECAST_PERIODS} periods...")
    
    # Prepare data for Prophet
    df_prophet = df.copy()
    df_prophet.columns = ['ds', 'y']  # Prophet expects 'ds' and 'y' columns
    
    # Initialize and fit Prophet model
    model = Prophet(
        daily_seasonality=True,
        weekly_seasonality=False,
        yearly_seasonality=False,
        seasonality_mode='multiplicative'
    )
    
    try:
        model.fit(df_prophet)
        print("Prophet model trained successfully")
    except Exception as e:
        print(f"Error training Prophet model: {e}")
        return

    # Create future dataframe
    future = model.make_future_dataframe(
        periods=FORECAST_PERIODS, 
        freq=FORECAST_FREQ
    )
    
    # Generate forecast
    try:
        forecast_df = model.predict(future)
        print("Forecast generated successfully")
    except Exception as e:
        print(f"Error generating forecast: {e}")
        return

    # Display results
    print(f"\nForecast Results:")
    print("=" * 80)
    print(f"Historical data points: {len(df)}")
    print(f"Forecast periods: {FORECAST_PERIODS}")
    print(f"Forecast frequency: {FORECAST_FREQ}")
    
    # Show recent historical data
    print(f"\nRecent Historical Data:")
    print(df.tail(3).to_string(index=False))
    
    # Show forecast
    forecast_only = forecast_df[forecast_df['ds'] > df['ds'].max()]
    print(f"\nForecast (next {FORECAST_PERIODS} periods):")
    print(forecast_only[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].to_string(index=False))
    
    # Calculate trend
    current_avg = df['y'].tail(10).mean()
    forecast_avg = forecast_only['yhat'].mean()
    trend = "increasing" if forecast_avg > current_avg else "decreasing"
    change_pct = ((forecast_avg - current_avg) / current_avg) * 100
    
    print(f"\nTrend Analysis:")
    print(f"Current average CPU usage: {current_avg:.4f}")
    print(f"Forecasted average CPU usage: {forecast_avg:.4f}")
    print(f"Trend: {trend} ({change_pct:+.1f}%)")
    
    # Alert on potential issues
    if forecast_avg > current_avg * 1.5:
        print(f"⚠️  WARNING: CPU usage is forecasted to increase significantly!")
    elif forecast_avg < current_avg * 0.5:
        print(f"ℹ️  INFO: CPU usage is forecasted to decrease significantly")

def main():
    """Main function to run metric forecasting."""
    print("AI-Ops Metric Forecasting")
    print("=" * 50)
    
    # Wait a bit for metrics to accumulate
    print("Waiting for metrics to accumulate...")
    time.sleep(15)
    
    df = fetch_metrics()
    if not df.empty:
        forecast(df)
    else:
        print("No metrics available. Make sure:")
        print("1. Prometheus is running and accessible")
        print("2. Nginx pods are generating metrics")
        print("3. Prometheus is scraping the pods")

if __name__ == "__main__":
    main()
