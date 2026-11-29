
import random
import time

import requests
import os

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000/sensors/readings"
)

SENSOR_IDS = [
    "SENSOR_001",
    "SENSOR_002",
    "SENSOR_003",
]

INTERVAL_SECONDS = 2


def generate_reading(sensor_id: str) -> dict:
    """Generate a simulated temperature and humidity reading."""

    temperature = round(random.uniform(18.0, 32.0), 2)
    humidity = round(random.uniform(30.0, 75.0), 2)

    return {
        "sensor_id": sensor_id,
        "temperature": temperature,
        "humidity": humidity,
    }


def send_reading(reading: dict) -> None:
    """Send a sensor reading to the FastAPI backend."""

    try:
        response = requests.post(
            API_URL,
            json=reading,
            timeout=5,
        )

        response.raise_for_status()

        saved_reading = response.json()

        print(
            f"SUCCESS | Sensor: {saved_reading['sensor_id']} | "
            f"Temperature: {saved_reading['temperature']}°C | "
            f"Humidity: {saved_reading['humidity']}% | "
            f"Database ID: {saved_reading['id']}"
        )

    except requests.exceptions.RequestException as error:
        print(f"ERROR | Could not send reading: {error}")


def run_simulator() -> None:
    """Continuously simulate readings from multiple sensors."""

    print("Starting sensor simulator...")
    print(f"Sending readings every {INTERVAL_SECONDS} seconds.")
    print("Press CTRL+C to stop.\n")

    try:
        while True:
            for sensor_id in SENSOR_IDS:
                reading = generate_reading(sensor_id)
                send_reading(reading)

            time.sleep(INTERVAL_SECONDS)

    except KeyboardInterrupt:
        print("\nSensor simulator stopped.")


if __name__ == "__main__":
    run_simulator()
