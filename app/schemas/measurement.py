from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MeasurementCreate(BaseModel):
    x: float
    y: float
    z: float


class MeasurementRead(BaseModel):
    id: int
    device_id: int
    x: float
    y: float
    z: float
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
