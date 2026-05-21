import requests
import time

print("Generating traffic to model API via Flask Proxy...")
base_url = "http://127.0.0.1:8000"

# Dummy payload (MLflow dataframe split format)
dummy_payload = {
    "dataframe_split": {
        "columns": ["Time", "V1", "V2", "V3", "V4", "V5", "V6", "V7", "V8", "V9", "V10", "V11", "V12", "V13", "V14", "V15", "V16", "V17", "V18", "V19", "V20", "V21", "V22", "V23", "V24", "V25", "V26", "V27", "V28", "Amount"],
        "data": [[0.0] * 30]
    }
}

for i in range(50):
    try:
        r = requests.post(f"{base_url}/predict", json=dummy_payload, timeout=10)
        print(f"[{i+1}/50] Status: {r.status_code}")
    except Exception as e:
        print(f"[{i+1}/50] Error: {e}")
    time.sleep(0.3)

print("\nDONE! Traffic generated successfully.")
print("Refresh Grafana dashboard to see the metrics!")
