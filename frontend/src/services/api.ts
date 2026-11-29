
import axios from "axios";

const API_BASE_URL = "http://localhost:8000";

export const api = axios.create({
  baseURL: API_BASE_URL,
});

export interface Sensor {
  sensor_id: string;
}

export interface SensorReading {
  id: number;
  sensor_id: string;
  temperature: number;
  humidity: number;
  timestamp: string;
}
export interface SensorAlert {
  id: number;
  reading_id: number;
  sensor_id: string;
  alert_type: string;
  severity: string;
  message: string;
  status: string;
  created_at: string;
}

export async function getSensors(): Promise<Sensor[]> {
  const response = await api.get("/sensors");
  return response.data.sensors.map((sensorId: string) => ({
    sensor_id: sensorId,
  }));
}

export async function getSensorReadings(
  sensorId: string,
  limit = 50
): Promise<SensorReading[]> {
  const response = await api.get("/sensors/readings", {
    params: {
      sensor_id: sensorId,
      limit,
    },
  });

  return response.data;
}

export async function getAlerts(): Promise<SensorAlert[]> {
  const response = await api.get("/alerts", {
    params: {
      limit: 10,
      offset: 0,
    },
  });

  return response.data;
}