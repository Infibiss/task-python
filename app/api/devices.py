from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Device, Measurement, User
from app.schemas.device import DeviceCreate, DeviceRead
from app.schemas.measurement import MeasurementCreate, MeasurementRead

router = APIRouter(tags=["devices"])


@router.post("/devices", response_model=DeviceRead, status_code=status.HTTP_201_CREATED)
def create_device(payload: DeviceCreate, db: Session = Depends(get_db)) -> Device:
    if db.get(User, payload.user_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    device = Device(user_id=payload.user_id, name=payload.name)
    db.add(device)
    db.commit()
    db.refresh(device)
    return device


@router.post(
    "/devices/{device_id}/measurements",
    response_model=MeasurementRead,
    status_code=status.HTTP_201_CREATED,
)
def create_measurement(
    device_id: int,
    payload: MeasurementCreate,
    db: Session = Depends(get_db),
) -> Measurement:
    if db.get(Device, device_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")

    measurement = Measurement(device_id=device_id, x=payload.x, y=payload.y, z=payload.z)
    db.add(measurement)
    db.commit()
    db.refresh(measurement)
    return measurement
