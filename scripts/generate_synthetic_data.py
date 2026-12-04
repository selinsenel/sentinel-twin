
"""Generate reproducible synthetic telemetry for SENTINEL TWIN.

All equipment and observations are fictional and intended for software
development, anomaly detection and predictive-maintenance experiments.
"""

from datetime import datetime, timedelta, timezone
import os
import random

import psycopg

random.seed(42)

DATABASE_URL = os.getenv(
    "PG_DSN",
    "postgresql://sentinel:change_me_locally@127.0.0.1:5434/sentinel_twin",
)

ASSET = (
    "ESTU-001",
    "Electronic Systems Test Unit",
    "fictional_test_equipment",
    "Synthetic demonstration asset. Not representative of a real defense platform.",
)

COMPONENTS = [
    ("PSU-001", "Power Supply Unit", "power"),
    ("COOL-001", "Cooling Unit", "thermal_management"),
    ("PROC-001", "Processing Unit", "compute"),
    ("MON-001", "Sensor Monitoring Unit", "monitoring"),
]

READINGS_PER_COMPONENT = 240
INTERVAL_MINUTES = 5


def clamp(value, low, high):
    return max(low, min(value, high))


def generate_readings(component_type, index):
    """Return synthetic sensor measurements for one component."""

    degradation = max(0, index - 150) / 90

    if component_type == "power":
        temperature = random.gauss(42 + degradation * 12, 2.5)
        voltage = random.gauss(24 - degradation * 1.8, 0.4)
        current = random.gauss(3.2 + degradation * 0.8, 0.25)

        if index in (180, 181, 182):
            voltage = random.gauss(17, 0.5)

        return [
            ("temperature", temperature, "degC"),
            ("voltage", voltage, "V"),
            ("current", current, "A"),
        ]

    if component_type == "thermal_management":
        temperature = random.gauss(31 + degradation * 18, 2)
        vibration = abs(random.gauss(1.1 + degradation * 1.5, 0.18))

        if index in (75, 176, 177):
            temperature = random.gauss(55, 1)

        return [
            ("temperature", temperature, "degC"),
            ("vibration", vibration, "mm_s"),
        ]

    if component_type == "compute":
        temperature = random.gauss(48 + degradation * 10, 3)
        utilization = clamp(random.gauss(55 + degradation * 20, 12), 0, 100)

        return [
            ("temperature", temperature, "degC"),
            ("utilization", utilization, "percent"),
        ]

    temperature = random.gauss(29, 1.5)
    signal_quality = clamp(
        random.gauss(96 - degradation * 12, 2), 0, 100
    )

    if index in (200, 201, 202):
        signal_quality = random.gauss(55, 2)

    return [
        ("temperature", temperature, "degC"),
        ("signal_quality", signal_quality, "percent"),
    ]


def main():
    now = datetime.now(timezone.utc)
    first_timestamp = now - timedelta(
        minutes=INTERVAL_MINUTES * (READINGS_PER_COMPONENT - 1)
    )

    inserted_readings = 0

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                INSERT INTO assets
                    (asset_id, asset_name, asset_type, description)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (asset_id) DO NOTHING
                """,
                ASSET,
            )

            for component_id, name, component_type in COMPONENTS:
                cur.execute(
                    """
                    INSERT INTO components
                        (component_id, asset_id, component_name, component_type)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (component_id) DO NOTHING
                    """,
                    (component_id, ASSET[0], name, component_type),
                )

                for index in range(READINGS_PER_COMPONENT):
                    timestamp = first_timestamp + timedelta(
                        minutes=INTERVAL_MINUTES * index
                    )

                    readings = generate_readings(component_type, index)

                    for sensor_type, value, unit in readings:
                        cur.execute(
                            """
                            INSERT INTO sensor_readings
                                (component_id, sensor_type, measured_value,
                                 unit, quality_flag, recorded_at, source_label)
                            VALUES (%s, %s, %s, %s, %s, %s, %s)
                            """,
                            (
                                component_id,
                                sensor_type,
                                float(value),
                                unit,
                                "valid",
                                timestamp,
                                "synthetic",
                            ),
                        )
                        inserted_readings += 1

            # Synthetic test events
            test_events = [
                ("TEST-001", "PSU-001", "power_stability", "passed",
                 "Synthetic normal operating test."),
                ("TEST-002", "COOL-001", "thermal_performance", "warning",
                 "Synthetic elevated temperature observation."),
                ("TEST-003", "PROC-001", "processing_load", "passed",
                 "Synthetic processing load test."),
                ("TEST-004", "MON-001", "signal_integrity", "warning",
                 "Synthetic signal quality degradation observation."),
            ]

            for test in test_events:
                cur.execute(
                    """
                    INSERT INTO test_runs
                        (test_id, component_id, test_type, test_status,
                         summary, executed_at, source_label)
                    VALUES (%s, %s, %s, %s, %s, %s, 'synthetic')
                    ON CONFLICT (test_id) DO NOTHING
                    """,
                    (*test[:5], now),
                )

            # Synthetic maintenance events
            maintenance_events = [
                ("MAINT-001", "COOL-001", "inspection", "completed",
                 "Synthetic cooling unit inspection."),
                ("MAINT-002", "PSU-001", "diagnostic_check", "completed",
                 "Synthetic power supply diagnostic check."),
            ]

            for maintenance in maintenance_events:
                cur.execute(
                    """
                    INSERT INTO maintenance_records
                        (maintenance_id, component_id, maintenance_type,
                         maintenance_status, notes, performed_at, source_label)
                    VALUES (%s, %s, %s, %s, %s, %s, 'synthetic')
                    ON CONFLICT (maintenance_id) DO NOTHING
                    """,
                    (*maintenance[:5], now),
                )

        conn.commit()

    print("SENTINEL TWIN synthetic data generation completed.")
    print(f"Asset: {ASSET[0]}")
    print(f"Components: {len(COMPONENTS)}")
    print(f"Sensor readings inserted: {inserted_readings}")
    print("Synthetic test records: 4")
    print("Synthetic maintenance records: 2")


if __name__ == "__main__":
    main()
