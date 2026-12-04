
"""
SENTINEL TWIN - Live Synthetic Sensor Simulator

Generates fictional sensor telemetry for software development
and predictive maintenance experiments.
"""

import os
import time
import random
from datetime import datetime, timezone

import psycopg
from dotenv import load_dotenv
from ai.anomaly_detection import (
    load_sensor_data,
    detect_anomalies,
    save_results,
)

load_dotenv()

DATABASE_URL = os.getenv(
    "PG_DSN",
    "postgresql://sentinel:change_me_locally@127.0.0.1:5434/sentinel_twin",
)

INTERVAL_SECONDS = 5

COMPONENT_SENSORS = {
    "PSU-001": {
        "temperature": (42, 2.5, "degC"),
        "voltage": (24, 0.4, "V"),
        "current": (3.2, 0.25, "A"),
    },
    "COOL-001": {
        "temperature": (31, 2, "degC"),
        "vibration": (1.1, 0.18, "mm_s"),
    },
    "PROC-001": {
        "temperature": (48, 3, "degC"),
        "utilization": (55, 12, "percent"),
    },
    "MON-001": {
        "temperature": (29, 1.5, "degC"),
        "signal_quality": (96, 2, "percent"),
    },
}


def generate_measurement(
    component_id,
    sensor_type,
    baseline,
    deviation,
    unit,
    cycle,
):
    """Generate one synthetic sensor measurement."""

    value = random.gauss(baseline, deviation)

    # Controlled synthetic anomalies every 12 cycles.
    if cycle > 0 and cycle % 12 == 0:

        if component_id == "PSU-001" and sensor_type == "voltage":
            value = random.gauss(17, 0.5)

        elif component_id == "COOL-001" and sensor_type == "temperature":
            value = random.gauss(55, 1.5)

        elif component_id == "PROC-001" and sensor_type == "utilization":
            value = random.gauss(98, 1)

        elif component_id == "MON-001" and sensor_type == "signal_quality":
            value = random.gauss(55, 2)

    if sensor_type in ("utilization", "signal_quality"):
        value = max(0, min(100, value))

    return float(value)


def save_readings(readings):
    """Insert generated readings into PostgreSQL."""
    

    query = """
        INSERT INTO sensor_readings (
            component_id,
            sensor_type,
            measured_value,
            unit,
            quality_flag,
            recorded_at,
            source_label
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.executemany(query, readings)



def main():
    print("SENTINEL TWIN - LIVE SENSOR SIMULATOR")
    print("-------------------------------------")
    print(f"Sampling interval: {INTERVAL_SECONDS} seconds")
    print("Press CTRL+C to stop.")
    print("-------------------------------------")

    cycle = 0

    try:
        while True:
            timestamp = datetime.now(timezone.utc)
            readings = []

            for component_id, sensors in COMPONENT_SENSORS.items():
                for sensor_type, (baseline, deviation, unit) in sensors.items():

                    value = generate_measurement(
                        component_id,
                        sensor_type,
                        baseline,
                        deviation,
                        unit,
                        cycle,
                    )

                    readings.append((
                        component_id,
                        sensor_type,
                        value,
                        unit,
                        "valid",
                        timestamp,
                        "synthetic_live",
                    ))

                    print(
                        f"{component_id} | {sensor_type}: "
                        f"{value:.2f} {unit}"
                    )

            # Ölçümleri döngü başına yalnızca bir kez kaydet
            save_readings(readings)

            print("Running anomaly detection...")

            sensor_data = load_sensor_data()
            anomaly_results = detect_anomalies(sensor_data)
            save_results(anomaly_results)

            print("Anomaly detection completed.")

            cycle += 1

            print(
                f"\nCycle {cycle} completed | "
                f"{len(readings)} readings saved | "
                f"{timestamp.isoformat()}\n"
            )

            time.sleep(INTERVAL_SECONDS)

    except KeyboardInterrupt:
        print("\nSensor simulator stopped.")

    except Exception as error:
        print(f"\nSimulator error: {error}")
        raise


if __name__ == "__main__":
    main()
