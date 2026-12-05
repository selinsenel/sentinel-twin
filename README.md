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

## Database ER Diagram

```mermaid
erDiagram
    ASSETS ||--o{ COMPONENTS : contains
    COMPONENTS ||--o{ SENSOR_READINGS : generates
    COMPONENTS ||--o{ TEST_RUNS : undergoes
    COMPONENTS ||--o{ MAINTENANCE_RECORDS : receives
    COMPONENTS ||--o{ ANOMALY_RESULTS : produces
    ANOMALY_RESULTS ||--o| ALARM_STATUS : has

    ASSETS {
        text asset_id PK
        text asset_name
        text asset_type
        text description
        text lifecycle_status
        timestamptz created_at
    }

    COMPONENTS {
        text component_id PK
        text asset_id FK
        text component_name
        text component_type
        text lifecycle_status
        timestamptz installed_at
        timestamptz created_at
    }

    SENSOR_READINGS {
        bigint reading_id PK
        text component_id FK
        text sensor_type
        double measured_value
        text unit
        text quality_flag
        timestamptz recorded_at
        text source_label
    }

    TEST_RUNS {
        text test_id PK
        text component_id FK
        text test_type
        text test_status
        text summary
        timestamptz executed_at
        text source_label
    }

    MAINTENANCE_RECORDS {
        text maintenance_id PK
        text component_id FK
        text maintenance_type
        text maintenance_status
        text notes
        timestamptz performed_at
        text source_label
    }

    ANOMALY_RESULTS {
        bigint anomaly_id PK
        text component_id FK
        text sensor_type
        double measured_value
        double anomaly_score
        boolean is_anomaly
        timestamptz detected_at
        text model_name
        timestamptz created_at
    }

    ALARM_STATUS {
        bigint alarm_id PK
        bigint anomaly_id FK
        text status
        timestamptz acknowledged_at
        timestamptz resolved_at
        timestamptz updated_at
    }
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
