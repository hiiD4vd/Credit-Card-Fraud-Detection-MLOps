import time
import os
import random
import numpy as np
# pyrefly: ignore [missing-import]
from prometheus_client import start_http_server, Counter, Histogram, Gauge, Summary

# ============================================================
# Custom Metrics untuk Credit Card Fraud Detection
# ============================================================

# Counter: Total request inferensi
INFERENCE_REQUESTS = Counter(
    'model_inference_requests_total',
    'Total number of inference requests received',
    ['status']
)

# Counter: Jumlah prediksi fraud
FRAUD_DETECTED = Counter(
    'model_fraud_detected_total',
    'Total number of fraud transactions detected'
)

# Counter: Jumlah prediksi non-fraud
NON_FRAUD_DETECTED = Counter(
    'model_non_fraud_detected_total',
    'Total number of non-fraud transactions detected'
)

# Histogram: Durasi inferensi (latency)
INFERENCE_DURATION = Histogram(
    'model_inference_duration_seconds',
    'Duration of model inference in seconds',
    buckets=[0.001, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0]
)

# Gauge: Rata-rata probabilitas fraud dari batch terakhir
FRAUD_PROBABILITY_GAUGE = Gauge(
    'model_fraud_probability_average',
    'Average fraud probability score from the last prediction batch'
)

# Gauge: Jumlah transaksi aktif yang sedang diproses
ACTIVE_TRANSACTIONS = Gauge(
    'model_active_transactions',
    'Number of transactions currently being processed'
)

# Summary: Ukuran batch input per request
BATCH_SIZE_SUMMARY = Summary(
    'model_batch_size',
    'Number of transactions per inference request'
)

# Counter: Error total selama inferensi
INFERENCE_ERRORS = Counter(
    'model_inference_errors_total',
    'Total number of inference errors',
    ['error_type']
)


def simulate_inference_batch():
    """Simulasi satu batch inferensi untuk demo monitoring."""
    batch_size = random.randint(1, 20)
    BATCH_SIZE_SUMMARY.observe(batch_size)
    ACTIVE_TRANSACTIONS.set(batch_size)

    start = time.time()
    try:
        # Simulasi proses inferensi
        time.sleep(random.uniform(0.005, 0.1))

        # Simulasi probabilitas fraud (distribusi realistis: mostly non-fraud)
        probabilities = np.random.beta(a=0.5, b=5, size=batch_size)
        predictions = (probabilities > 0.5).astype(int)

        fraud_count = int(predictions.sum())
        non_fraud_count = batch_size - fraud_count

        FRAUD_DETECTED.inc(fraud_count)
        NON_FRAUD_DETECTED.inc(non_fraud_count)
        FRAUD_PROBABILITY_GAUGE.set(float(probabilities.mean()))
        INFERENCE_REQUESTS.labels(status='success').inc()

    except Exception as e:
        INFERENCE_REQUESTS.labels(status='error').inc()
        INFERENCE_ERRORS.labels(error_type=type(e).__name__).inc()
        raise
    finally:
        duration = time.time() - start
        INFERENCE_DURATION.observe(duration)
        ACTIVE_TRANSACTIONS.set(0)


if __name__ == '__main__':
    # Jalankan Prometheus HTTP server di port 8001
    PORT = int(os.environ.get('EXPORTER_PORT', 8001))
    print(f"Starting Prometheus Exporter on port {PORT}...")
    start_http_server(PORT)
    print(f"Metrics tersedia di http://localhost:{PORT}/metrics")

    # Loop simulasi traffic secara terus-menerus
    while True:
        try:
            simulate_inference_batch()
        except Exception as e:
            print(f"Simulation error: {e}")
        time.sleep(random.uniform(0.5, 2.0))
