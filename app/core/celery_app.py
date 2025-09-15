from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "linkedin_analytics",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.services.scheduler"]
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    result_expires=3600,
)

# Import tasks to register them
from app.services.scheduler import publish_scheduled_post