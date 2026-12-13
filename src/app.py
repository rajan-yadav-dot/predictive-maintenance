"""Flask app: consumes the stream, predicts failure probability, serves dashboard."""
import os
import threading
from collections import deque

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template

from src.alerts import THRESHOLD, send_alert
from src.sensors import FEATURES, kafka_stream, simulated_stream
from src.train_model import MODEL_PATH, main as train

app = Flask(__name__, template_folder="../templates")

if not os.path.exists(MODEL_PATH):
    train()
model = joblib.load(MODEL_PATH)

history = deque(maxlen=120)   # last 120 readings
alerts = deque(maxlen=20)
lock = threading.Lock()


def worker():
    source = (kafka_stream() if os.getenv("USE_KAFKA") == "1"
              else simulated_stream(float(os.getenv("INTERVAL", "1"))))
    for reading in source:
        X = pd.DataFrame([{f: reading.get(f) for f in FEATURES}])
        prob = float(model.predict_proba(X)[0, 1])
        reading["prob"] = round(prob, 3)
        a = send_alert(prob, {f: reading.get(f) for f in FEATURES})
        with lock:
            history.append(reading)
            if a:
                alerts.appendleft(a)


@app.route("/")
def index():
    return render_template("dashboard.html", threshold=THRESHOLD)


@app.route("/api/data")
def data():
    with lock:
        return jsonify({"readings": list(history), "alerts": list(alerts),
                        "threshold": THRESHOLD, "features": FEATURES})


@app.route("/health")
def health():
    return {"status": "ok"}


threading.Thread(target=worker, daemon=True).start()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
