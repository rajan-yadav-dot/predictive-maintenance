"""Alerting: fires when failure probability > threshold.
Channels: console log (always), webhook (ALERT_WEBHOOK_URL), email (SMTP_* env vars)."""
import logging
import os
import smtplib
import time
from email.message import EmailMessage

import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("alerts")

THRESHOLD = float(os.getenv("ALERT_THRESHOLD", "0.7"))
COOLDOWN = int(os.getenv("ALERT_COOLDOWN_SEC", "30"))  # avoid alert spam
_last_sent = 0.0


def send_alert(prob, reading):
    """Returns the alert dict if sent, else None."""
    global _last_sent
    if prob < THRESHOLD or time.time() - _last_sent < COOLDOWN:
        return None
    _last_sent = time.time()
    msg = f"ALERT: failure probability {prob:.2f} >= {THRESHOLD} | {reading}"
    log.warning(msg)

    url = os.getenv("ALERT_WEBHOOK_URL")
    if url:
        try:
            requests.post(url, json={"text": msg}, timeout=5)
        except Exception as e:
            log.error("webhook failed: %s", e)

    if os.getenv("SMTP_HOST") and os.getenv("ALERT_TO"):
        try:
            m = EmailMessage()
            m["Subject"] = "Machine failure alert"
            m["From"] = os.getenv("SMTP_USER", "alerts@example.com")
            m["To"] = os.getenv("ALERT_TO")
            m.set_content(msg)
            with smtplib.SMTP(os.getenv("SMTP_HOST"), int(os.getenv("SMTP_PORT", "587"))) as s:
                s.starttls()
                s.login(os.getenv("SMTP_USER"), os.getenv("SMTP_PASS"))
                s.send_message(m)
        except Exception as e:
            log.error("email failed: %s", e)
    return {"time": time.strftime("%H:%M:%S"), "prob": round(prob, 3), "message": msg}
