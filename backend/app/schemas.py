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

    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )