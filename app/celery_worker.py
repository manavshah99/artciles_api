# celery_worker.py
from celery import Celery
from celery.schedules import crontab
import os

# Broker/backend from env if present (fallback to localhost)
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Create single Celery app instance
celery_app = Celery(
    "news_tasks",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["tasks"]  # tell Celery to include tasks module
)

celery_app.conf.timezone = os.getenv("CELERY_TIMEZONE", "UTC")

# schedule: fetch every minute
celery_app.conf.beat_schedule = {
    "fetch-every-minute": {
        "task": "tasks.fetch_news_task",
        "schedule": crontab(minute="*"),
    },
}

