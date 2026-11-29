# sensor-data-monitoring-platform
Full-stack sensor data monitoring platform using Python, FastAPI, PostgreSQL and React
## Sensor Monitoring API

The platform provides REST API endpoints for retrieving and monitoring sensor readings.

### Available endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check API health |
| POST | `/sensors/readings` | Submit a sensor reading |
| GET | `/sensors` | List registered sensors |
| GET | `/sensors/readings` | Retrieve sensor readings |
| GET | `/sensors/{sensor_id}/latest` | Retrieve the latest reading |
| GET | `/sensors/{sensor_id}/stats` | Retrieve sensor statistics |

### Filtering and pagination

Readings can be filtered by sensor ID and retrieved using pagination.

Example:

`GET /sensors/readings?sensor_id=SENSOR_001&limit=10&offset=0`

### Sensor statistics

The statistics endpoint provides:

- Total number of readings
- Minimum temperature
- Maximum temperature
- Average temperature
- Minimum humidity
- Maximum humidity
- Average humidity

### Automated testing

Run the automated test suite from the backend directory:

```bash
../.venv/bin/python -m pytest -v
```

The test suite uses an isolated in-memory SQLite database to avoid modifying the development PostgreSQL database.