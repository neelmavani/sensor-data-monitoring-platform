import {
  Activity,
  Bell,
  LayoutDashboard,
  Radio,
  Thermometer,
  Droplets,
  AlertTriangle,
  Settings,
} from "lucide-react";

import "./App.css";
import SensorCharts from "./components/SensorCharts";

import { useEffect, useState } from "react";
import {
  getSensors,
  getSensorReadings,
  getAlerts,
  type Sensor,
  type SensorReading,
  type SensorAlert,
} from "./services/api";


function getReadingSeverity(reading: SensorReading): string {
  const temperature = reading.temperature;
  const humidity = reading.humidity;

  if (
    temperature < -5 ||
    temperature > 45 ||
    humidity < 5 ||
    humidity > 95
  ) {
    return "HIGH";
  }

  if (
    temperature < 0 ||
    temperature > 40 ||
    humidity < 10 ||
    humidity > 90
  ) {
    return "MEDIUM";
  }

  if (
    temperature < 5 ||
    temperature > 35 ||
    humidity < 20 ||
    humidity > 80
  ) {
    return "LOW";
  }

  return "NORMAL";
}

function App() {
  const [sensors, setSensors] = useState<Sensor[]>([]);
  const [selectedSensor, setSelectedSensor] = useState("");
  const [readings, setReadings] = useState<SensorReading[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [alerts, setAlerts] = useState<SensorAlert[]>([]);


  useEffect(() => {
    async function loadAlerts() {
      try {
        const data = await getAlerts();
        setAlerts(data);
      } catch {
        setError("Could not load alerts.");
      }
    }

    loadAlerts();

    const intervalId = setInterval(loadAlerts, 5000);

    return () => clearInterval(intervalId);
  }, []);


  useEffect(() => {
    async function loadSensors() {
      try {
        const data = await getSensors();
        setSensors(data);

        if (data.length > 0) {
          setSelectedSensor(data[0].sensor_id);
        }
      } catch {
        setError("Could not load sensors. Check that the backend is running.");
      } finally {
        setLoading(false);
      }
    }

    loadSensors();
  }, []);


  useEffect(() => {
    if (!selectedSensor) {
      setReadings([]);
      return;
    }

    async function loadReadings() {
      try {
        const data = await getSensorReadings(selectedSensor);
        setReadings(data);
        setError("");
      } catch {
        setError("Could not load readings for this sensor.");
      }
    }

    loadReadings();

    const intervalId = setInterval(loadReadings, 5000);

    return () => clearInterval(intervalId);
  }, [selectedSensor]);


  const totalSensors = sensors.length;

  const totalReadings = readings.length;

  const averageTemperature =
    readings.length > 0
      ? (
        readings.reduce((total, reading) => total + reading.temperature, 0) /
        readings.length
      ).toFixed(1)
      : "0.0";

  const averageHumidity =
    readings.length > 0
      ? (
        readings.reduce((total, reading) => total + reading.humidity, 0) /
        readings.length
      ).toFixed(1)
      : "0.0";

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <Activity size={26} />
          <span>SensorMonitor</span>
        </div>

        <p className="nav-label">MENU</p>

        <nav>
          <a className="nav-item active" href="#">
            <LayoutDashboard size={19} />
            Dashboard
          </a>
          <a className="nav-item" href="#sensors">
            <Radio size={19} />
            Sensors
          </a>
          <a className="nav-item" href="#alerts">
            <Bell size={19} />
            Alerts
          </a>
          <a className="nav-item" href="#settings">
            <Settings size={19} />
            Settings
          </a>
        </nav>

        <div className="sidebar-footer">
          <div className="connection-dot" />
          API monitoring dashboard
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <h1>Dashboard</h1>
            <p>Monitor your sensor network in real time.</p>
          </div>

          <div className="topbar-right">
            <span className="system-status">
              <span className="connection-dot" />
              System online
            </span>
            <button className="icon-button" aria-label="Notifications">
              <Bell size={20} />
            </button>
          </div>
        </header>

        <section className="overview">
          <div className="section-heading">
            <div>
              <h2>Overview</h2>
              <p>Current system summary</p>
            </div>
          </div>

          <div className="stats-grid">
            <StatCard
              title="Total Sensors"
              value={String(totalSensors)}
              subtitle="Registered sensors"
              icon={<Radio />}
            />

            <StatCard
              title="Readings Loaded"
              value={String(totalReadings)}
              subtitle="Selected sensor · latest 50"
              icon={<Activity />}
            />

            <StatCard
              title="Avg Temperature"
              value={`${averageTemperature}°C`}
              subtitle="Selected sensor"
              icon={<Thermometer />}
            />

            <StatCard
              title="Avg Humidity"
              value={`${averageHumidity}%`}
              subtitle="Selected sensor"
              icon={<Droplets />}
            />
          </div>
        </section>

        <section className="panel" id="sensors">
          <div className="panel-heading">
            <div>
              <h2>Sensor Readings</h2>
              <p>Live data retrieved from your backend</p>
            </div>

            <select
              value={selectedSensor}
              onChange={(event) => setSelectedSensor(event.target.value)}
              disabled={sensors.length === 0}
            >
              {sensors.map((sensor) => (
                <option key={sensor.sensor_id} value={sensor.sensor_id}>
                  {sensor.sensor_id}
                </option>
              ))}
            </select>
          </div>

          {loading && <p>Loading sensors...</p>}
          {error && <p className="error-message">{error}</p>}

          {!loading && !error && (
            <div className="table-wrapper">
              <table>
                <thead>
                  <tr>
                    <th>Reading ID</th>
                    <th>Temperature</th>
                    <th>Humidity</th>
                    <th>Status</th>
                    <th>Timestamp</th>
                  </tr>
                </thead>

                <tbody>
                  {readings.map((reading) => (
                    <tr key={reading.id}>
                      <td>{reading.id}</td>
                      <td>{reading.temperature}°C</td>
                      <td>{reading.humidity}%</td>
                      <td>
                        <span
                          className={`severity-badge ${getReadingSeverity(reading).toLowerCase()}`}
                        >
                          {getReadingSeverity(reading)}
                        </span>
                      </td>
                      <td>{new Date(reading.timestamp).toLocaleString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>

              {readings.length === 0 && (
                <p>No readings found for this sensor.</p>
              )}
            </div>
          )}
        </section>


        <section className="charts-section">
          <SensorCharts readings={readings} />
        </section>

        <section className="bottom-grid">
          <div className="panel" id="alerts">
            <div className="panel-heading">
              <div>
                <h2>Recent Alerts</h2>
                <p>Latest notifications from your sensors</p>
              </div>
              <AlertTriangle size={20} />
            </div>

            {alerts.length === 0 ? (
              <p>No alerts available.</p>
            ) : (
              alerts.map((alert) => (
                <div className="alert-item" key={alert.id}>
                  <span
                    className={`alert-indicator ${alert.severity.toLowerCase()}`}
                  />
                  <div>
                    <strong>{alert.message}</strong>
                    <p>
                      {alert.sensor_id} · {alert.severity} · {alert.status}
                    </p>
                    <small>
                      {new Date(alert.created_at).toLocaleString()}
                    </small>
                  </div>
                </div>
              ))
            )}
          </div>
        </section>


        <footer className="footer">
          Sensor Data Monitoring Platform · Built with React and FastAPI
        </footer>
      </main>
    </div>

  );
}

function StatCard({
  title,
  value,
  subtitle,
  icon,
}: {
  title: string;
  value: string;
  subtitle: string;
  icon: React.ReactNode;
}) {
  return (
    <div className="stat-card">
      <div className="stat-top">
        <span>{title}</span>
        <div className="stat-icon">{icon}</div>
      </div>
      <strong className="stat-value">{value}</strong>
      <p>{subtitle}</p>
    </div>
  );
}

export default App;
