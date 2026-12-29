from pydantic import BaseModel, HttpUrl, Field, ConfigDict
from typing import Literal
from datetime import datetime


class EndpointCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    url: HttpUrl
    method: Literal["GET", "HEAD"] = "GET"


class EndpointResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    url: str
    method: str
    is_active: bool
    created_at: datetime

from pydantic import field_validator
from datetime import timezone


class MonitoringResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    endpoint_id: int
    status_code: int | None
    response_time: float | None
    is_available: bool
    error_message: str | None
    checked_at: datetime

    @field_validator("checked_at")
    @classmethod
    def ensure_timezone(cls, value):
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value


class EndpointStateUpdate(BaseModel):
    is_active: bool
