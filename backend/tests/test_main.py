from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app import models


SQLALCHEMY_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False
)


def override_get_db():
    Base.metadata.create_all(bind=test_engine)

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_sensor_reading():
    response = client.post(
        "/sensors/readings",
        json={
            "sensor_id": "SENSOR_001",
            "temperature": 24.5,
            "humidity": 58.2
        }
    )

    assert response.status_code == 201
    assert response.json()["sensor_id"] == "SENSOR_001"
    assert response.json()["temperature"] == 24.5
    assert response.json()["humidity"] == 58.2
    assert response.json()["id"] > 0


def test_get_sensor_readings():
    client.post(
        "/sensors/readings",
        json={
            "sensor_id": "SENSOR_002",
            "temperature": 27.8,
            "humidity": 63.4
        }
    )

    response = client.get("/sensors/readings")

    assert response.status_code == 200
    assert len(response.json()) >= 1


def test_invalid_temperature():
    response = client.post(
        "/sensors/readings",
        json={
            "sensor_id": "SENSOR_001",
            "temperature": 150,
            "humidity": 58.2
        }
    )

    assert response.status_code == 422


def test_invalid_humidity():
    response = client.post(
        "/sensors/readings",
        json={
            "sensor_id": "SENSOR_001",
            "temperature": 24.5,
            "humidity": 120
        }
    )

    assert response.status_code == 422