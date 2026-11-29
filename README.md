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


## Alert Monitoring

The platform automatically evaluates incoming sensor readings against configurable temperature and humidity thresholds.

### Alert severity levels

- **LOW** – Reading is outside the normal operating range.
- **MEDIUM** – Reading exceeds the medium threshold.
- **HIGH** – Reading exceeds the high threshold.

Thresholds are currently illustrative and can be customised in `backend/app/alert_rules.py`.

### Alert API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/alerts` | Retrieve alerts |
| GET | `/alerts/{alert_id}` | Retrieve a specific alert |
| PATCH | `/alerts/{alert_id}/resolve` | Resolve an alert |

### Alert filtering

The alerts endpoint supports filtering by:

- `sensor_id`
- `severity`
- `status`
- `limit` and `offset` for pagination

Example:

`GET /alerts?severity=HIGH&status=ACTIVE`

### Automatic alert generation

Whenever a sensor reading is submitted, the platform:

1. Validates the incoming reading.
2. Stores the reading in PostgreSQL.
3. Evaluates temperature and humidity thresholds.
4. Creates database records for any triggered alerts.
5. Returns the saved sensor reading.


## Running with Docker

The application can be launched using Docker Compose.

### Prerequisites
- Docker Desktop
- Docker Compose

### Start all services

```bash
docker compose up -d --build
```

### Services

- PostgreSQL database: port 5432
- FastAPI backend: http://localhost:8000
- Swagger documentation: http://localhost:8000/docs
- Sensor simulator: runs automatically in the background

### View logs

```bash
docker compose logs -f
```

### Stop services

```bash
docker compose down
```

The PostgreSQL data is stored in a persistent Docker volume.


## Continuous Integration (CI)

This project uses GitHub Actions to automatically run backend tests.

### Workflow triggers

- Every push to the repository.
- Every pull request.

### CI pipeline

1. Checks out the repository.
2. Sets up Python 3.12.
3. Installs backend dependencies.
4. Runs the pytest test suite.

### Testing

Run the tests locally:

```bash
cd backend
../.venv/bin/python -m pytest -v
```

The CI pipeline uses an isolated SQLite test database, so a separate PostgreSQL service is not required for the automated test suite.

Workflow configuration:

`.github/workflows/tests.yml`


## Frontend Dashboard

The project includes a React and TypeScript dashboard built with Vite.

### Dashboard Features

- Overview of registered sensors
- Sensor selection and historical readings
- Temperature and humidity trend charts
- Recent sensor alerts and severity indicators
- Automatic data refresh every 5 seconds
- Responsive desktop, tablet and mobile layout

### Frontend Technologies

- React
- TypeScript
- Vite
- Recharts
- Axios
- Lucide React

### Running the Frontend Locally

Navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Open the dashboard:

http://localhost:5173/

The FastAPI backend must also be running at:

http://localhost:8000/

## Running the Complete Platform with Docker

From the project root:

```bash
docker compose up --build -d
```

This starts the PostgreSQL database, FastAPI backend and sensor simulator.

The API documentation is available at:

http://localhost:8000/docs

To stop the services:

```bash
docker compose down
```

## Running Tests

From the backend directory:

```bash
../.venv/bin/python -m pytest -v
```

## Building the Frontend

From the frontend directory:

```bash
npm run build
```



## Dashboard Screenshots

### Dashboard Overview

![Dashboard Overview](screenshots/1.png)

### Sensor Readings and Monitoring

![Sensor Readings and Monitoring](screenshots/2.png)

