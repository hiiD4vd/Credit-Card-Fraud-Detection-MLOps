import requests
import time

print("Generating fraud detection traffic...")
base_url = "http://localhost:8000"

for i in range(50):
    try:
        r = requests.get(f"{base_url}/simulate", timeout=10)
        data = r.json()
        print(f"[{i+1}/50] txn={data['simulated_transactions']}, fraud={data['fraud_detected']}")
    except Exception as e:
        print(f"[{i+1}/50] Error: {e}")
    time.sleep(0.3)

print("\nDONE! Traffic generated successfully.")
print("Refresh Grafana dashboard to see the metrics!")
