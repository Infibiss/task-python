from datetime import datetime
from typing import Any

from app.core.celery_app import celery_app
from app.db.session import SessionLocal
from app.services.analytics import analyze_device_measurements, analyze_user_measurements


@celery_app.task(name="app.tasks.analyze_device")
def analyze_device_task(
    device_id: int,
    date_from: str | None = None,
    date_to: str | None = None,
) -> dict[str, Any]:
    with SessionLocal() as db:
        return analyze_device_measurements(
            db,
            device_id=device_id,
            date_from=_parse_datetime(date_from),
            date_to=_parse_datetime(date_to),
        )


@celery_app.task(name="app.tasks.analyze_user")
def analyze_user_task(
    user_id: int,
    date_from: str | None = None,
    date_to: str | None = None,
) -> dict[str, Any]:
    with SessionLocal() as db:
        return analyze_user_measurements(
            db,
            user_id=user_id,
            date_from=_parse_datetime(date_from),
            date_to=_parse_datetime(date_to),
        )


def _parse_datetime(value: str | None) -> datetime | None:
    if value is None:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00")).replace(tzinfo=None)
