# SENTINEL TWIN
### Synthetic Digital Twin & Predictive Maintenance Prototype

SENTINEL TWIN is a software-based digital twin prototype designed to explore equipment reliability monitoring, sensor data analysis, anomaly detection, and predictive maintenance workflows.

The project simulates a fictional electronic systems test unit and its components using synthetic telemetry data. It combines a Python-based backend, machine learning techniques, and an interactive web dashboard to visualize equipment health indicators and monitor potential anomalies.

**Live Demo:** https://sentinel-twin-frontend.onrender.com

---

## Project Overview

SENTINEL TWIN provides an interactive environment for monitoring a fictional equipment asset and its individual components.

The prototype includes:

- Real-time-style sensor data monitoring
- Component health score calculation
- Machine learning-based anomaly detection
- Sensor trend visualization
- Alarm monitoring and status management
- Historical data analysis
- 3D asset visualization

All measurements and equipment data are synthetically generated for demonstration and research purposes. They do not represent real equipment measurements or validated operational performance.

## Screenshots

### 1. Digital Twin – 3D Asset Visualization

![SENTINEL TWIN 3D Asset](docs/screenshots/01-dashboard-3d-asset.png)

### 2. Component Health Status

![Component Health Status](docs/screenshots/02-component-health-status.png)

### 3. Sensor Trend Monitoring

![Sensor Trend Monitoring](docs/screenshots/03-sensor-trends-overview.png)

![Sensor Trend Details](docs/screenshots/04-sensor-trends-details.png)

### 4. Alarm Overview

![Alarm Overview](docs/screenshots/05-alarm-overview.png)

### 5. Latest Critical Alert

![Latest Critical Alert](docs/screenshots/06-latest-critical-alert.png)

### 6. Anomaly Event History

![Anomaly Event History](docs/screenshots/07-anomaly-event-history.png)



## System Architecture

The project consists of three main layers:

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React, TypeScript, Vite | Interactive dashboard and 3D visualization |
| Backend | Python, FastAPI | API services, data processing and application logic |
| Database | PostgreSQL, Neon | Persistent storage of equipment and sensor data |

Additional technologies:

- Pandas and NumPy
- Scikit-learn (Isolation Forest)
- Three.js, React Three Fiber and Drei
- Recharts
- Docker

### System Architecture Diagram

```mermaid
flowchart TB
    subgraph Frontend["Frontend — Render"]
        UI["React + TypeScript Dashboard"]
        VIZ["3D Visualization"]
        CHARTS["Sensor Trend Charts"]
    end

    subgraph Backend["Backend — Render"]
        API["FastAPI REST API"]
        AI["Anomaly Detection<br/>Isolation Forest"]
        HEALTH["Component Health Scoring"]
    end

    subgraph Database["Database — Neon PostgreSQL"]
        ASSETS["Assets & Components"]
        SENSORS["Sensor Readings"]
        ANOMALIES["Anomaly Results"]
        ALARMS["Alarm Status"]
    end

    UI --> VIZ
    UI --> CHARTS
    UI <-->|"REST API / JSON"| API

    API --> AI
    API --> HEALTH

    API <-->|"SQL Queries"| ASSETS
    API <-->|"SQL Queries"| SENSORS
    API <-->|"SQL Queries"| ANOMALIES
    API <-->|"SQL Queries"| ALARMS
```


## Key Features

### 1. Digital Twin Visualization
A 3D representation of the fictional equipment asset and its components.

### 2. Sensor Monitoring
Visualization of sensor measurements, including voltage, current and temperature.

### 3. Anomaly Detection
Isolation Forest-based anomaly detection using synthetic sensor readings.

### 4. Component Health Scoring
A prototype health scoring approach based on anomaly frequency, severity and trend indicators.

### 5. Alarm Management
An interactive alarm workflow supporting:

- New
- Acknowledged
- Resolved

### 6. Historical Data Analysis
Access to historical sensor readings and anomaly records through API endpoints and dashboard visualizations.

## Simulated Asset

**Asset ID:** ESTU-001  
**Asset Name:** Electronic Systems Test Unit

Simulated components:

- PSU-001 – Power Supply Unit
- COOL-001 – Cooling Unit
- PROC-001 – Processing Unit
- MON-001 – Sensor Monitoring Unit

## API Endpoints

| Endpoint | Description |
|---|---|
| `/health` | Backend and database health check |
| `/api/v1/assets` | Asset information |
| `/api/v1/health-scores` | Component health scores |
| `/api/v1/anomalies` | Anomaly records |
| `/api/v1/anomalies/summary` | Anomaly summary |
| `/api/v1/anomalies/history` | Historical anomaly data |
| `/api/v1/alarms` | Alarm records |
| `/api/v1/sensor-history` | Historical sensor measurements |

Interactive API documentation is available at:

`https://sentinel-twin-api-3p2m.onrender.com/docs`

## Project Structure

```text
sentinel_twin/
├── ai/
├── backend/
│   └── app/
├── database/
├── frontend/
│   ├── src/
│   └── public/
├── models/
├── scripts/
├── blender/
├── requirements.txt
├── docker-compose.yml
└── README.md
```

## Deployment

The application is deployed using:

- **Frontend:** Render Static Site
- **Backend:** Render Web Service
- **Database:** Neon PostgreSQL

The frontend communicates with the FastAPI backend through REST API endpoints.

## Future Development

- Advanced predictive maintenance models
- More comprehensive component-level analytics
- Expanded digital twin simulations
- Maintenance planning and reporting
- Enhanced 3D interaction and visualization

## Disclaimer

SENTINEL TWIN is an experimental software prototype developed for learning, demonstration, and research purposes. It uses synthetic data and fictional equipment. Health scores and anomaly results are indicative prototype outputs, not validated failure probabilities or operational recommendations.
