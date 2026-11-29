from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import SensorReadingDB, SensorAlertDB
from app.schemas import SensorReading, SensorReadingResponse, SensorAlertResponse

app = FastAPI(
    title="Sensor Data Monitoring Platform",
    description="A platform for collecting and monitoring sensor data.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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

    try:
        db.add(db_reading)
        db.flush()

        from app.alert_rules import evaluate_reading

        alerts = evaluate_reading({
            "temperature": reading.temperature,
            "humidity": reading.humidity
        })

        for alert in alerts:
            db_alert = SensorAlertDB(
                reading_id=db_reading.id,
                alert_type=alert["alert_type"],
                severity=alert["severity"],
                message=alert["message"]
            )
            db.add(db_alert)

        db.commit()
        db.refresh(db_reading)

        return db_reading

    except Exception:
        db.rollback()
        raise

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
        query.order_by(SensorReadingDB.timestamp.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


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


@app.get("/sensors/{sensor_id}/stats")
def get_sensor_statistics(
    sensor_id: str,
    db: Session = Depends(get_db)
):
    stats = db.query(
        func.count(SensorReadingDB.id).label("total_readings"),
        func.min(SensorReadingDB.temperature).label("min_temperature"),
        func.max(SensorReadingDB.temperature).label("max_temperature"),
        func.avg(SensorReadingDB.temperature).label("avg_temperature"),
        func.min(SensorReadingDB.humidity).label("min_humidity"),
        func.max(SensorReadingDB.humidity).label("max_humidity"),
        func.avg(SensorReadingDB.humidity).label("avg_humidity")
    ).filter(
        SensorReadingDB.sensor_id == sensor_id
    ).first()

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



@app.get("/alerts", response_model=list[SensorAlertResponse])
def get_alerts(
    sensor_id: str | None = None,
    severity: str | None = None,
    status: str | None = None,
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    query = db.query(SensorAlertDB, SensorReadingDB.sensor_id).join(
        SensorReadingDB,
        SensorAlertDB.reading_id == SensorReadingDB.id
    )

    if sensor_id:
        query = query.filter(SensorReadingDB.sensor_id == sensor_id)

    if severity:
        query = query.filter(SensorAlertDB.severity == severity.upper())

    if status:
        query = query.filter(SensorAlertDB.status == status.upper())

    results = query.order_by(
        SensorAlertDB.created_at.desc()
    ).offset(offset).limit(limit).all()

    return [
        {
            "id": alert.id,
            "reading_id": alert.reading_id,
            "sensor_id": reading_sensor_id,
            "alert_type": alert.alert_type,
            "severity": alert.severity,
            "message": alert.message,
            "status": alert.status,
            "created_at": alert.created_at
        }
        for alert, reading_sensor_id in results
    ]


@app.get("/alerts/{alert_id}", response_model=SensorAlertResponse)
def get_alert(alert_id: int, db: Session = Depends(get_db)):
    result = db.query(
        SensorAlertDB,
        SensorReadingDB.sensor_id
    ).join(
        SensorReadingDB,
        SensorAlertDB.reading_id == SensorReadingDB.id
    ).filter(
        SensorAlertDB.id == alert_id
    ).first()

    if result is None:
        raise HTTPException(status_code=404, detail="Alert not found")

    alert, sensor_id = result

    return {
        "id": alert.id,
        "reading_id": alert.reading_id,
        "sensor_id": sensor_id,
        "alert_type": alert.alert_type,
        "severity": alert.severity,
        "message": alert.message,
        "status": alert.status,
        "created_at": alert.created_at
    }


@app.patch("/alerts/{alert_id}/resolve")
def resolve_alert(alert_id: int, db: Session = Depends(get_db)):
    alert = db.query(SensorAlertDB).filter(
        SensorAlertDB.id == alert_id
    ).first()

    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found")

    alert.status = "RESOLVED"
    db.commit()
    db.refresh(alert)

    return {
        "message": "Alert successfully resolved",
        "alert_id": alert.id,
        "status": alert.status
    }
