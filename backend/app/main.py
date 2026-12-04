
"""SENTINEL TWIN - FastAPI backend."""

import os

import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from ai.health_score import load_sensor_data, calculate_component_health


DATABASE_URL = os.getenv(
    "PG_DSN",
    "postgresql://sentinel:change_me_locally@127.0.0.1:5434/sentinel_twin",
)

app = FastAPI(
    title="SENTINEL TWIN API",
    description="AI-powered synthetic equipment reliability and digital twin prototype.",
    version="0.2.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://sentinel-twin-frontend.onrender.com"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_connection():
    """Create a PostgreSQL connection."""
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


@app.get("/health")
def health_check():
    """Check API and database availability."""
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")

        return {
            "status": "ok",
            "database": "connected",
            "project": "SENTINEL TWIN",
            "version": "0.2.0",
        }

    except psycopg.Error as exc:
        print(f"DATABASE ERROR: {type(exc).__name__}: {exc}", flush=True)
        raise HTTPException(
            status_code=503,
            detail="Database connection unavailable.",
        ) from exc


@app.get("/api/v1/assets")
def list_assets():
    """Return registered equipment assets."""
    query = """
        SELECT
            asset_id,
            asset_name,
            asset_type,
            description,
            lifecycle_status,
            created_at
        FROM assets
        ORDER BY asset_id
    """

    try:
        with get_connection() as conn:
            return conn.execute(query).fetchall()

    except psycopg.Error as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve assets.",
        ) from exc


@app.get("/api/v1/anomalies")
def list_anomalies(
    component_id: str | None = None,
    sensor_type: str | None = None,
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
):
    """Return anomaly detection results with optional filters."""

    query = """
        SELECT
            anomaly_id,
            component_id,
            sensor_type,
            measured_value,
            anomaly_score,
            is_anomaly,
            detected_at,
            model_name
        FROM anomaly_results
        WHERE (%s IS NULL OR component_id = %s)
          AND (%s IS NULL OR sensor_type = %s)
        ORDER BY detected_at DESC
        LIMIT %s OFFSET %s
    """

    try:
        with get_connection() as conn:
            return conn.execute(
                query,
                (
                    component_id,
                    component_id,
                    sensor_type,
                    sensor_type,
                    limit,
                    offset,
                ),
            ).fetchall()

    except psycopg.Error as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve anomaly results.",
        ) from exc


@app.get("/api/v1/anomalies/summary")
def anomaly_summary():
    """Return anomaly statistics grouped by component and sensor."""

    query = """
        SELECT
            component_id,
            sensor_type,
            COUNT(*) AS total_records,
            COUNT(*) FILTER (WHERE is_anomaly) AS anomaly_count,
            ROUND(
                100.0 * COUNT(*) FILTER (WHERE is_anomaly)
                / NULLIF(COUNT(*), 0),
                2
            ) AS anomaly_percentage
        FROM anomaly_results
        GROUP BY component_id, sensor_type
        ORDER BY component_id, sensor_type
    """

    try:
        with get_connection() as conn:
            return conn.execute(query).fetchall()

    except psycopg.Error as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve anomaly summary.",
        ) from exc


@app.get("/api/v1/components/{component_id}")
def get_component(component_id: str):
    """Return component details and its latest sensor readings."""

    component_query = """
        SELECT
            component_id,
            asset_id,
            component_name,
            component_type,
            lifecycle_status,
            installed_at
        FROM components
        WHERE component_id = %s
    """

    readings_query = """
        SELECT DISTINCT ON (sensor_type)
            sensor_type,
            measured_value,
            unit,
            recorded_at
        FROM sensor_readings
        WHERE component_id = %s
        ORDER BY sensor_type, recorded_at DESC
    """

    try:
        with get_connection() as conn:
            component = conn.execute(
                component_query, (component_id,)
            ).fetchone()

            if component is None:
                raise HTTPException(
                    status_code=404,
                    detail="Component not found.",
                )

            readings = conn.execute(
                readings_query, (component_id,)
            ).fetchall()

            return {
                "component": component,
                "latest_readings": readings,
            }

    except HTTPException:
        raise

    except psycopg.Error as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve component details.",
        ) from exc

