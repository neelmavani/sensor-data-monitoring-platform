from fastapi import FastAPI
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


@app.post("/sensors/readings", response_model=SensorReadingResponse)
def create_sensor_reading(reading: SensorReading):

    response = SensorReadingResponse(
        id=1,
        **reading.model_dump()
    )

    return response