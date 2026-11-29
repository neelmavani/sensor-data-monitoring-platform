from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String

from app.database import Base

from sqlalchemy import ForeignKey


class SensorReadingDB(Base):

    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, index=True)

    sensor_id = Column(
        String(50),
        nullable=False,
        index=True
    )

    temperature = Column(
        Float,
        nullable=False
    )

    humidity = Column(
        Float,
        nullable=False
    )

    timestamp = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )


class SensorAlertDB(Base):

    __tablename__ = "sensor_alerts"

    id = Column(Integer, primary_key=True, index=True)

    reading_id = Column(
        Integer,
        ForeignKey("sensor_readings.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    alert_type = Column(
        String(50),
        nullable=False
    )

    severity = Column(
        String(20),
        nullable=False,
        index=True
    )

    message = Column(
        String(255),
        nullable=False
    )

    status = Column(
        String(20),
        default="ACTIVE",
        nullable=False,
        index=True
    )

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
