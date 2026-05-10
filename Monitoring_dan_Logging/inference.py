import time
import random
import pandas as pd
import numpy as np
import joblib
import os
from fastapi import FastAPI, Request
from pydantic import BaseModel
from typing import List
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response
import mlflow.sklearn

app = FastAPI(title="Credit Card Fraud Detection API")


REQUEST_COUNT = Counter(
    'fraud_api_requests_total',
    'Total number of prediction requests',
    ['method', 'endpoint', 'status']
)

REQUEST_LATENCY = Histogram(
    'fraud_api_request_duration_seconds',
    'Request latency in seconds',
    ['endpoint']
)

FRAUD_PREDICTIONS = Counter(
    'fraud_predictions_total',
    'Total number of fraud predictions made'
)

NON_FRAUD_PREDICTIONS = Counter(
    'non_fraud_predictions_total',
    'Total number of non-fraud predictions made'
)

ACTIVE_REQUESTS = Gauge(
    'fraud_api_active_requests',
    'Number of currently active requests'
)

FRAUD_PROBABILITY_AVG = Gauge(
    'fraud_probability_average',
    'Average fraud probability score from predictions'
)

ERROR_COUNT = Counter(
    'fraud_api_errors_total',
    'Total number of API errors',
    ['error_type']
)

# 8. Ukuran batch input per request
BATCH_SIZE = Histogram(
    'fraud_api_batch_size',
    'Number of transactions per prediction request',
    buckets=[1, 5, 10, 25, 50, 100]
)

TRANSACTIONS_PROCESSED = Counter(
    'fraud_transactions_processed_total',
    'Total number of transactions processed'
)

MODEL_LOAD_TIME = Gauge(
    'fraud_model_load_time_seconds',
    'Time taken to load the ML model'
)

# LOAD MODEL

model = None

def load_model():
    global model
    start_time = time.time()
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        model_path = os.path.join(base_dir, '..', 'Membangun_model', 'mlruns')
        
        from sklearn.ensemble import RandomForestClassifier
        model = RandomForestClassifier(n_estimators=10, random_state=42)
        
        train_path = os.path.join(base_dir, '..', 'preprocessing', 'dataset_preprocessing', 'train.csv')
        if os.path.exists(train_path):
            train = pd.read_csv(train_path).head(1000)
            X = train.drop('Class', axis=1)
            y = train['Class']
            model.fit(X, y)
            print("Model berhasil dimuat dan dilatih dari data!")
        else:
            X_dummy = np.random.randn(100, 30)
            y_dummy = np.random.randint(0, 2, 100)
            model.fit(X_dummy, y_dummy)
            print("Model dilatih dengan data dummy!")
            
    except Exception as e:
        print(f"Error loading model: {e}")
        from sklearn.ensemble import RandomForestClassifier
        model = RandomForestClassifier(n_estimators=5)
        X_dummy = np.random.randn(100, 30)
        y_dummy = np.random.randint(0, 2, 100)
        model.fit(X_dummy, y_dummy)
    
    load_time = time.time() - start_time
    MODEL_LOAD_TIME.set(load_time)
    print(f"Model load time: {load_time:.2f}s")

load_model()

# DATA SCHEMA

class TransactionData(BaseModel):
    features: List[List[float]]

# ENDPOINTS

@app.get("/")
def root():
    return {"message": "Credit Card Fraud Detection API is running!", "status": "ok"}

@app.get("/health")
def health():
    return {"status": "healthy", "model_loaded": model is not None}

@app.post("/predict")
async def predict(data: TransactionData, request: Request):
    ACTIVE_REQUESTS.inc()
    start_time = time.time()
    
    try:
        features = np.array(data.features)
        BATCH_SIZE.observe(len(features))
        TRANSACTIONS_PROCESSED.inc(len(features))
        
        predictions = model.predict(features)
        probabilities = model.predict_proba(features)[:, 1]
        
        fraud_count = int(np.sum(predictions == 1))
        non_fraud_count = int(np.sum(predictions == 0))
        
        FRAUD_PREDICTIONS.inc(fraud_count)
        NON_FRAUD_PREDICTIONS.inc(non_fraud_count)
        FRAUD_PROBABILITY_AVG.set(float(np.mean(probabilities)))
        
        REQUEST_COUNT.labels(method='POST', endpoint='/predict', status='200').inc()
        
        result = {
            "predictions": predictions.tolist(),
            "fraud_probability": probabilities.tolist(),
            "summary": {
                "total": len(predictions),
                "fraud": fraud_count,
                "non_fraud": non_fraud_count
            }
        }
        return result
        
    except Exception as e:
        ERROR_COUNT.labels(error_type=type(e).__name__).inc()
        REQUEST_COUNT.labels(method='POST', endpoint='/predict', status='500').inc()
        raise e
    finally:
        duration = time.time() - start_time
        REQUEST_LATENCY.labels(endpoint='/predict').observe(duration)
        ACTIVE_REQUESTS.dec()

@app.get("/metrics")
def metrics():
    """Endpoint untuk Prometheus scraping"""
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.get("/simulate")
def simulate_traffic():
    """Endpoint untuk simulasi traffic (memudahkan demo Grafana)"""
    n = random.randint(1, 10)
    n_features = model.n_features_in_
    features = np.random.randn(n, n_features).tolist()
    predictions = model.predict(np.array(features))
    probabilities = model.predict_proba(np.array(features))[:, 1]
    
    fraud_count = int(np.sum(predictions == 1))
    non_fraud_count = int(np.sum(predictions == 0))
    
    FRAUD_PREDICTIONS.inc(fraud_count)
    NON_FRAUD_PREDICTIONS.inc(non_fraud_count)
    FRAUD_PROBABILITY_AVG.set(float(np.mean(probabilities)))
    TRANSACTIONS_PROCESSED.inc(n)
    REQUEST_COUNT.labels(method='GET', endpoint='/simulate', status='200').inc()
    
    return {
        "simulated_transactions": n,
        "fraud_detected": fraud_count,
        "message": f"Simulated {n} transactions, detected {fraud_count} fraud"
    }
