import requests
import json

GRAFANA_URL = 'http://admin:admin@localhost:3000'

# 1. Add Prometheus Datasource
print('Adding Prometheus datasource...')
ds_data = {
    'name': 'Prometheus',
    'type': 'prometheus',
    'url': 'http://prometheus:9090',
    'access': 'proxy',
    'isDefault': True
}
requests.post(f'{GRAFANA_URL}/api/datasources', json=ds_data)

# 2. Create Dashboard
print('Creating Dashboard...')
dashboard_json = {
  "dashboard": {
    "id": None,
    "uid": "fraud-dash",
    "title": "Dashboard-maheza_daud_KX4G",
    "tags": [ "templated" ],
    "timezone": "browser",
    "schemaVersion": 16,
    "version": 0,
    "refresh": "5s",
    "panels": [
      {
        "type": "stat",
        "title": "Jumlah Request API Model",
        "gridPos": { "h": 8, "w": 8, "x": 0, "y": 0 },
        "targets": [ { "expr": "model_inference_requests_total" } ]
      },
      {
        "type": "stat",
        "title": "Jumlah Fraud Terdeteksi",
        "gridPos": { "h": 8, "w": 8, "x": 8, "y": 0 },
        "targets": [ { "expr": "model_fraud_detected_total" } ]
      },
      {
        "type": "timeseries",
        "title": "Rata-rata Probabilitas Fraud",
        "gridPos": { "h": 8, "w": 8, "x": 16, "y": 0 },
        "targets": [ { "expr": "model_fraud_probability_average" } ]
      },
      {
        "type": "timeseries",
        "title": "Penggunaan CPU",
        "gridPos": { "h": 8, "w": 12, "x": 0, "y": 8 },
        "targets": [ { "expr": "rate(process_cpu_seconds_total[1m])" } ]
      },
      {
        "type": "timeseries",
        "title": "Penggunaan RAM",
        "gridPos": { "h": 8, "w": 12, "x": 12, "y": 8 },
        "targets": [ { "expr": "process_resident_memory_bytes" } ]
      }
    ]
  },
  "folderId": 0,
  "message": "Created dashboard",
  "overwrite": True
}

response = requests.post(f'{GRAFANA_URL}/api/dashboards/db', json=dashboard_json)
print('Dashboard response:', response.json())
