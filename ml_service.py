import time
import random
from flask import Flask
from prometheus_client import Histogram, Counter, Gauge, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

REQUEST_LATENCY = Histogram(
    "request_latency_seconds",
    "Request latency",
    buckets=[0.05, 0.1, 0.25, 0.5, 0.75, 1.0, 2.0, 5.0]
)
REQUEST_COUNT = Counter("request_total", "Total requests", ["status"])
MODEL_ACCURACY = Gauge("model_accuracy", "Current model accuracy (mAP)")
DATA_DRIFT_SCORE = Gauge("data_drift_score", "Data drift PSI score")

MODEL_ACCURACY.set(0.82)
DATA_DRIFT_SCORE.set(0.05)


@app.route("/predict", methods=["POST"])
def predict():
    start = time.time()
    latency = random.uniform(0.1, 0.9)
    time.sleep(latency)
    REQUEST_LATENCY.observe(time.time() - start)
    REQUEST_COUNT.labels(status="200").inc()
    return {"result": "ok", "latency": latency}


@app.route("/slow", methods=["POST", "GET"])
def slow():
    start = time.time()
    time.sleep(2.5)
    REQUEST_LATENCY.observe(time.time() - start)
    REQUEST_COUNT.labels(status="200").inc()
    return {"result": "slow", "latency": 2.5}


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


@app.route("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
