
FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN pip install --no-cache-dir requests

COPY simulator/ ./simulator/

CMD ["python", "-m", "simulator.sensor_simulator"]
