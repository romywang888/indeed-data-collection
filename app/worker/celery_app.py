from celery import Celery
from celery.schedules import crontab
from app.config import settings

# Create Celery application
celery_app = Celery(
    "indeed_worker",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.worker.tasks"],
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes
)

# Configure periodic tasks
celery_app.conf.beat_schedule = {
    "collect-daily-jobs": {
        "task": "app.worker.tasks.collect_daily_jobs_task",
        "schedule": crontab(hour=0, minute=0),  # Run daily at midnight
    },
    "update-industry-stats": {
        "task": "app.worker.tasks.update_industry_stats_task",
        "schedule": crontab(hour=1, minute=0),  # Run daily at 1 AM
    },
}
