# Deployment Runbook

## 1. Run with Docker
```
docker build -t pm-dashboard .
docker run -p 5000:5000 pm-dashboard
```
Open http://localhost:5000. Health check: `GET /health`.

## 2. Run with docker-compose (with Kafka)
```
docker compose --profile kafka up --build
```
Set `USE_KAFKA=1` and `KAFKA_BOOTSTRAP=kafka:9092` in docker-compose.yml, then publish data with
`python -m src.sensors` (topic `sensors`).

## 3. Configuration (environment variables)
| Variable | Default | Meaning |
|---|---|---|
| ALERT_THRESHOLD | 0.7 | Probability that triggers alert |
| ALERT_COOLDOWN_SEC | 30 | Minimum gap between alerts |
| ALERT_WEBHOOK_URL | - | Webhook (Slack/Discord/webhook.site) |
| SMTP_HOST/PORT/USER/PASS, ALERT_TO | - | Email alerts |
| USE_KAFKA, KAFKA_BOOTSTRAP | 0 | Use Kafka instead of simulator |

## 4. Retraining
Replace `data/historical.csv` with real labeled data (columns: 5 sensors + `failure_24h`) and run
`python -m src.train_model`. Rebuild the image.

## 5. Troubleshooting
- Dashboard empty: wait 2-3 sec, check `/api/data`.
- No alerts: probability below threshold (alerts appear in the degradation phase of the cycle).
- Kafka error: check `KAFKA_BOOTSTRAP` and that topic `sensors` exists.
