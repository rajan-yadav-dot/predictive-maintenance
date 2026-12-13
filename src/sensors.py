"""Simulated sensor stream (5 metrics). Can also read from Apache Kafka."""
import json
import os
import time

import numpy as np

FEATURES = ["temperature", "vibration", "pressure", "rpm", "current"]
NORMAL = {  # (mean, std)
    "temperature": (70, 3),
    "vibration": (2.0, 0.3),
    "pressure": (100, 5),
    "rpm": (1500, 40),
    "current": (12, 1),
}


def make_reading(rng, degradation=0.0, drift=0.0, missing_prob=0.02):
    """degradation 0..1 pushes sensors towards failure; drift = slow sensor offset.
    Randomly drops values (None) to simulate missing data."""
    r = {}
    for f, (m, s) in NORMAL.items():
        val = rng.normal(m, s)
        if f == "temperature":
            val += 25 * degradation
        elif f == "vibration":
            val += 4 * degradation
        elif f == "pressure":
            val -= 20 * degradation
        elif f == "rpm":
            val -= 250 * degradation
        elif f == "current":
            val += 6 * degradation
        val += drift * s  # sensor drift
        r[f] = None if rng.random() < missing_prob else float(val)
    return r


def simulated_stream(interval=1.0, seed=None):
    """Yields one reading per `interval` seconds. Machine slowly degrades,
    fails (resets) and the cycle repeats."""
    rng = np.random.default_rng(seed)
    step, cycle = 0, 240
    while True:
        phase = (step % cycle) / cycle
        deg = 0.0 if phase < 0.5 else min(1.0, (phase - 0.5) / 0.45)
        drift = 0.02 * (step / 1000)
        reading = make_reading(rng, deg, drift)
        reading["ts"] = time.strftime("%H:%M:%S")
        yield reading
        step += 1
        time.sleep(interval)


def kafka_stream(topic="sensors"):
    from kafka import KafkaConsumer  # optional dependency
    consumer = KafkaConsumer(
        topic,
        bootstrap_servers=os.getenv("KAFKA_BOOTSTRAP", "localhost:9092"),
        value_deserializer=lambda m: json.loads(m.decode()),
        auto_offset_reset="latest",
    )
    for msg in consumer:
        yield msg.value


def kafka_producer_loop(topic="sensors", interval=1.0):
    """Run: python -m src.sensors (with KAFKA_BOOTSTRAP set) to publish data."""
    from kafka import KafkaProducer
    p = KafkaProducer(
        bootstrap_servers=os.getenv("KAFKA_BOOTSTRAP", "localhost:9092"),
        value_serializer=lambda v: json.dumps(v).encode(),
    )
    for r in simulated_stream(interval):
        p.send(topic, r)


if __name__ == "__main__":
    kafka_producer_loop()