@app.get("/api/v1/health-scores")
def get_health_scores():
    """Return AI-based prototype health scores for each component."""

    try:
        data = load_sensor_data()

        if data.empty:
            return []

        health_results = calculate_component_health(data)

        return health_results.to_dict(orient="records")

    except psycopg.Error as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve data for health score calculation.",
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Health score calculation failed.",
        ) from exc
    
@app.get("/api/v1/anomalies/history")
def get_anomaly_history(
    limit: int = Query(default=50, ge=1, le=200),
):
    """Return recent detected anomaly events."""

    query = """
        SELECT
            anomaly_id,
            component_id,
            sensor_type,
            measured_value,
            anomaly_score,
            detected_at,
            model_name
        FROM anomaly_results
        WHERE is_anomaly = TRUE
        ORDER BY detected_at DESC
        LIMIT %s
    """

    try:
        with get_connection() as conn:
            return conn.execute(query, (limit,)).fetchall()

    except psycopg.Error as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve anomaly history.",
        ) from exc
    

@app.get("/api/v1/sensor-history")
def get_sensor_history(
    component_id: str,
    sensor_type: str,
    limit: int = Query(default=100, ge=1, le=1000),
):
    """Return recent sensor readings for trend visualization."""

    query = """
        SELECT
            component_id,
            sensor_type,
            measured_value,
            unit,
            recorded_at
        FROM (
            SELECT
                component_id,
                sensor_type,
                measured_value,
                unit,
                recorded_at
            FROM sensor_readings
            WHERE component_id = %s
              AND sensor_type = %s
            ORDER BY recorded_at DESC
            LIMIT %s
        ) AS recent_readings
        ORDER BY recorded_at ASC
    """

    try:
        with get_connection() as conn:
            return conn.execute(
                query,
                (component_id, sensor_type, limit),
            ).fetchall()

    except psycopg.Error as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve sensor history.",
        ) from exc


@app.get("/api/v1/alarms")
def get_alarms():
    """Return anomaly events with their management status."""

    query = """
        SELECT
            a.anomaly_id,
            a.component_id,
            a.sensor_type,
            a.measured_value,
            a.anomaly_score,
            a.detected_at,
            a.model_name,
            COALESCE(s.status, 'New') AS status,
            s.acknowledged_at,
            s.resolved_at,
            s.updated_at
        FROM anomaly_results a
        LEFT JOIN alarm_status s
            ON a.anomaly_id = s.anomaly_id
        WHERE a.is_anomaly = TRUE
        ORDER BY a.detected_at DESC
    """

    try:
        with get_connection() as conn:
            return conn.execute(query).fetchall()

    except psycopg.Error as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve alarms.",
        ) from exc


@app.patch("/api/v1/alarms/{anomaly_id}")
def update_alarm_status(
    anomaly_id: int,
    status: str,
):
    """Update the management status of an alarm."""

    if status not in ("New", "Acknowledged", "Resolved"):
        raise HTTPException(
            status_code=400,
            detail="Invalid alarm status.",
        )

    query = """
        INSERT INTO alarm_status (
            anomaly_id,
            status,
            acknowledged_at,
            resolved_at,
            updated_at
        )
        SELECT
            anomaly_id,
            %s,
            CASE WHEN %s = 'Acknowledged' THEN NOW() ELSE NULL END,
            CASE WHEN %s = 'Resolved' THEN NOW() ELSE NULL END,
            NOW()
        FROM anomaly_results
        WHERE anomaly_id = %s
          AND is_anomaly = TRUE
        ON CONFLICT (anomaly_id)
        DO UPDATE SET
            status = EXCLUDED.status,
            acknowledged_at = CASE
                WHEN EXCLUDED.status = 'Acknowledged'
                THEN COALESCE(
                    alarm_status.acknowledged_at,
                    NOW()
                )
                ELSE alarm_status.acknowledged_at
            END,
            resolved_at = CASE
                WHEN EXCLUDED.status = 'Resolved'
                THEN NOW()
                ELSE alarm_status.resolved_at
            END,
            updated_at = NOW()
        RETURNING *
    """

    try:
        with get_connection() as conn:
            result = conn.execute(
                query,
                (status, status, status, anomaly_id),
            ).fetchone()

            if result is None:
                raise HTTPException(
                    status_code=404,
                    detail="Anomaly not found.",
                )

            return result

    except HTTPException:
        raise

    except psycopg.Error as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not update alarm status.",
        ) from exc
