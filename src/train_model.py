"""Train a Random Forest that predicts failure within next 24 hours."""
import json
import os

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from src.sensors import FEATURES, make_reading

MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "model", "model.joblib")
DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "historical.csv")


def build_dataset(n=6000, seed=42):
    """Historical labeled data. label=1 -> failure within 24h."""
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(n):
        label = int(rng.random() < 0.3)
        deg = rng.uniform(0.35, 1.0) if label else rng.uniform(0.0, 0.3)
        drift = rng.normal(0, 0.5)
        row = make_reading(rng, deg, drift, missing_prob=0.03)
        row["failure_24h"] = label
        rows.append(row)
    return pd.DataFrame(rows)


def main():
    df = build_dataset()
    os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)
    df.to_csv(DATA_PATH, index=False)

    X, y = df[FEATURES], df["failure_24h"]
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=1)

    model = Pipeline([
        ("impute", SimpleImputer(strategy="median")),  # handles missing data
        ("rf", RandomForestClassifier(n_estimators=150, max_depth=8,
                                      class_weight="balanced", random_state=1)),
    ])
    model.fit(Xtr, ytr)

    proba = model.predict_proba(Xte)[:, 1]
    print(classification_report(yte, proba > 0.5))
    auc = roc_auc_score(yte, proba)
    print("ROC-AUC:", round(auc, 4))

    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    with open(os.path.join(os.path.dirname(MODEL_PATH), "metrics.json"), "w") as f:
        json.dump({"roc_auc": round(float(auc), 4)}, f)


if __name__ == "__main__":
    main()
