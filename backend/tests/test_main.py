
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db


# Create a separate in-memory database for testing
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


# Override the production database dependency
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


# Reset the test database before every test
@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    yield


def create_reading(sensor_id, temperature, humidity):
    return client.post(
        "/sensors/readings",
        json={
            "sensor_id": sensor_id,
            "temperature": temperature,
            "humidity": humidity
        }
    )


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_sensor_reading():
    response = create_reading("SENSOR_001", 24.5, 58.2)

    assert response.status_code == 201
    assert response.json()["sensor_id"] == "SENSOR_001"


def test_get_sensors():
    create_reading("SENSOR_001", 24.5, 58.2)
    create_reading("SENSOR_002", 22.0, 60.0)

    response = client.get("/sensors")

    assert response.status_code == 200
    assert response.json()["total_sensors"] == 2
    assert response.json()["sensors"] == [
        "SENSOR_001",
        "SENSOR_002"
    ]


def test_get_all_readings():
    create_reading("SENSOR_001", 24.5, 58.2)
    create_reading("SENSOR_002", 22.0, 60.0)

    response = client.get("/sensors/readings")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_filter_readings_by_sensor():
    create_reading("SENSOR_001", 24.5, 58.2)
    create_reading("SENSOR_002", 22.0, 60.0)

    response = client.get(
        "/sensors/readings",
        params={"sensor_id": "SENSOR_001"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["sensor_id"] == "SENSOR_001"


def test_readings_pagination():
    create_reading("SENSOR_001", 24.0, 50.0)
    create_reading("SENSOR_001", 25.0, 55.0)
    create_reading("SENSOR_001", 26.0, 60.0)

    response = client.get(
        "/sensors/readings",
        params={"limit": 2, "offset": 0}
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_latest_reading():
    create_reading("SENSOR_001", 24.0, 50.0)
    create_reading("SENSOR_001", 26.0, 60.0)

    response = client.get("/sensors/SENSOR_001/latest")

    assert response.status_code == 200
    assert response.json()["temperature"] == 26.0


def test_latest_reading_not_found():
    response = client.get("/sensors/UNKNOWN/latest")

    assert response.status_code == 404


def test_sensor_statistics():
    create_reading("SENSOR_001", 20.0, 40.0)
    create_reading("SENSOR_001", 30.0, 60.0)

    response = client.get("/sensors/SENSOR_001/stats")

    assert response.status_code == 200

    data = response.json()

    assert data["total_readings"] == 2
    assert data["temperature"]["minimum"] == 20.0
    assert data["temperature"]["maximum"] == 30.0
    assert data["temperature"]["average"] == 25.0
    assert data["humidity"]["minimum"] == 40.0
    assert data["humidity"]["maximum"] == 60.0
    assert data["humidity"]["average"] == 50.0


def test_sensor_statistics_not_found():
    response = client.get("/sensors/UNKNOWN/stats")

    assert response.status_code == 404

def test_high_temperature_creates_alert():
    response = create_reading(
        "SENSOR_ALERT_001",
        46,
        50
    )

    assert response.status_code == 201

    alerts = client.get("/alerts").json()

    matching_alerts = [
        alert for alert in alerts
        if alert["sensor_id"] == "SENSOR_ALERT_001"
    ]

    assert len(matching_alerts) == 1
    assert matching_alerts[0]["alert_type"] == "TEMPERATURE"
    assert matching_alerts[0]["severity"] == "HIGH"
    assert matching_alerts[0]["status"] == "ACTIVE"


def test_high_humidity_creates_alert():
    response = create_reading(
        "SENSOR_ALERT_002",
        25,
        97
    )

    assert response.status_code == 201

    alerts = client.get("/alerts").json()

    matching_alerts = [
        alert for alert in alerts
        if alert["sensor_id"] == "SENSOR_ALERT_002"
    ]

    assert len(matching_alerts) == 1
    assert matching_alerts[0]["alert_type"] == "HUMIDITY"
    assert matching_alerts[0]["severity"] == "HIGH"


def test_normal_reading_creates_no_alert():
    response = create_reading(
        "SENSOR_NORMAL_001",
        25,
        50
    )

    assert response.status_code == 201

    alerts = client.get("/alerts").json()

    assert alerts == []


def test_get_alert_by_id():
    create_reading("SENSOR_ALERT_003", 46, 50)

    alerts = client.get("/alerts").json()
    alert_id = alerts[0]["id"]

    response = client.get(f"/alerts/{alert_id}")

    assert response.status_code == 200
    assert response.json()["severity"] == "HIGH"


def test_get_nonexistent_alert():
    response = client.get("/alerts/9999")

    assert response.status_code == 404


def test_resolve_alert():
    create_reading("SENSOR_ALERT_004", 46, 50)

    alerts = client.get("/alerts").json()
    alert_id = alerts[0]["id"]

    response = client.patch(
        f"/alerts/{alert_id}/resolve"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "RESOLVED"

    updated_alert = client.get(
        f"/alerts/{alert_id}"
    )

    assert updated_alert.json()["status"] == "RESOLVED"


def test_filter_alerts_by_severity():
    create_reading("SENSOR_ALERT_005", 46, 50)
    create_reading("SENSOR_ALERT_006", 41, 50)

    response = client.get("/alerts?severity=HIGH")

    assert response.status_code == 200

    for alert in response.json():
        assert alert["severity"] == "HIGH"


def test_filter_alerts_by_status():
    create_reading("SENSOR_ALERT_007", 46, 50)

    alerts = client.get("/alerts").json()
    alert_id = alerts[0]["id"]

    client.patch(f"/alerts/{alert_id}/resolve")

    response = client.get("/alerts?status=RESOLVED")

    assert response.status_code == 200

    for alert in response.json():
        assert alert["status"] == "RESOLVED"



def test_ci_failure_demo():
    assert 1 == 2
