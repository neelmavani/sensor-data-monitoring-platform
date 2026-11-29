
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import SensorReadingDB
from app.schemas import SensorReading, SensorReadingResponse

app = FastAPI(
    title="Sensor Data Monitoring Platform",
    description="A platform for collecting and monitoring sensor data.",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to the Sensor Data Monitoring Platform"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.post(
    "/sensors/readings",
    response_model=SensorReadingResponse,
    status_code=201
)
def create_sensor_reading(
    reading: SensorReading,
    db: Session = Depends(get_db)
):
    db_reading = SensorReadingDB(
        sensor_id=reading.sensor_id,
        temperature=reading.temperature,
        humidity=reading.humidity
    )

    db.add(db_reading)
    db.commit()
    db.refresh(db_reading)

    return db_reading


# 1. List all registered sensors
@app.get("/sensors")
def get_sensors(db: Session = Depends(get_db)):
    sensors = (
        db.query(SensorReadingDB.sensor_id)
        .distinct()
        .order_by(SensorReadingDB.sensor_id)
        .all()
    )

    return {
        "sensors": [sensor[0] for sensor in sensors],
        "total_sensors": len(sensors)
    }


# 2. Retrieve readings with optional filtering and pagination
@app.get(
    "/sensors/readings",
    response_model=list[SensorReadingResponse]
)
def get_sensor_readings(
    sensor_id: str | None = None,
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    query = db.query(SensorReadingDB)

    if sensor_id:
        query = query.filter(
            SensorReadingDB.sensor_id == sensor_id
        )

    return (
        query
        .order_by(SensorReadingDB.timestamp.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


# 3. Retrieve the latest reading for a particular sensor
@app.get(
    "/sensors/{sensor_id}/latest",
    response_model=SensorReadingResponse
)
def get_latest_sensor_reading(
    sensor_id: str,
    db: Session = Depends(get_db)
):
    reading = (
        db.query(SensorReadingDB)
        .filter(SensorReadingDB.sensor_id == sensor_id)
        .order_by(SensorReadingDB.timestamp.desc())
        .first()
    )

    if reading is None:
        raise HTTPException(
            status_code=404,
            detail=f"No readings found for sensor {sensor_id}"
        )

    return reading


# 4. Calculate sensor statistics
@app.get("/sensors/{sensor_id}/stats")
def get_sensor_statistics(
    sensor_id: str,
    db: Session = Depends(get_db)
):
    stats = (
        db.query(
            func.count(SensorReadingDB.id).label("total_readings"),
            func.min(SensorReadingDB.temperature).label("min_temperature"),
            func.max(SensorReadingDB.temperature).label("max_temperature"),
            func.avg(SensorReadingDB.temperature).label("avg_temperature"),
            func.min(SensorReadingDB.humidity).label("min_humidity"),
            func.max(SensorReadingDB.humidity).label("max_humidity"),
            func.avg(SensorReadingDB.humidity).label("avg_humidity")
        )
        .filter(SensorReadingDB.sensor_id == sensor_id)
        .first()
    )

    if stats.total_readings == 0:
        raise HTTPException(
            status_code=404,
            detail=f"No readings found for sensor {sensor_id}"
        )

    return {
        "sensor_id": sensor_id,
        "total_readings": stats.total_readings,
        "temperature": {
            "minimum": round(stats.min_temperature, 2),
            "maximum": round(stats.max_temperature, 2),
            "average": round(stats.avg_temperature, 2)
        },
        "humidity": {
            "minimum": round(stats.min_humidity, 2),
            "maximum": round(stats.max_humidity, 2),
            "average": round(stats.avg_humidity, 2)
        }
    }
