from datetime import datetime

from celery.result import AsyncResult
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.celery_app import celery_app
from app.db.session import get_db
from app.models import Device, User
from app.schemas.analysis import AnalysisTaskAccepted, AnalysisTaskStatus
from app.tasks.analytics_tasks import analyze_device_task, analyze_user_task

router = APIRouter(prefix="/analysis", tags=["analysis"])


@router.post(
    "/devices/{device_id}",
    response_model=AnalysisTaskAccepted,
    status_code=status.HTTP_202_ACCEPTED,
)
def start_device_analysis(
    device_id: int,
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
) -> AnalysisTaskAccepted:
    if db.get(Device, device_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    task = analyze_device_task.delay(device_id, _serialize_datetime(date_from), _serialize_datetime(date_to))
    return AnalysisTaskAccepted(task_id=task.id, status="pending")


@router.post(
    "/users/{user_id}",
    response_model=AnalysisTaskAccepted,
    status_code=status.HTTP_202_ACCEPTED,
)
def start_user_analysis(
    user_id: int,
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
) -> AnalysisTaskAccepted:
    if db.get(User, user_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    task = analyze_user_task.delay(user_id, _serialize_datetime(date_from), _serialize_datetime(date_to))
    return AnalysisTaskAccepted(task_id=task.id, status="pending")


@router.get("/tasks/{task_id}", response_model=AnalysisTaskStatus)
def get_analysis_task(task_id: str) -> AnalysisTaskStatus:
    result = AsyncResult(task_id, app=celery_app)
    response = AnalysisTaskStatus(task_id=task_id, status=result.status.lower())
    if result.successful():
        response.status = "success"
        response.result = result.result
    elif result.failed():
        response.status = "failure"
        response.error = str(result.result)
    return response


def _serialize_datetime(value: datetime | None) -> str | None:
    return value.isoformat() if value is not None else None
