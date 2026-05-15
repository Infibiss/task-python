from collections.abc import Iterable, Mapping, Sequence
from datetime import datetime
from statistics import median
from typing import Any

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.models import Device, Measurement, User

AXES = ("x", "y", "z")
MetricStats = dict[str, float | int | None]
AxisStatistics = dict[str, MetricStats]


def calculate_axis_statistics(samples: Sequence[Mapping[str, float] | Any]) -> AxisStatistics:
    return {axis: _calculate_metric_stats(_axis_values(samples, axis)) for axis in AXES}


def analyze_device_measurements(
    db: Session,
    device_id: int,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
) -> dict[str, Any]:
    device = db.get(Device, device_id)
    if device is None:
        raise ValueError("Device not found")

    samples = _fetch_measurements(db, device_id=device_id, date_from=date_from, date_to=date_to)
    return {
        "device_id": device.id,
        "user_id": device.user_id,
        "statistics": calculate_axis_statistics(samples),
    }


def analyze_user_measurements(
    db: Session,
    user_id: int,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
) -> dict[str, Any]:
    user = db.get(User, user_id)
    if user is None:
        raise ValueError("User not found")

    devices = db.scalars(select(Device).where(Device.user_id == user_id).order_by(Device.id)).all()
    device_results = [
        analyze_device_measurements(db, device.id, date_from=date_from, date_to=date_to)
        for device in devices
    ]
    all_samples = _fetch_measurements(db, user_id=user_id, date_from=date_from, date_to=date_to)
    return {
        "user_id": user.id,
        "aggregate": calculate_axis_statistics(all_samples),
        "devices": device_results,
    }


def _axis_values(samples: Sequence[Mapping[str, float] | Any], axis: str) -> list[float]:
    return [float(sample[axis] if isinstance(sample, Mapping) else getattr(sample, axis)) for sample in samples]


def _calculate_metric_stats(values: Iterable[float]) -> MetricStats:
    values_list = list(values)
    if not values_list:
        return {"min": None, "max": None, "count": 0, "sum": 0.0, "median": None}
    return {
        "min": min(values_list),
        "max": max(values_list),
        "count": len(values_list),
        "sum": sum(values_list),
        "median": median(values_list),
    }


def _fetch_measurements(
    db: Session,
    *,
    device_id: int | None = None,
    user_id: int | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
) -> list[Measurement]:
    statement: Select[tuple[Measurement]] = select(Measurement)
    if user_id is not None:
        statement = statement.join(Device).where(Device.user_id == user_id)
    if device_id is not None:
        statement = statement.where(Measurement.device_id == device_id)
    if date_from is not None:
        statement = statement.where(Measurement.created_at >= date_from)
    if date_to is not None:
        statement = statement.where(Measurement.created_at <= date_to)
    statement = statement.order_by(Measurement.created_at, Measurement.id)
    return list(db.scalars(statement).all())
