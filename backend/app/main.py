from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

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


@app.get(
    "/sensors/readings",
    response_model=list[SensorReadingResponse]
)
def get_sensor_readings(db: Session = Depends(get_db)):
    return (
        db.query(SensorReadingDB)
        .order_by(SensorReadingDB.timestamp.desc())
        .all()
    )