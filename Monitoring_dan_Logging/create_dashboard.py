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
        "title": "Total HTTP Requests",
        "gridPos": { "h": 8, "w": 8, "x": 0, "y": 0 },
        "targets": [ { "expr": "http_requests_total" } ]
      },
      {
        "type": "stat",
        "title": "Throughput (Requests/sec)",
        "gridPos": { "h": 8, "w": 8, "x": 8, "y": 0 },
        "targets": [ { "expr": "rate(http_requests_throughput_total[1m])" } ]
      },
      {
        "type": "timeseries",
        "title": "API Request Latency",
        "gridPos": { "h": 8, "w": 8, "x": 16, "y": 0 },
        "targets": [ { "expr": "rate(http_request_duration_seconds_sum[1m]) / rate(http_request_duration_seconds_count[1m])" } ]
      },
      {
        "type": "timeseries",
        "title": "System CPU Usage (%)",
        "gridPos": { "h": 8, "w": 12, "x": 0, "y": 8 },
        "targets": [ { "expr": "system_cpu_usage" } ]
      },
      {
        "type": "timeseries",
        "title": "System RAM Usage (%)",
        "gridPos": { "h": 8, "w": 12, "x": 12, "y": 8 },
        "targets": [ { "expr": "system_ram_usage" } ]
      }
    ]
  },
  "folderId": 0,
  "message": "Created dashboard",
  "overwrite": True
}

response = requests.post(f'{GRAFANA_URL}/api/dashboards/db', json=dashboard_json)
print('Dashboard response:', response.json())
