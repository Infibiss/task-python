from celery import Celery

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "device_analytics",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)
celery_app.conf.update(
    imports=("app.tasks.analytics_tasks",),
    task_always_eager=settings.celery_task_always_eager,
    task_store_eager_result=settings.celery_task_store_eager_result,
    task_eager_propagates=settings.celery_task_eager_propagates,
    task_ignore_result=False,
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
)
