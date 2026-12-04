# SENTINEL TWIN

**Defense Systems Reliability & AI Digital Twin**  
A software-only, synthetic-data prototype for asset health monitoring, test traceability, anomaly detection, and maintenance decision support.

> Scope note: ESTU (Electronic Systems Test Unit) and all component names/data in this repository are fictional. The project is not connected to, calibrated against, or validated for any real defense platform.

## Phase 01 scope
- Register a fictional asset and its components.
- Generate reproducible synthetic telemetry.
- Store assets, components, sensor readings, tests, and maintenance records in PostgreSQL.
- Expose a small FastAPI service.

## Stack
- Python 3.12, FastAPI, SQLAlchemy
- PostgreSQL 16
- Pandas, NumPy
- Docker Compose

## Quick start
1. Copy `.env.example` to `.env`.
2. Start PostgreSQL: `docker compose up -d db`
3. Create a virtual environment and install dependencies:
   `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
4. Create the schema: `psql "$PG_DSN" -f database/schema.sql`
5. Export local variables with `set -a && source .env && set +a`, then seed fictional records: `python scripts/generate_synthetic_data.py`
6. Start the API: `uvicorn backend.app.main:app --reload`
7. Open `http://127.0.0.1:8000/docs`.

## Initial fictional asset
`ESTU-001` — Electronic Systems Test Unit
- PSU-001: Power Supply Unit
- COOL-001: Cooling Unit
- PROC-001: Processing Unit
- MON-001: Sensor Monitoring Unit

## Repository map
- `backend/app/`: FastAPI application
- `database/`: SQL schema
- `scripts/`: reproducible synthetic data generator
- `docs/`: requirements and architecture notes

## Planned phases
1. Foundation and data model
2. Data pipeline and validation
3. Anomaly detection and model evaluation
4. Digital-twin state engine
5. Web UI and 3D visualization
6. Scenario simulation, integration, and documentation
