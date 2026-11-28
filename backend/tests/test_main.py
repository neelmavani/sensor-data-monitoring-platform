from fastapi.testclient import TestClient
from app.main import app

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

    assert response.status_code == 200
    assert response.json()["sensor_id"] == "SENSOR_001"
    assert response.json()["temperature"] == 24.5
    assert response.json()["humidity"] == 58.2
    assert "timestamp" in response.json()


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