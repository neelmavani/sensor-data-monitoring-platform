
TEMPERATURE_THRESHOLDS = {
    "low": {"minimum": 5, "maximum": 35},
    "medium": {"minimum": 0, "maximum": 40},
    "high": {"minimum": -5, "maximum": 45},
}

HUMIDITY_THRESHOLDS = {
    "low": {"minimum": 20, "maximum": 80},
    "medium": {"minimum": 10, "maximum": 90},
    "high": {"minimum": 5, "maximum": 95},
}


def evaluate_value(value: float, thresholds: dict) -> str | None:
    for severity in ("high", "medium", "low"):
        minimum = thresholds[severity]["minimum"]
        maximum = thresholds[severity]["maximum"]

        if value < minimum or value > maximum:
            return severity.upper()

    return None


def evaluate_reading(reading: dict) -> list[dict]:
    alerts = []

    temperature = reading["temperature"]
    humidity = reading["humidity"]

    temperature_severity = evaluate_value(
        temperature, TEMPERATURE_THRESHOLDS
    )

    if temperature_severity:
        alerts.append({
            "alert_type": "TEMPERATURE",
            "severity": temperature_severity,
            "message": f"Temperature outside normal range: {temperature}°C"
        })

    humidity_severity = evaluate_value(
        humidity, HUMIDITY_THRESHOLDS
    )

    if humidity_severity:
        alerts.append({
            "alert_type": "HUMIDITY",
            "severity": humidity_severity,
            "message": f"Humidity outside normal range: {humidity}%"
        })

    return alerts
