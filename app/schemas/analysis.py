from typing import Any, Literal

from pydantic import BaseModel


class AnalysisTaskAccepted(BaseModel):
    task_id: str
    status: Literal["pending"]


class AnalysisTaskStatus(BaseModel):
    task_id: str
    status: str
    result: dict[str, Any] | None = None
    error: str | None = None
