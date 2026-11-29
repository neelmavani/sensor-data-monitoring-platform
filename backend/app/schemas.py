from datetime import datetime, timezone

from pydantic import BaseModel, Field


class SensorReading(BaseModel):

    sensor_id: str = Field(
        min_length=3,
        max_length=50
    )

    temperature: float = Field(
        ge=-50,
        le=100
    )

    humidity: float = Field(
        ge=0,
        le=100
    )


class SensorReadingResponse(SensorReading):

    id: int

    timestamp: datetime

    model_config = {
        "from_attributes": True
    }

class SensorAlertResponse(BaseModel):
    id: int
    reading_id: int
    sensor_id: str
    alert_type: str
    severity: str
    message: str
    status: str
    created_at: datetime