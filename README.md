# Predictive Maintenance Dashboard with Real-Time Alerts

**Name:** Rajan Yadav | **Roll No:** 300 | Viva College, BSc IT

End-to-end solution: streaming sensor data -> ML failure prediction -> live dashboard -> alerts -> Docker.

## Architecture
Sensor stream (simulated generator OR Apache Kafka) -> Random Forest model (predicts failure within 24h)
-> Flask API -> live web dashboard (Chart.js) + Alerting (console / webhook / email) when probability >= 0.7.

## Requirements covered
| Requirement | Where |
|---|---|
| Streaming ingest, >= 5 sensor metrics | `src/sensors.py` (temperature, vibration, pressure, rpm, current); Kafka via `USE_KAFKA=1` |
| Binary classifier (24h failure) | `src/train_model.py` - Random Forest, ROC-AUC ~0.995 on test split |
| Live dashboard | `src/app.py` + `templates/dashboard.html` (live values, failure probability, alerts) |
| Alerting (email/SMS/webhook) | `src/alerts.py` - threshold 0.7, cooldown to avoid spam |
| Docker + runbook | `Dockerfile`, `docker-compose.yml`, `RUNBOOK.md` |

## Robustness
- Missing data: simulator drops values randomly; model pipeline uses median imputation.
- Sensor drift: simulator adds slow drift; model trained with drifted samples. Retrain periodically.
- High-velocity streams: Kafka consumer + background worker thread; dashboard keeps a rolling window of 120 readings.

## Quick start
```
pip install -r requirements.txt
python -m src.train_model
python -m src.app
```
Open http://localhost:5000
